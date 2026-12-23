# Where does the time go?

If I've already got the paragraph I want edited, I can send it straight to Editor. If we've just spent an hour debugging the thing the paragraph describes, I'd rather have Builder send the details. One saves a round trip. The other saves me figuring out what to copy.

## My setup

I use short, answer-first replies for Voice. My editorial adapter can check an existing job while I wait for a draft. That matters when a slow response makes it tempting to ask again. I don't have a controlled benchmark for the whole team or a hardware recommendation for this workflow.

## In the template

Eight profiles are eight configurations. Installing them starts no inference workloads. For a handoff the calling tool launches a child chat and waits for the result. Operations → Builder → Editor adds another wait along the way. Separate chats can still overlap, and a gateway or inference server can stay running after a reply.

The plugin has a 600-second timeout per child call. It doesn't automatically retry or provide a job lookup. A timeout doesn't prove the underlying work stopped. Check the recipient before repeating a request with side effects.

## Compare two paths

Configure Operations and Editor as described in the [README](../README.md). Set `team` to the installed team directory. These calls use your configured service and may cost money.

```sh
brief='Write one sentence saying the workshop opens at noon Friday.'
time python3 team.py ask "$team" editor <<< "$brief"
time python3 team.py ask "$team" operations <<< "Ask Editor via team_handoff. Return the draft unchanged. $brief"
```

Use Bash or Zsh for these commands. Check the Operations history for the actual tool call. If Operations wrote the sentence itself, label that trial as a missed handoff. Quiet mode measures time to completion here. To measure when the first words appear, use an interactive conversation instead.

Record the first run separately, then alternate the order a few times. Keep the same inputs and settings. Compare total time, number of tool calls and whether the answer preserved the day and time. If the results are close, don't draw a conclusion from one run.

## If you host inference locally

- Start with one request at a time. Watch memory use, queue time and active requests at the server. A profile count alone tells you very little about hardware needs.
- Try two independent, short requests at once. If both slow down, compare a lower concurrency limit with the same workload. The template has no GPU scheduler or background job manager.
- If a parent waits on a child, make sure the child can get a turn. A single lock held for the entire parent conversation can leave both waiting. Limit concurrent inference calls at the server instead.
- For simple edits, paste the relevant text, name the desired length and ask for a direct answer. Inspect the trace for repeated searches or unnecessary handoffs before changing settings. Keep checks that catch real errors.
