"""Local, synchronous Hermes delegation. No shared transcript or job queue."""
import json
import os
from pathlib import Path
import subprocess

PLUGIN = Path(__file__).resolve().parent
HOME = PLUGIN.parent.parent


def targets():
    from hermes_constants import get_hermes_home
    if Path(get_hermes_home()).resolve() != HOME or HOME.parent.name != 'profiles':
        return []
    return json.loads((PLUGIN / 'routes.json').read_text()).get(HOME.name, [])


def handoff(args, **kwargs):
    role, brief = args.get('to'), args.get('brief')
    if role not in targets() or not role.isalpha():
        return json.dumps({'error': 'Route unavailable for this profile.'})
    if not isinstance(brief, str) or not brief.strip() or len(brief) > 64000:
        return json.dumps({'error': 'Supply a brief of 1 to 64000 characters.'})
    home = HOME.parent / role
    if home.resolve() != home or not (home / 'config.yaml').is_file():
        return json.dumps({'error': 'Missing or linked recipient home.'})
    env = {k: v for k, v in os.environ.items() if not k.startswith('HERMES_')}
    env['HERMES_HOME'] = str(home)
    try:
        child = subprocess.run([env.get('TEAM_HERMES', 'hermes'), 'chat', '-Q',
                                '--query-file', '-'], input=brief, text=True,
                               cwd=home, env=env, capture_output=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired):
        return json.dumps({'error': 'Launch failed or timed out. Check progress before retrying.'})
    if child.returncode or not child.stdout.strip():
        return json.dumps({'error': 'No usable reply. Check the recipient setup and CLI.',
                           'exit': child.returncode})
    return json.dumps({'from': role, 'reply': child.stdout.strip()})


def register(ctx):
    choices = targets()
    if not choices:
        return
    ctx.register_tool(name='team_handoff', toolset='team_handoff', handler=handoff,
        schema={'name': 'team_handoff',
                'description': 'Send one self-contained brief. Returns the final answer or question here.',
                'parameters': {'type': 'object', 'properties': {
                    'to': {'type': 'string', 'enum': choices},
                    'brief': {'type': 'string'}},
                    'required': ['to', 'brief'], 'additionalProperties': False}})
