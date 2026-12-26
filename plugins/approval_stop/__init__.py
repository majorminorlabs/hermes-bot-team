"""A separate operator CLI. Never register the decision commands as model tools."""
import fcntl
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
import time
from contextlib import contextmanager

TTL = 900


class Gate:
    def __init__(self, home):
        self.directory = Path(home).resolve() / 'approval-stop'
        self.directory.mkdir(mode=0o700, exist_ok=True)
        if self.directory.is_symlink() or self.directory.stat().st_mode & 0o077:
            raise ValueError('Use a private approval-stop directory.')
        self.path = self.directory / 'pending.json'

    @contextmanager
    def lock(self):
        with (self.directory / 'lock').open('a') as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            yield

    def pending(self):
        if not self.path.exists():
            return None
        record = json.loads(self.path.read_text())
        if not isinstance(record, dict) or not record.get('id'):
            raise ValueError('Invalid pending request.')
        return record

    def propose(self, tool, args, session):
        if not isinstance(args, dict) or not tool or not session:
            raise ValueError('Incomplete proposal.')
        with self.lock():
            if self.pending():
                raise ValueError('Pending request exists. Run approval-stop show.')
            record = dict(id=secrets.token_hex(12), tool=tool, args=args,
                          session=session, cwd=str(Path.cwd()), expires=time.time()+TTL)
            with tempfile.NamedTemporaryFile('w', dir=self.directory, delete=False) as f:
                try:
                    json.dump(record, f, allow_nan=False)
                    f.flush()
                    os.fsync(f.fileno())
                    os.replace(f.name, self.path)
                finally:
                    Path(f.name).unlink(missing_ok=True)
            return record

    def decide(self, request, approve, dispatch):
        with self.lock():
            record = self.pending()
            if not record or request != record:
                raise ValueError('Request is absent or changed. Review it again.')
            if approve:
                if time.time() >= record['expires']:
                    raise ValueError('Expired. Deny this request and start again.')
                if record['cwd'] != str(Path.cwd()):
                    raise ValueError('Return to the original working directory.')
            # Consume before dispatch, including on timeout or handler failure.
            self.path.unlink()
            if approve:
                return dispatch(record)
            return 'Denied. Nothing ran.'


class StopBeforeDispatch:
    """First in the MRO of the dedicated local agent only."""
    def _execute_tool_calls(self, assistant_message, messages, effective_task_id, api_call_count=0):
        from agent.tool_guardrails import ToolGuardrailDecision
        from agent.tool_executor import _append_skipped_tool_results
        calls = assistant_message.tool_calls
        text = 'Stopped. Request one tool at a time. Nothing ran.'
        if len(calls) == 1:
            fn = calls[0].function
            try:
                args = json.loads(fn.arguments) if isinstance(fn.arguments, str) else fn.arguments
                if fn.name not in self.valid_tool_names:
                    raise ValueError('Unknown tool')
                record = self.gate.propose(fn.name, args, self.session_id)
                text = f"Approval required for {fn.name}. Nothing ran. Request {record['id']}"
            except (OSError, TypeError, ValueError):
                text = 'Stopped without execution. Check approval-stop show and the tool arguments.'
        self._tool_guardrail_halt_decision = ToolGuardrailDecision(
            action='halt', code='approval_stop', message=text, tool_name='approval_stop')
        _append_skipped_tool_results(self, messages, calls, effective_task_id, content=text)

    def _toolguard_controlled_halt_response(self, decision):
        return decision.message


def ask(gate, config, tools, prompt):
    from run_agent import AIAgent
    from hermes_cli.runtime_provider import resolve_runtime_provider
    from hermes_cli.config import split_model_config_default
    from agent.tool_executor import _append_skipped_tool_results
    from agent.tool_guardrails import ToolGuardrailDecision

    class GuardedAgent(StopBeforeDispatch, AIAgent):
        pass

    if not prompt.strip() or not tools:
        raise ValueError('A prompt and configured CLI toolsets are required.')
    spec = config.get('model', {})
    model, provider = split_model_config_default(spec)
    if not model:
        raise ValueError('Configure your local Hermes profile first.')
    runtime = resolve_runtime_provider(requested=provider or None, target_model=model,
        explicit_base_url=spec.get('base_url') if isinstance(spec, dict) else None)
    settings = {k: runtime[k] for k in ('provider', 'api_key', 'base_url', 'api_mode',
                'acp_command', 'acp_args') if runtime.get(k)}
    agent = GuardedAgent(model=model, enabled_toolsets=tools, quiet_mode=True,
                         max_iterations=1, **settings)
    agent.gate = gate
    result = agent.run_conversation(prompt)
    return result.get('final_response') or 'No response. Check approval-stop show.'


def setup(parser):
    sub = parser.add_subparsers(dest='operation', required=True)
    for name in ('ask', 'demo', 'show'):
        sub.add_parser(name)
    for name in ('approve', 'deny'):
        sub.add_parser(name).add_argument('id')


def run(options):
    from hermes_constants import get_hermes_home
    from hermes_cli.config import load_config_readonly
    from model_tools import get_tool_definitions, handle_function_call
    gate = Gate(get_hermes_home())
    config = load_config_readonly()
    tools = config.get('platform_toolsets', {}).get('cli', [])
    op = options.operation
    pending = gate.pending()
    if op == 'show':
        print(json.dumps(pending, indent=2))
        return
    if op in ('ask', 'demo'):
        if pending:
            raise ValueError('Resolve the pending request first. Run hermes approval-stop show.')
        if op == 'demo':
            target = Path.cwd() / 'approval-demo.txt'
            if target.exists() or target.is_symlink():
                raise ValueError('Run demo in an empty directory.')
            print(json.dumps(gate.propose('write_file', dict(path=str(target),
                content='Approved locally.\n'), 'demo'), indent=2))
        else:
            print(ask(gate, config, tools, sys.stdin.read()))
        return
    if not pending or pending['id'] != options.id:
        raise ValueError('No matching pending request.')
    if op == 'deny':
        print(gate.decide(pending, False, None))
        return
    if op != 'approve' or not sys.stdin.isatty():
        raise ValueError('Approve from a local interactive terminal.')
    names = [t['function']['name'] for t in get_tool_definitions(
        enabled_toolsets=tools, quiet_mode=True)] if tools else []
    if pending['tool'] not in names:
        raise ValueError('Tool unavailable in the current CLI profile.')
    print(json.dumps(pending, indent=2))
    if input('Type approve to execute this exact request once > ') != 'approve':
        print('Still pending.')
        return

    def execute(record):
        if record['session'] == 'demo' and os.path.lexists(record['args']['path']):
            raise ValueError('Demo target already exists. Nothing ran.')
        return handle_function_call(record['tool'], record['args'],
            session_id=record['session'], tool_call_id=record['id'],
            enabled_tools=names, enabled_toolsets=tools)
    print(gate.decide(pending, True, execute))


def command(options):
    try:
        run(options)
    except (ValueError, OSError, EOFError) as error:
        raise SystemExit(str(error)) from error


def register(ctx):
    ctx.register_cli_command(name='approval-stop', help='Guard one local turn or review its action.',
                             setup_fn=setup, handler_fn=command)
