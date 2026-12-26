# Who can ask who, and who can actually do the work?

Suppose Business asks Builder to fix an inventory report. There are two separate questions. Can Business send that request? Can Builder change the live inventory?

For a working example of ending the current turn at the first tool request, see [Immediate approval-turn termination](approval-stop.md). This optional CLI plugin runs only when you start a guarded turn.

## My setup

My private adapters check the requesting chat and owner before accepting certain jobs. An editorial hook also reminds the coordinating and engineering profiles to send writing and artwork to Editor. That reminder can be ignored. My publishing tool checks the owner's instruction and the eligible content separately. A draft request alone doesn't authorize publication.

I've had a profile refuse a job before it ever reached the next tool. When that happens I check whether the tool was called, what it received and what it returned before changing account permissions.

## What the download checks

| Mechanism | Effect | Limit |
| --- | --- | --- |
| [Role prompt](../profiles/builder/SOUL.md) | Asks Builder to involve Editor and preserve work | The agent can still skip a step |
| Project instructions such as `AGENTS.md` | Describe local conventions when loaded | The kit doesn't install a project policy engine |
| [Verification skill](../skills/verify-work/SKILL.md) | Gives the agent a checklist | It doesn't run tests or block a false completion claim |
| [Installer](../team.py) | Sets initial tool lists and writes each sender's allowed destinations | Changing the source after installation doesn't update existing homes |
| [Handoff plugin](../plugins/team_handoff/__init__.py) | Checks the active home, recipient and brief before launching the recipient | Only governs this plugin |
| [Approval settings](../config.yaml) | Configure Hermes handling of flagged commands | No company accounts, owner checks or publishing adapter are bundled |

Business can ask Builder for help. Builder has terminal and file tools. A message from Business doesn't make those tools inherit Business's restrictions. The private adapters described above are absent from the download.

## Before connecting private files

- Use a disposable project first. The profiles run as the same operating-system user. File permissions can let Builder read another profile's files. Child processes can inherit environment variables.
- For genuinely offline work, put the private profile in a separate environment with network access denied, its own local dependencies and no shared credentials. Remove routes to online agents. Test the boundary with harmless sample data before adding private files. Disabling a web tool alone leaves other network paths available.
- For a mandatory stop, enforce it at the service or resource. If two tools can publish, both need the same approval check. Give a drafting account read-only access where possible.

## A check you can run

From the repository root run `python3 team.py routes` and `python3 -B tests/check.py`. The offline suite tries allowed destinations and rejects unknown, self and path-like destinations. It uses simulated replies. To test your own connector, try a draft-only request in a disposable environment and inspect its action log. You should see zero publish attempts that changed state.
