```
Install the animation-engine skill from github.com/nocodehack/animation-engine and check my setup.
```

Paste the line above into **Claude Code** or **Codex** in an empty folder. It downloads the engine, installs what it needs and checks your setup (Python, GPU, FFmpeg). Then type **`/animation-engine`** in Claude Code, or say **"use the animation-engine skill"** in Codex.

<details>
<summary><b>What the agent does</b> (or do it by hand)</summary>

```
git clone https://github.com/nocodehack/animation-engine
cd animation-engine
powershell -ExecutionPolicy Bypass -File install.ps1     # Windows
bash install.sh                                          # macOS / Linux
```
The installer makes a private `.venv`, installs `requirements.txt`, registers the skill for Claude Code (`~/.claude/skills/animation-engine`) and Codex (`~/.agents/skills/animation-engine`), and runs the setup check `python -m engine doctor`. The quick-test runs separately after setup.
</details>

<p align="center">
  <img src="docs/img/banner.png" alt="NoCodeHack animation engine: one story in, an animated Short out" width="100%">
</p>

<!-- VIDEO_LINK: <p align="center"><b><a href="VIDEO_URL">▶ Watch how it works</a></b> &nbsp;·&nbsp; <b><a href="GUIDE_URL">Step-by-step guide + all five prompts (free, by email)</a></b></p> -->

<table align="center">
  <tr>
    <td align="center"><img src="docs/img/tower.gif" width="240" alt="The bell tower: the cannon fires at dawn"><br><sub><b>Every sunrise</b> · the cannon on the bell tower</sub></td>
    <td align="center"><img src="docs/img/flight.gif" width="240" alt="The skier carves one perfect turn"><br><sub><b>One perfect turn</b> · one camera move, no cut</sub></td>
  </tr>
</table>

<p align="center"><sub>Frames from our avalanche Short, made with this engine: Python + ModernGL, no Blender, no hand animation.</sub></p>

---

## How it works

<img src="docs/img/how.png" alt="How it works: story in eight beats, voice with word times, camera brief, one test shot, review and measure" width="100%">

The skill does both jobs, **director** and **developer**, so one agent is enough. Claude Code or Codex, whichever you have.

1. **Story in eight beats.** A crazy action that is secretly smart, "you see" and the stakes, a doubter, a rival who looks smarter, escalation, the disaster, *"wait, what?"* with an everyday analogy, and a callback. Cast and world included.
2. **Voice with word times.** The skill makes the voice through the ElevenLabs API and asks for the timestamps in the same call: every letter comes back with its time, and the engine groups them into words with a start and an end. Or supply a recording with word times. From here the voice is locked and the picture follows it.
3. **Camera brief.** It picks the hardest shot and writes where the camera starts, what it follows, and where it must be on each word.
4. **One test shot.** It codes that shot as a scene (`scene.py`), renders a 540 x 960 draft and waits for you.
5. **Review, then measure.** One frame per second on a contact sheet, and one question: *where does the picture stop keeping up with the story?* Fixes are measured, not guessed.

<img src="docs/img/sheet.jpg" alt="Contact sheet, one frame per second, seconds 36 to 41 of the avalanche Short" width="100%">

## Give it a way to measure the mistake

When an AI agent keeps making the same mistake, give it a number. `python -m engine check` measures:

| Check | What it measures | Target |
|---|---|---|
| **head** | head **width against height** (two widths grow together when a face is stretched, so the test would pass) | the ratio in the character spec |
| **rim** | the rim-light edge against the cheek beside it | at least **20 % brighter** |
| **feet** | a planted foot on screen while the camera moves | under **2 px** of slip |
| **camera** | speed, acceleration, jerk and rotation per frame | no isolated spikes |

## Your own characters

<img src="docs/img/cast.jpg" width="100%" alt="Dew, Pip and Ren waving from the same spot in a snowy clearing">

<p align="center"><sub><b>Dew &nbsp; · &nbsp; Pip &nbsp; · &nbsp; Ren</b> &nbsp; / &nbsp; Same camera, same light, frame 108</sub></p>

Give the skill a few reference pictures (or a description) per character. It builds them on the **same rig, camera and lighting**, then runs the same checks on them, starting with the quickest one: **are the feet still planted on the same spot?** `examples/character-swap` does it with Dew, Pip and Ren.

## What's inside

```
engine/            the ModernGL engine: renderer, characters, environments, camera, lighting,
                   animation, particles, audio (synth SFX + music), voice (ElevenLabs),
                   export (captions + H.264), review (contact sheets), checks
examples/
  quick-test/      Dew and a surprise snowfall in two shots, six seconds
  character-swap/  the same shot with Dew, Pip and Ren
  avalanche/       the hardest shot of our avalanche Short, with its voice and word times
prompts/           five basic prompts: story, voice, direction, test shot, review
docs/              installation, workflow, custom characters, troubleshooting
.claude/skills/    the skill for Claude Code      .agents/skills/  the same skill for Codex
install.ps1        Windows installer              install.sh       macOS / Linux installer
```

## Try the six-second story

In Claude Code, type `/animation-engine render the quick-test`. In Codex, ask *Use the animation-engine skill to render the quick-test.* Dew hears a rumble in the clearing. Watch his expression just before the cut.

[Setup](docs/installation.md) · [Direct a shot](docs/workflow.md) · [Change the cast](docs/custom-characters.md) · [Fix a failed check](docs/troubleshooting.md)

## Google Cloud Chirp 3 HD narration

For English scripts, install the Google Cloud CLI, FFmpeg and whisper.cpp
(`brew install whisper-cpp` on macOS). Enable Cloud Text-to-Speech and billing
in a Google Cloud project. From the repository root, run:

```sh
gcloud auth application-default login
curl -fL --create-dirs -o .cache/ggml-base.en.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.en.bin
```

Set `ENGINE_VOICE_PROVIDER=chirp` and `GOOGLE_TTS_PROJECT=your-project-id` in
the local `.env`. Optionally set `WHISPER_MODEL` to another whisper.cpp model path.
Use the engine's virtual environment:

```sh
python -m engine voices --provider chirp
python -m engine voice stories/my-short --text stories/my-short/script.txt --provider chirp
```

Achernar is the default. Select another listed voice with e.g.
`--voice en-US-Chirp3-HD-Charon`. Each synthesis sends up to 5,000 UTF-8 bytes
of text to Google and may incur usage charges. Whisper estimates word starts
locally. The script supplies the caption text, unmatched words share the gap
between recognized words, and each caption ends at the next start or the
last speech boundary. Check the timing before directing shots. Successful
runs replace `voice.mp3` and `words.json`. A poor transcript match stops the
command before replacement, but Google may already have billed synthesis.

Without a provider setting the engine defaults to ElevenLabs. Use
`--provider elevenlabs` to override Chirp for one command, including
`--audio` transcription, which uploads the recording to ElevenLabs.

## Commands

The skill uses the Python interpreter in `.venv` from the repository root.

```
python -m engine doctor                                   check Python, GPU, FFmpeg, ElevenLabs key
python -m engine voice stories/my-short --text script.txt make voice.mp3 + words.json (word times)
python -m engine still stories/my-short --at 1.5 3 6     quick stills
python -m engine render stories/my-short --quality draft  draft 540p / preview 1080p / final 4K
python -m engine sheet stories/my-short/out/draft.mp4     contact sheet, one frame per second
python -m engine check stories/my-short                   head / rim / feet / camera
```

## Requirements

- [Claude Code](https://claude.com/claude-code) **or** [Codex](https://developers.openai.com/codex), one is enough
- Python 3.10+ (the installer puts everything else in a private `.venv`, including FFmpeg if you don't have it)
- A GPU with OpenGL 3.3 (any recent NVIDIA, AMD or Intel; tested on Windows 11 with an RTX 3080 Ti laptop GPU)
- For the voice: an [ElevenLabs](https://try.elevenlabs.io/m7d07a0chdsb) account (affiliate link). The free plan gives 10,000 credits a month, enough to try it. Or use your own recording.

## What it costs

The engine is free. Choose one agent. Our creator estimates the avalanche experiment used about **3% of his weekly Codex allowance**, including both rendering approaches and the 4K master. That was one project on one account. Check your plan’s meter before and after the six-second draft to see your own usage. Rendering happens on your machine. Voice generation may cost extra.

## FAQ

**Who built it?** Claude and GPT-6.3 Astra, together, directed by NoCodeHack. You can run it with just one of them.

**Do I need to know 3D or animation?** No. The agent writes the scene code and runs the checks; you judge the frames.

**Does it work on Mac or Linux?** The engine ships `install.sh`, but we only tested it on Windows. Issues welcome.

**Something failed?** See [`docs/troubleshooting.md`](docs/troubleshooting.md), or ask the agent: *"check my setup"*.

## Licence

Apache 2.0 (see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE)). Use it, change it, make money with it. If you republish the engine itself, keep the `NOTICE` file. The caption font (Fredoka) is under the SIL Open Font License.

<p align="center"><sub>Made by <a href="https://www.youtube.com/@nocodehack">NoCodeHack</a></sub></p>
