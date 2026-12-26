# Hermes Bot Team

Eight local [Hermes Agent](https://github.com/NousResearch/hermes-agent) profiles sharing one small handoff plugin. Ask Operations for a release note and it can send the facts to Editor, wait for the draft and bring the answer back into the same conversation.

I use this pattern when I'm already talking to Builder and want Editor to write up what we just fixed. Builder sends a brief, Editor replies, and I stay in the original chat. If Builder leaves out a detail, Editor won't see it in the other chat's history.

## Immediate approval-turn termination

[Install and test the optional approval-stop plugin](guides/approval-stop.md). If an agent keeps trying other tools when you want it to wait, this gives you a separate CLI command that ends the turn before anything in the tool batch runs. You can inspect, approve once or deny the saved action. Normal chats stay unchanged.

[Plugin code](plugins/approval_stop/__init__.py) · [Tests](tests/approval_stop.py)

## What you get

The eight profiles have generic names. No role requires a particular model or provider. If you want one starting point, try Operations. It can ask Builder, Editor or Research directly. Household and Voice answer independently. The [route diagram](ARCHITECTURE.md) shows every connection.

| Question | In my own setup | In this download |
| --- | --- | --- |
| [What will it remember tomorrow?](guides/memory.md) | Project notes and lookup of earlier editorial jobs | Separate homes, a fresh chat per handoff and a sample project note |
| [What actually enforces a rule?](guides/permissions.md) | Workflow reminders, owner checks and a separate publishing tool | Role instructions, tool lists and a plugin that checks the destination |
| [How does Builder verify a fix?](guides/engineering.md) | A separate coding tool with job records and project-specific checks | A verification skill and a reproducible installer exercise. No automatic project scheduler |
| [Why is a reply slow?](guides/performance.md) | Direct requests for simple edits and status checks for longer jobs | Synchronous calls and a timing exercise. No GPU scheduling |
| [Can I talk to it through a speaker?](guides/voice.md) | A separate voice integration with Home Assistant | A text profile for short spoken answers. No connected devices |

I left out private conversations, memories, accounts and production connectors. The [sample briefs](examples/briefs.md) use fictional data. Start with the offline checks below or [run a real handoff](#run-a-real-handoff).

## Try it without an account

Use Python 3.10 or newer on macOS or Linux. From the unpacked folder run

```sh
python3 team.py routes
python3 -B tests/check.py
python3 -B tests/approval_stop.py
```

The tests use temporary files and simulated replies. They need no API keys, network calls or third-party Python packages.

## Run a real handoff

Install Hermes first. Check that `hermes chat --help` lists `--query-file` and `-Q`. Use an account you control on a trusted machine. Each model call can cost money, including the recipient's turn.

```sh
team="$(mktemp -d)/team"
python3 team.py install "$team"
echo "$team"
HERMES_HOME="$team/profiles/operations" hermes config show
```

Save the printed path for later. For a lasting installation, choose a new folder outside this checkout instead. The installer refuses existing destinations. Confirm that the configuration path printed by Hermes points inside your new team.

Choose any compatible model for each profile. You can use the same one across the team. Configure the two participants in the same shell and repeat this step for other profiles as needed.

```sh
HERMES_HOME="$team/profiles/operations" hermes model
HERMES_HOME="$team/profiles/editor" hermes model
printf '%s\n' 'Use team_handoff to ask editor for a 25-word notice. The library opens at noon on Friday for staff training. Return the draft here.' |
  python3 team.py ask "$team" operations
```

For an interactive conversation run `HERMES_HOME="$team/profiles/operations" hermes chat`. To verify a handoff, check for a successful `team_handoff` call and a reply from Editor. A polished answer alone does not prove delegation. See [more sample briefs](examples/briefs.md).

## Meet the team

| Profile | Responsibility | Can ask |
| --- | --- | --- |
| [Operations](profiles/operations/SOUL.md) | Briefings, priorities and coordination | Editor, Builder, Research |
| [Builder](profiles/builder/SOUL.md) | Code, UI, layout and tests | Editor, Research |
| [Editor](profiles/editor/SOUL.md) | Copy, article revisions, graphics and alt text | Replies directly |
| [Business](profiles/business/SOUL.md) | Inventory, orders and exceptions | Builder |
| [Household](profiles/household/SOUL.md) | Meal plans, shopping and chores | Replies directly |
| [Social](profiles/social/SOUL.md) | Channel planning and creative briefs | Editor |
| [Research](profiles/research/SOUL.md) | Public sources and evidence checks | Replies directly |
| [Voice](profiles/voice/SOUL.md) | Short spoken answers | Replies directly |

## Optional local command

From your own shell you can forward a brief to any trusted program that reads standard input. This example echoes the brief in the current directory.

```sh
printf '%s\n' 'Check the sample brief.' | python3 team.py forward . cat
```

Replace `cat` with the program and arguments you choose. This runs under your account with your environment. Never use an untrusted command. No role uses this shortcut automatically.

## Customize privately

- Edit the installed profile's `SOUL.md` for voice and duties. The root [SOUL.md](SOUL.md) is the common writing sample. Each installed prompt stands alone.
- The installer combines [config.yaml](config.yaml) with toolsets and routing from [team.py](team.py). Configure optional integrations only in your private homes. The [environment example](.env.example) is optional.
- These profiles share the operating-system user. A separate Hermes home does **not** isolate shell access, environment variables or files. Builder can run commands. Start in a disposable project with a minimal environment. Keep this setup private to trusted operators.
- Review [architecture and boundaries](ARCHITECTURE.md) before connecting email, a database or publishing. Nothing in this archive connects to a live business, site or personal account.

## Verify and package

Run `python3 -B tests/check.py --hermes` with a Python interpreter that can import Hermes Agent to check all eight tool lists against its actual plugin registry. The child responses in this test are still simulated.

Run `python3 package.py ../hermes-bot-team.zip` with a new output path. The script packages only entries listed in [.gitignore](.gitignore) and prints a SHA-256 checksum. Review every selected file and scan the extracted archive for secrets before sharing. Keep private changes in the installed homes.

[MIT license](LICENSE) · Adapted from the portable Hermes Config starter. Install Hermes Agent separately.
