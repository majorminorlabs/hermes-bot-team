"""Offline tests. Pass --hermes under the Hermes Python runtime to check real tool discovery."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import team


def check_registry(role):
    from hermes_cli.config import load_config_readonly
    from hermes_cli.plugins import discover_plugins
    from tools.registry import registry
    from model_tools import get_tool_definitions
    discover_plugins()
    enabled = load_config_readonly()['platform_toolsets']['cli']
    names = {t['function']['name'] for t in get_tool_definitions(
        enabled_toolsets=enabled, quiet_mode=True)}
    assert ('team_handoff' in names) == (role in team.ROUTES), (role, names)
    if role in team.ROUTES:
        entry = registry.get_entry('team_handoff')
        assert entry.schema['parameters']['properties']['to']['enum'] == list(team.ROUTES[role])
        for dest in team.ROUTES[role]:
            check_reply(entry.handler, dest)
    print(role, 'OK')


def check_reply(handler, dest):
    brief = 'Retain this exact text, including $(echo hello) and "quotes".\n' + 'é' * 12000
    result = json.loads(handler({'to': dest, 'brief': brief}))
    assert result == {'from': dest, 'reply': dest + ' received ' + brief}, result.get('error')


def test(root):
    os.environ['TEAM_HERMES'] = str(root / 'hermes')
    stub = root / 'hermes'
    stub.write_text("""#!/usr/bin/env python3
import os, sys
from pathlib import Path
assert sys.argv[1:] == ['chat','-Q','--query-file','-']
print(Path(os.environ['HERMES_HOME']).name + ' received ' + sys.stdin.read())
""")
    stub.chmod(0o700)
    home = root / 'test team'
    team.install(home)
    try:
        team.install(home)
    except ValueError:
        pass
    else:
        raise AssertionError('Accidental overwrite')
    import runpy
    for role in team.ROLES:
        profile = home / 'profiles' / role
        assert (profile / 'SOUL.md').stat().st_size > 200
        settings = (profile / 'config.yaml').read_text().splitlines()
        for line in settings:
            key = line.strip().split(':', 1)[0]
            assert key not in {'model', 'provider', 'base_url', 'reasoning_effort',
                               'fallback_providers', 'model_aliases'}, key
        plugin = profile / 'plugins/team_handoff/__init__.py'
        assert plugin.exists() == (role in team.ROUTES)
        if plugin.exists():
            from unittest.mock import patch
            from types import SimpleNamespace
            with patch.dict(sys.modules, hermes_constants=SimpleNamespace(get_hermes_home=lambda:profile)):
                handler = runpy.run_path(str(plugin))['handoff']
                for dest in team.ROUTES[role]:
                    check_reply(handler, dest)
                for dest in ['../editor', 'codex', role]:
                    assert 'error' in json.loads(handler({'to':dest, 'brief':'no'}))
        if '--hermes' in sys.argv:
            subprocess.run([sys.executable, '-B', __file__, '--role', role],
                           env=dict(os.environ, HERMES_HOME=str(profile)), cwd=root, check=True)
    cmd = [sys.executable, str(ROOT / 'team.py')]
    assert subprocess.check_output(cmd+['ask', str(home), 'voice'], input=b'hello') == b'voice received hello\n'
    fake = root / 'codex'
    fake.write_text("""#!/usr/bin/env python3
import sys
assert sys.argv[1:3]==['exec','--cd'] and sys.argv[4:]==['-']
sys.stdout.buffer.write(sys.stdin.buffer.read())
""")
    fake.chmod(0o700)
    env = dict(os.environ, PATH=str(root) + os.pathsep + os.environ['PATH'])
    for role in team.ROLES:
        p = subprocess.run(cmd+['codex',role,str(root)],input=b'check $HOME\n',env=env,capture_output=True)
        assert (p.returncode == 0 and p.stdout == b'check $HOME\n') if role in team.LEADS else p.returncode == 2
    print('Offline checks passed. Model replies and Codex are simulated.')


if __name__ == '__main__':
    if '--role' in sys.argv:
        check_registry(sys.argv[-1])
    else:
        with tempfile.TemporaryDirectory() as tmp:
            test(Path(tmp).resolve())
