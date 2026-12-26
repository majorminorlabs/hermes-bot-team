"""No credentials needed. --hermes also exercises Hermes' actual tool round."""
import json
from pathlib import Path
import runpy
import sys
import tempfile
from types import SimpleNamespace as Obj
from unittest.mock import patch
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import team

HERMES = '--hermes' in sys.argv
if HERMES:
    sys.argv.remove('--hermes')


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'team'
        team.install(self.root, approval_stop=True)
        self.home = self.root / 'profiles/builder'
        plugin = self.home / 'plugins/approval_stop/__init__.py'
        self.code = runpy.run_path(str(plugin))
        self.gate = self.code['Gate'](self.home)
        self.ran = []

    def propose(self):
        return self.gate.propose('write_file', {'content': 'hello'}, 'first')

    def test_exact_once(self):
        self.assertIn('[approval_stop, team_handoff]', (self.home/'config.yaml').read_text())
        record = self.propose()
        with self.assertRaises(ValueError):
            self.gate.propose('another_tool', {}, 'second')
        with self.assertRaises(ValueError):
            self.gate.decide(dict(record, args={}), True, self.ran.append)
        with self.assertRaises(ValueError):
            self.code['Gate'](self.root).decide(record, True, self.ran.append)
        self.assertEqual(self.ran, [])
        fresh = self.code['Gate'](self.home)
        fresh.decide(record, True, self.ran.append)
        with self.assertRaises(ValueError):
            self.gate.decide(record, True, self.ran.append)
        self.assertEqual(self.ran, [record])

    def test_expiry_denial_and_failure(self):
        record = self.propose()
        with patch('time.time', return_value=record['expires']):
            with self.assertRaises(ValueError):
                self.gate.decide(record, True, self.ran.append)
        self.gate.decide(record, False, self.ran.append)
        with self.assertRaises(ValueError):
            self.gate.decide(record, True, self.ran.append)
        self.assertEqual(self.ran, [])
        record = self.propose()
        def fail(request):
            raise TimeoutError()
        with self.assertRaises(TimeoutError):
            self.gate.decide(record, True, fail)
        self.assertIsNone(self.gate.pending())

    @unittest.skipUnless(HERMES, 'pass --hermes in the Hermes environment')
    def test_real_round(self):
        from run_agent import AIAgent
        from agent import turn_tool_round
        class Agent(self.code['StopBeforeDispatch'], AIAgent):
            pass
        agent = Agent.__new__(Agent)
        agent.gate = self.gate
        agent.session_id = 'isolated'
        agent.quiet_mode, agent.verbose_logging = True, False
        agent.stream_delta_callback = None
        agent.valid_tool_names = {'read_file', 'write_file'}
        agent._flush_messages_to_session_db = lambda *a: True
        agent._emit_diagnostic_status = agent._safe_print = lambda *a: None
        agent._deduplicate_tool_calls = agent._cap_delegate_task_calls = lambda calls: calls
        for names in [('write_file', 'read_file'), ('write_file',)]:
            agent._tool_guardrail_halt_decision = None
            calls = [Obj(id='call_'+str(i), type='function',
                         function=Obj(name=name, arguments=json.dumps({'path':'test'})))
                     for i, name in enumerate(names)]
            messages = []
            with patch.object(turn_tool_round, 'validate_tool_calls',
                              return_value=Obj(action='ok', mixed_invalid_batch=False)), \
                 patch.object(turn_tool_round, 'stage_tool_call_message',
                              return_value=({'role':'assistant','content':''}, True)), \
                 patch('agent.prepared_compaction.maybe_prepare'), \
                 patch('hermes_cli.observability.shared_metrics_harness.finish_tool_round'), \
                 patch.object(AIAgent, '_execute_tool_calls') as original:
                verdict = turn_tool_round.run_tool_round(
                    agent, assistant_message=Obj(content='',tool_calls=calls),
                    finish_reason='tool_calls', messages=messages, conversation_history=[],
                    api_call_count=1, effective_task_id='t', user_message='test',
                    system_message='', active_system_prompt='', compression_attempts=0,
                    max_compression_attempts=1, final_response=None, failed=False,
                    _turn_exit_reason=None, truncated_tool_call_retries=0, current_turn_user_idx=0)
            original.assert_not_called()
            self.assertEqual(verdict.action, 'break')
            self.assertEqual(verdict._turn_exit_reason, 'guardrail_halt')
            self.assertEqual(sum(m['role']=='tool' for m in messages), len(names))
            self.assertEqual(bool(self.gate.pending()), len(names)==1)


if __name__ == '__main__':
    unittest.main()
