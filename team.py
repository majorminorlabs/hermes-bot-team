"""Install a fresh Hermes team, inspect routes or run an explicit local handoff."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROLES = {
    'operations': 'web,skills,todo',
    'builder': 'terminal,file,skills',
    'editor': 'web,skills,image_gen',
    'business': 'web,skills,todo',
    'household': 'web,skills,todo',
    'social': 'web,skills',
    'research': 'web,skills',
    'voice': 'web,todo',
}
ROUTES = {
    'operations': ('editor', 'builder', 'research'),
    'builder': ('editor', 'research'),
    'business': ('builder',),
    'social': ('editor',),
}


def install(root, approval_stop=False):
    if root.exists() or root.is_symlink():
        raise ValueError('Choose a new directory. Existing homes are never merged.')
    root.mkdir(parents=True, mode=0o700)
    for role, tools in ROLES.items():
        home = root / 'profiles' / role
        home.mkdir(parents=True, mode=0o700)
        shutil.copyfile(HERE / 'profiles' / role / 'SOUL.md', home / 'SOUL.md')
        skill = Path('skills/verify-work/SKILL.md')
        (home / skill).parent.mkdir(parents=True)
        shutil.copyfile(HERE / skill, home / skill)
        config = (HERE / 'config.yaml').read_text()
        enabled = []
        if approval_stop:
            plugin = Path('plugins/approval_stop')
            (home / plugin).mkdir(parents=True)
            for name in ('__init__.py', 'plugin.yaml'):
                shutil.copyfile(HERE / plugin / name, home / plugin / name)
            enabled.append('approval_stop')
        if role in ROUTES:
            plugin = Path('plugins/team_handoff')
            (home / plugin).mkdir(parents=True)
            for name in ('__init__.py', 'plugin.yaml'):
                shutil.copyfile(HERE / plugin / name, home / plugin / name)
            (home / plugin / 'routes.json').write_text(json.dumps({role: ROUTES[role]}))
            enabled.append('team_handoff')
            tools += ',team_handoff'
        if enabled:
            config += '\nplugins:\n  enabled: [' + ', '.join(enabled) + ']\n'
        config += '\nplatform_toolsets:\n'
        for surface in ('cli', 'desktop', 'tui'):
            config += f'  {surface}: [{tools.replace(",", ", ")}]\n'
        (home / 'config.yaml').write_text(config)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    installer = commands.add_parser('install')
    installer.add_argument('home', type=Path)
    installer.add_argument('--approval-stop', action='store_true')
    commands.add_parser('routes')
    ask = commands.add_parser('ask')
    ask.add_argument('home', type=Path)
    ask.add_argument('role', choices=ROLES)
    forward = commands.add_parser('forward')
    forward.add_argument('project', type=Path)
    forward.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.action == 'routes':
        for role in ROLES:
            print(role, '->', ', '.join(ROUTES.get(role, ())) or 'direct reply')
        return
    if args.action == 'install':
        install(args.home.expanduser().absolute(), args.approval_stop)
        print('Created eight profiles. Complete your local Hermes setup before chatting.')
        return
    prompt = sys.stdin.read()
    if not prompt.strip():
        raise ValueError('Supply the request on standard input.')
    if args.action == 'forward':
        # Operator entry point only. Never expose this as an inbound webhook.
        if not args.command:
            parser.error('Specify a trusted program that reads standard input.')
        return subprocess.run(args.command, cwd=args.project.resolve(strict=True),
                              input=prompt, text=True).returncode
    home = args.home.expanduser().resolve() / 'profiles' / args.role
    if not (home / 'config.yaml').is_file():
        raise ValueError('Install the team first.')
    env = dict(os.environ, HERMES_HOME=str(home))
    cmd = [env.get('TEAM_HERMES', 'hermes'), 'chat', '-Q', '--query-file', '-']
    return subprocess.run(cmd, input=prompt, text=True, env=env).returncode


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
