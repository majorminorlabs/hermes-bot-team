# Hermes Bot Team

Eight local [Hermes Agent](https://github.com/NousResearch/hermes-agent) profiles sharing one small handoff plugin. Ask Operations for a release note and it can send the facts to Editor, wait for the draft and bring the answer back into the same conversation.

This is a portable edition of a working team. It includes the role prompts, tool choices, handoff code and a verification skill. The example business, household and publishing workflows start with fictional data. Bring your own model and integrations.

## Try it without an account

Use Python 3.10 or newer on macOS or Linux. From the unpacked folder run

```sh
python3 team.py routes
python3 -B tests/check.py
```

The tests use temporary files and simulated model and Codex replies. They need no API keys, network calls or third-party Python packages.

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

## Optional Codex CLI

On a machine where you already use Codex, send a request from your own shell. Choose either `builder` or `operations` and an explicit project directory.

```sh
printf '%s\n' 'Explain the tests in this project. Make no changes.' |
  python3 team.py codex builder ./example-project
```

Replace the example directory first. This runs `codex exec` with your normal Codex settings and forwards stdin unchanged. It is a manual operator command. No agent gets an unattended Codex credential or inbound execution service. The two role names select a workflow, not an authentication mechanism.

## Customize privately

- Edit the installed profile's `SOUL.md` for voice and duties. The root [SOUL.md](SOUL.md) is the common writing sample. Each installed prompt stands alone.
- The installer combines [config.yaml](config.yaml) with toolsets and routing from [team.py](team.py). Add your model, image service, web provider and other connectors only in your private homes. The [environment example](.env.example) is optional.
- These profiles share the operating-system user. A separate Hermes home does **not** isolate shell access, environment variables or files. Builder can run commands. Start in a disposable project with a minimal environment. Keep this setup private to trusted operators.
- Review [architecture and boundaries](ARCHITECTURE.md) before connecting email, a database or publishing. Nothing in this archive connects to a live business, site or personal account.

## Verify and package

Run `python3 -B tests/check.py --hermes` with a Python interpreter that can import Hermes Agent to check all eight tool lists against its actual plugin registry. The child responses in this test are still simulated.

Run `python3 package.py ../hermes-bot-team.zip` with a new output path. The script packages only entries listed in [.gitignore](.gitignore) and prints a SHA-256 checksum. Review every selected file and scan the extracted archive for secrets before sharing. Keep private changes in the installed homes.

[MIT license](LICENSE) · Adapted from the portable Hermes Config starter. Hermes Agent and Codex are installed independently.
