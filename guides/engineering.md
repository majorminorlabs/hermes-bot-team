# How I check a change to an existing project

I want the person who gets the README to be able to follow it. If the installer only worked because my machine already had a directory left over from yesterday, a green test on my machine didn't answer that question.

## My setup

My engineering profile can hand a request to a separate coding tool. The adapter records a job ID for that request and checks the requesting session when fetching the result. A repeat delivery of the same request can return the existing job. Sending a new message can start new work.

I keep plans and results with the project. I don't have automatic task decomposition turned on for every engineering request. I still have to decide what matters, what needs approval and what would count as a successful check.

## What Builder gets here

[Builder](../profiles/builder/SOUL.md) starts with terminal, file and skill tools plus the handoff plugin. It can ask Research for sources and Editor for copy. The [verification skill](../skills/verify-work/SKILL.md) describes how to check work. There is no automatic dependency scheduler, persistent job ledger, independent reviewer or required test gate.

## Try this on a disposable copy

> The README says the installer creates an output folder. Reproduce that in a fresh directory. Preserve existing files. If the destination already exists and the intended behavior is unclear, ask me before changing it. Return the exact commands, results and remaining gaps.

Here's how I'd split that request.

| Step | What has to happen first | Evidence before moving on |
| --- | --- | --- |
| Inspect | Identify the intended checkout | Read project guidance, `git status --short`, staged and unstaged diffs. List unrelated edits to preserve |
| Reproduce | Use a fresh temporary directory | Save the failing command and error. Stop if the failure can't be reproduced |
| Decide | Check what existing users expect | Ask whether to refuse, merge or replace an existing destination if the project doesn't say |
| Fix | Confirm the intended behavior | Review a small diff in an isolated branch or worktree |
| Verify | Run the original command again | Check actual output, then repeat with an existing file and compare its contents |
| Document | Confirm what worked | Send Editor the tested commands and limitations. Try the revised instructions from scratch |

If you pause after step three, save the answer with the [project note](memory.md). When you come back, inspect the checkout again before applying the plan.

## A check against this kit

Run these from the unpacked repository in a POSIX shell.

```sh
demo="$(mktemp -d)/team"
python3 team.py install "$demo"
printf '%s\n' 'keep this line' > "$demo/marker.txt"
python3 team.py install "$demo"
cat "$demo/marker.txt"
```

The second install should exit with an error asking for a new directory. The last command should print `keep this line`. You just tested the overwrite boundary without connecting an account.

For independent verification, run the check yourself in a second clean directory or make your CI run it before merging. A handoff reply saying “done” proves only that a reply came back.
