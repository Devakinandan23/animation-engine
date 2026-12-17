# Camera test · One turn

The production question was whether the audience could follow the skier, the break and the threatened building without a cut. This example ports that flight and the next reaction shot. The complete recording supplies the story clock. The other shots are described in [story.md](story.md).

**Start** wide on the ridge, then arc in to the skier’s goggles. **Follow** the skier’s carve, hand off to the moving snow and get ahead of it. **Finish** looking toward the hotel. Keep the red cap readable until the snow takes over.

| Cue | Narration | Scene | Picture |
| --- | ---: | ---: | --- |
| Start | 34.600 s | 0.000 s | Frame the skier |
| turn | 38.103 s | 3.503 s | Read the skis and the change of direction |
| hotel | 41.063 s | 6.463 s | Balconies in view |
| Cut | 43.300 s | 8.700 s | Switch to the reaction |

The deadline is 2.960 s. Compare the nearest frames 105 and 194 with the targets. Watch the entire move for drift, clipping and distracting rotation. Times are design cues. Judge the resulting framing separately.

```sh
python -m engine still examples/avalanche --at 0 3.503 6.463
python -m engine render examples/avalanche --quality draft --shot flight
python -m engine sheet examples/avalanche/out/draft.mp4
```

The example is a reconstruction using the shared engine. It does not contain a full rendered movie.
