# What happens when I talk to a speaker?

Ask “What time does the workshop start?” and a useful first sentence is “It starts at noon.” Try listening to a long introduction before you get the time and you'll understand why the [Voice prompt](../profiles/voice/SOUL.md) starts there.

## My setup

I use a separate [Hermes Voice project](https://github.com/majorminorlabs/hermes-voice) with an Echo and Home Assistant. The speaker handles audio. Home Assistant Assist handles the speech pipeline. The conversation integration sends the turn to a Hermes profile and can stream the answer back for speech. A stable conversation identifier lets related turns stay together.

```mermaid
flowchart LR
  Speaker[Supported speaker] -->|Audio| Assist[Home Assistant Assist]
  Assist -->|Text and session ID| Bridge[Hermes Voice integration]
  Bridge -->|Request| Voice[Hermes voice profile]
  Voice -->|Reply| Bridge
  Bridge -->|Text for speech| Assist
  Assist -->|Audio| Speaker
```

Conversation, device control and delegation are separate capabilities. Hearing an answer confirms the conversation path. It tells you nothing about which lights the profile can operate or who is allowed to ask it to do that.

## What comes in this download

Voice is a text profile with instructions for spoken answers. It has no outgoing team routes. The kit doesn't install audio software, pair an Echo, connect a home automation service, recognize the speaker's identity or grant control over devices.

Try this in **one interactive chat** after configuring Voice. Two separate `team.py ask` calls start fresh conversations.

```sh
HERMES_HOME="$team/profiles/voice" hermes chat
```

1. Say “The workshop starts at noon on Friday. What day is it?”
2. Follow up with “And what time?” Check that it answers noon without asking which workshop.
3. Start a fresh chat. Don't rely on the same context carrying over. A correct guess alone doesn't prove a memory was saved.

## Adding hardware separately

Check device and software compatibility in the [speaker setup notes](https://github.com/majorminorlabs/hermes-voice/tree/main/devices/echo) before changing anything. Test the text conversation, microphone transcription and spoken playback separately. If a follow-up fails only on the device, check whether the integration continued the same conversation.

If you add home automation, start by reading the state of one test lamp. For a control test, explicitly request a reversible change and verify the actual lamp and the resulting state. A spoken “done” isn't verification.

If you want voice delegation, start with a draft-only task. Review all downstream routes first. A route to Operations can lead to Builder. Keep sensitive actions behind an authenticated channel. Anyone near a shared speaker may be able to issue a request.
