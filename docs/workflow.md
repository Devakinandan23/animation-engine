# From a line of narration to a shot

Work from the repository root with its virtual environment active. In PowerShell, use `.venv\Scripts\python.exe` in place of `python` if you have not activated it.

## Direct the story

Use [the story prompt](../prompts/storytelling.md) to draft a storyboard. Put a picture, an action and a line of narration on each beat. Mark the verified fact and invented details separately. Describe the cast, the place and a prop that will return. Get approval before spending credits.

| Beat | Question for the first frame |
| --- | --- |
| 1 · Hook | Which action looks absurd at first glance? |
| 2 · Stakes | Who has something to lose today? |
| 3 · Doubt | Who says what the viewer is thinking? |
| 4 · Rival | What visible advantage makes the other choice tempting? |
| 5 · Escalation | How can two or three pictures make the choice feel irreversible? |
| 6 · Reversal | Where does the advantage disappear? |
| 7 · Explanation | Which familiar object demonstrates the cause? |
| 8 · Callback | How does the opening prop change meaning? |

## Lock the recording

Save the story and script in `stories/first/`. If you already have audio and timestamps, put `voice.mp3` and `words.json` there. Each item in the array has a word `w`, start `s` and end `e` in seconds. Check the first and last words against playback, including any silence.

For new speech, put your ElevenLabs key in the local `.env`. The [voice prompt](../prompts/voice.md) uses `python -m engine voice stories/first --text stories/first/script.txt`. This sends text to ElevenLabs. The response includes audio and character timings. Spaces close words. A recording without times can be sent for transcription with `--audio recording.mp3`. Both calls may consume credits. Keep earlier takes in separate folders.

## Test the hardest move first

Read the [camera brief](../examples/avalanche/brief.md). Pick the narrowest timing window and use [direction](../prompts/direction.md) to state the start, subject and deadline. Check duplicate words by occurrence. Subtract the scene’s audio offset before building camera keys. Round only when choosing a frame.

```sh
python -m engine new stories/first --from quick-test
python -m engine still stories/first --at 0 3.2 3.4 4.3 5.6
python -m engine render stories/first --shot snowcap --quality draft
```

These times and shot name belong to the example. Replace them when you change the [scene](../engine/SCENE_API.md). The [generation prompt](../prompts/generation.md) asks for one shot. Save approved drafts elsewhere before reusing the same output name.

## Review a full draft

```sh
python -m engine render stories/first --quality draft
python -m engine sheet stories/first/out/draft.mp4
python -m engine check stories/first --video stories/first/out/draft.mp4
```

Read each second beside its spoken line. Where does the picture stop keeping up with the story? Watch those seconds at normal speed and frame by frame. A sheet can miss a blink, a bad cut or a single black frame. Use [review](../prompts/review.md) to name one visible failure, choose a measurement and compare identical frames on the next pass. Preserve the word clock. Get approval before the 1080 × 1920 preview and again before a 2160 × 3840 final.
