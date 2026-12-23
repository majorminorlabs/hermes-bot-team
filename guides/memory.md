# What does the next agent remember?

Ask Editor for three headlines, then tell Operations to shorten the second one. Which words does Editor see on the second call?

## My setup

I keep project notes, briefs and reports in workspace folders. My editorial tools also let the requesting chat look up a job and retrieve its result. That gives me a way to get the exact draft back when somebody says “the second one.” A saved job tells me what came back from that request. It cannot tell me what somebody changed in the file afterward.

## In the template

The installer creates a separate Hermes home for each profile. Each starts with its own role instructions, tool configuration and a copy of the verification skill. Any history or memory Hermes retains depends on your own settings. The download includes no personal memories or shared memory database.

The [plugin](../plugins/team_handoff/__init__.py) launches a fresh chat for every call. It sends the brief over standard input and returns the answer to the caller. It doesn't attach the parent's history, resume the previous child session or copy a project folder. The recipient can still have its own saved context and tools. See [access boundaries](permissions.md) before relying on separate directories for privacy.

In the headline example, send the actual line.

> Shorten “Saturday repair workshop opens for registration this week” to 45 characters or fewer. Keep Saturday. Give me one option.

## Pick up work tomorrow

Here's a file I'd keep alongside a **private** project. Use a location the intended reader can access. Keep credentials and personal messages out of it.

```md
# Installer check
Goal: Follow the README on a clean machine.
Last known good: The help command runs from a fresh checkout.
Still broken: Step two assumes the output directory exists.
Decision: Keep the command name unchanged.
Next check: Run step two in a new temporary directory.
Stop if: The proposed fix would overwrite an existing file.
```

1. After a change, record the branch or revision, the exact command and its observed result. Mark anything you skipped.
2. Start a fresh conversation. Give the agent the note or paste the relevant lines if it has no file reader. Ask what remains unverified before letting it edit.
3. Compare the answer with the current files. If someone already fixed step two, update the note instead of repeating the patch.

You supply this workflow. The kit has no automatic project registration, fingerprinting, conflict resolution or cross-session task queue.
