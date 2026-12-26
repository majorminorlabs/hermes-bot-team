# Immediate approval-turn termination

Say you ask Builder to change a file. Builder tries one tool, gets an approval prompt, then tries a different tool to finish the job. A rule in a prompt can ask it to stop. This optional CLI plugin ends the turn before the tool dispatcher runs.

**Use `hermes approval-stop ask` for the turn you want to guard.** It holds every local tool request, including reads. A text reply can finish normally. One proposed tool call becomes a pending request. If the agent proposes several calls together, the plugin drops the entire batch. Nothing from that batch runs or waits for approval.

This is a standalone example built for this kit. My private adapters also check who made a request and which resource it targets. Those checks aren't included here.

## Try it in an empty folder

Use the latest copy of the repo and a local Hermes installation. I tested with Hermes Agent 1.0.7 on macOS. Run these commands from the repository root in a fresh terminal.

```sh
work="$(mktemp -d)"
python3 team.py install "$work/team" --approval-stop
export HERMES_HOME="$work/team/profiles/builder"
hermes approval-stop --help
mkdir "$work/example"
cd "$work/example"
hermes approval-stop demo
hermes approval-stop show
test ! -e approval-demo.txt && echo "Still waiting"
```

The demo stages a fixed file write without calling a model. Copy the value of `id` from the displayed request. Replace `REQUEST_ID` below with that value. Check the path and content, then type `approve` in your terminal when prompted.

```sh
hermes approval-stop approve REQUEST_ID
cat approval-demo.txt
hermes approval-stop show
```

The file should contain `Approved locally.` and the pending request should be `null`. Try the same ID again. You should get `No matching pending request.`

For a refusal, run the demo in another empty directory and use `hermes approval-stop deny REQUEST_ID`. No file should appear. If the command is missing, check the active home and plugin discovery. Ordinary chat won't run this gate.

## Try a real turn

Keep the same terminal and profile. Choose your own local configuration with `hermes model` if needed. A real inference call may cost money.

```sh
printf '%s\n' 'Use write_file once to put the word hello in greeting.txt.' | hermes approval-stop ask
hermes approval-stop show
```

Check the actual proposal. A reply with no tool request leaves nothing to approve. If the proposed action looks right, use the approval command above from the original working directory. Otherwise deny it. The request expires after 15 minutes. Deny an expired request before starting another.

## Where the turn ends

Read [StopBeforeDispatch in the plugin](../plugins/approval_stop/__init__.py). Its `_execute_tool_calls` method replaces dispatch on one local agent instance. It records a skipped result for each call and sets a halt decision. The Hermes tool round returns `break` before another inference step. A failed save also leaves the tool unexecuted. The [tests](../tests/approval_stop.py) check the break and verify the original executor received zero calls.

The local operator can approve the saved tool and arguments once. The plugin checks the current profile's enabled tools again and consumes the request before dispatch. A crash or timeout can leave the outcome unknown. Check the destination before making another request. Approval runs one action through the Hermes tool registry. It doesn't start another model turn. A chat reply like “yes” or a teammate's message can't approve through this command.

## Scope and limits

- Only the guarded CLI entry point has this behavior. Regular chat, Desktop, scheduled jobs, `team.py ask` and child handoffs run separately. Approving delegation can launch a child with its own tools. A shell command can perform multiple actions.
- Use a trusted local account. Anyone with access to the same account could edit local state or run other commands. The pending file contains the arguments in plain text under `$HERMES_HOME/approval-stop/`. Keep secrets out of requests. Never give untrusted agents access to the operator terminal or this directory.
- One outstanding proposal per profile. The gate covers local tool dispatch only. It cannot cancel work already running or control remote tools executed during inference. Tool handlers, hooks and files can change between review and execution. Enforce sensitive operations at the service too.
- This uses internal Hermes turn interfaces. Run the compatibility test after updates. Some tools require a live session and may refuse standalone execution. Keep existing tool-level permission checks enabled.

## Run the tests

From the repository root, run `python3 -B tests/approval_stop.py` for local state, expiry, denial and replay tests. With a Python interpreter that can import Hermes, run `python3 -B tests/approval_stop.py --hermes` to exercise the actual Hermes tool round with synthetic calls. The test stubs validation, staging and metrics. It doesn't contact a model or run a purchase, deployment or other external action.
