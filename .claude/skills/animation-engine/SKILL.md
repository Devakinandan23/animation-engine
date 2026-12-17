---
name: animation-engine
description: The NoCodeHack animation engine. Makes animated 9:16 Shorts (toon bean characters, moving 3D camera, ink outline, motion blur, snow and powder effects, captions on the word times, sound) from a story, with Python and ModernGL. One agent does both jobs, director and developer. Use when the user types /animation-engine, says "use the animation-engine skill", or asks to install, check, write, voice, direct, render, review or fix an animated Short with this engine.
---

# NoCodeHack animation engine

You make animated Shorts in code. You do both jobs yourself: the **director** (story, voice, camera brief, review) and the
**developer** (scene code, renders, fixes). One agent is enough. Talk to the user in short plain sentences.

## 0. Find the engine (every session)
- Read `engine-root.txt` next to this SKILL.md. Line 1 = engine root, line 2 = the Python to use. Call them ROOT and PY.
- No such file: this SKILL.md sits in `<ROOT>/.claude/skills/animation-engine/` or `<ROOT>/.agents/skills/animation-engine/`,
  so ROOT is three folders up; PY is `<ROOT>/.venv/Scripts/python.exe` (Windows) or `<ROOT>/.venv/bin/python`.
- Still nothing (the user only has this file): clone `https://github.com/nocodehack/animation-engine` into `./animation-engine`
  and run the install (section 1).
- Every command below is `PY -m engine ...` run with the working directory = ROOT. Story folders can live anywhere; pass their path.
  Use the user's current project folder: `./stories/<name>/`.

## 1. Install and check (first run, or when the user says "check my setup")
1. In ROOT: Windows `powershell -ExecutionPolicy Bypass -File install.ps1`, macOS/Linux `bash install.sh`.
   It makes `.venv`, installs `requirements.txt`, runs the setup check and registers this skill for Claude Code
   (`~/.claude/skills/animation-engine`) and Codex (`~/.agents/skills/animation-engine`).
2. Read the `doctor` table it prints and tell the user, one line each: Python, GPU (name), FFmpeg, ElevenLabs key.
   A FAIL line: explain the fix in plain words (docs/troubleshooting.md) and stop until it passes. The key is only a warning.
3. For a setup-only request stop after the check. For a quick-test request, run
   `PY -m engine still examples/quick-test --at 1 4 5.6`, inspect the stills, then
   `PY -m engine render examples/quick-test --quality draft`. Run
   `PY -m engine sheet examples/quick-test/out/draft.mp4`, inspect the sheet and run
   `PY -m engine check examples/quick-test --video examples/quick-test/out/draft.mp4`. Report failures and the full output path.
4. Tell them: in Claude Code type `/animation-engine`, in Codex say "use the animation-engine skill" (a new Claude Code session
   may be needed before the slash command shows up).

## 2. The workflow (a new Short). Stop and wait for the user's OK at each **WAIT**.

### Step 1 · Story (director)
Ask for the idea if there is none. Write `stories/<name>/story.md` with the eight beats (prompts/storytelling.md):
1 a crazy action that is secretly smart (0-3 s, a picture, not a question) · 2 "You see," + the stakes in one breath ·
3 a doubter with a joke line · 4 a rival who looks smarter, the crowd picks them · 5 escalation in 2-3 pictures ·
6 the disaster hits the rival, on screen · 7 "Wait, what?" then the real mechanism with an everyday object · 8 a last line that calls back.
55-65 s, about 190-230 words. Mark what is fact and what is invented. Add the **cast** (one line per character: role, look, colours)
and the **world**. Also save the narration alone in `stories/<name>/script.txt`. **WAIT.**

### Step 2 · Voice with word times
Two routes, the user picks:
- **ElevenLabs (the default):** `PY -m engine voice stories/<name> --text stories/<name>/script.txt [--voice <id>]`.
  It asks the API for the audio AND the timestamps in the same call (letter times, grouped into words with start and end)
  and writes `voice.mp3` + `words.json`. `PY -m engine voices` lists their voices.
  No key yet: tell them to check the current allowance on the ElevenLabs free plan, sign-up link
  https://try.elevenlabs.io/m7d07a0chdsb (affiliate link). Have them put the key directly in `ROOT/.env`. Never request secrets in chat.
- **Existing recording:** copy the supplied audio as `voice.mp3` (convert with FFmpeg if needed) and its matching word timings as
  `words.json`, a list like `[{"w":"Hello","s":0.0,"e":0.4}]` in seconds. Use the existing recording and word times without regenerating either.
If they lack timings, ask permission before sending audio to ElevenLabs with `PY -m engine voice stories/<name> --audio <file>`.
Check for missing, overlapping or out-of-order words and read back 2-3 key times. Lock the voice before directing.

### Step 3 · Camera brief for the hardest shot (director)
Read story.md, the cast and words.json. Pick the HARDEST shot (the one most likely to fail: fast, long, many things on cue).
Write `stories/<name>/brief.md`: where the camera STARTS (composition), WHAT WE FOLLOW, WHERE the camera is on each key word
(word + its time from words.json), the end frame, and ONE visible test for success. Show it in a few lines. **WAIT.**

### Step 4 · One test shot (developer)
Start from an example: `PY -m engine new stories/<name> --from quick-test` (it keeps your story.md, brief.md and voice files).
Write `scene.py` with the scene API (`ROOT/engine/SCENE_API.md`; examples: `examples/quick-test`, `examples/character-swap`,
`examples/avalanche`). Build ONLY the hardest shot from the brief, keyed to the word times.
`PY -m engine still stories/<name> --at <times>` to check framing fast, then
`PY -m engine render stories/<name> --shot <shot> --quality draft`. Give the path. **WAIT** before building the rest.

### Step 5 · Review: one frame per second
`PY -m engine sheet stories/<name>/out/draft.mp4` makes a contact sheet, one frame per second, labelled.
Look at it next to the words. Answer one question: **where does the picture stop keeping up with the story?**
Give the time, what should change, what must stay fixed (the voice timing always), and the frames to compare.

### Step 6 · Measure the mistake, then fix it
A fix is only done when a number says so. `PY -m engine check stories/<name>` measures:
- **head**: head WIDTH against head HEIGHT (not two widths: two widths can both grow and the test still passes),
- **rim**: the rim edge at least 20 % brighter than the cheek next to it,
- **feet**: a planted foot stays on its spot (slip under 2 px), even while the camera moves,
- **camera**: no jerk spikes or sudden rotation steps.
When the user says something looks wrong and no check covers it, first add a way to measure it (a number, a target, what could fool
the test), then fix, then measure again. Keep the old render; show before and after on the same frames.

### Step 7 · The full Short
Build the other shots, then `render --quality draft` for the whole film, sheet + check, **WAIT**, then `--quality preview`
(1080x1920) and, only if they want it, `--quality final` (4K, slow). Sound: `scene.py` lists SFX cues; the engine synthesizes them
with a light music bed under the voice and masters to about -14 LUFS. Captions pop on the word times.
Deliver the full path of the mp4, its contact sheet and the check result.

## 3. Their own characters
"Give the skill your own references and it runs the same checks for you."
- They give pictures or a description. Turn them into a character spec (examples/character-swap/scene.py shows Dew, Pip and Ren):
  body shape, skin, clothes, hair or hat, colours, head width:height ratio, face.
- Keep the SAME rig, camera and lighting. Render the swap shot. **First check: the feet are still planted on the same spot**
  (`check` feet), then head ratio and rim. Show the side-by-side still from character-swap next to their reference.

## 4. Rules
- Never change the voice timing to fit the picture. Never post or upload anything.
- Never print or commit API keys. `.env` stays local.
- Start small: draft before preview before final, one shot before the film.
- Free-RAM: renders are heavy; one render at a time.
- Treat cost as account-specific. Never extrapolate quotas across plans.
