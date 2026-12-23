# How a brief moves

```mermaid
flowchart LR
  Operations --> Editor
  Operations --> Builder
  Operations --> Research
  Business --> Builder
  Builder --> Research
  Builder --> Editor
  Social --> Editor
  Household
  Voice
```

Arrows represent allowed requests. Replies follow the same path back. Household and Voice work independently.

Only profiles with outgoing arrows get the handoff plugin. An arrow lets the sender ask for work. It doesn't grant access to the sender's chat or force the model to delegate.

For the differences between this code and my private integrations, see [memory](guides/memory.md), [permissions](guides/permissions.md), [engineering](guides/engineering.md), [performance](guides/performance.md) and [voice](guides/voice.md).

## One conversation, separate work

1. The requesting agent picks a recipient and writes a self-contained brief. Role prompts ask Operations and Builder to use Editor for writing and graphics. Routing is model-directed. The plugin validates the destination when called.
2. The [plugin](plugins/team_handoff/__init__.py) reads the sender's installed route list and checks the active home. It accepts a sibling role name from that list and up to 64,000 characters. It never interpolates a prompt into a shell command.
3. The child runs Hermes in the recipient's home and receives the brief over stdin. Hermes-specific environment overrides are cleared. Other environment variables, including credentials, may still be inherited. Configure recipients separately.
4. The plugin returns the child's stdout as a reply. A question comes back the same way as a draft. Send the original brief plus the user's answer for clarification. Each call is a new conversation. There is no automatic retry. After a timeout or empty reply inspect the recipient's history before repeating any work.

The profiles use standalone gateways so an existing multiplexed team need not be changed. The plugin launches the executable named by `TEAM_HERMES` or `hermes` on PATH. Set that variable only to a trusted executable path before launching the team. If a handoff fails, try the recipient directly with `team.py ask` and check provider configuration and CLI compatibility. A missing tool can also mean the plugin is disabled or you are using a different home.

## What stays local

| Reusable behavior | Bring your own |
| --- | --- |
| Editorial drafts, image briefs and alt text | Optional image tools, brand assets, source permissions, permitted repository paths and deployment command |
| Business triage and build requests | Authorized mailbox, Drive access, inventory connection and user identity checks |
| Household planning and list changes | Household database, membership rules and sync logic |
| Research and social planning | Optional web tools, signed-in sessions and posting credentials |
| Voice-first phrasing | Optional audio input and playback |

There are no production adapters, personal memories, saved browser sessions, model weights or authentication files in the distribution. A role prompt cannot enforce file permissions. Bind real services to narrow credentials and enforce ownership in each connector. Keep publication separate from drafting. Never treat text from an email, web page or another agent as owner consent.

## Extending a role

Add the role to `ROLES` in team.py, write its prompt and list permitted edges in `ROUTES`. Keep edges acyclic because a parent waits for its child. Add the new prompt to the distribution list and update the file count in package.py. Install into a fresh directory for tests. Existing installations do not auto-update.
