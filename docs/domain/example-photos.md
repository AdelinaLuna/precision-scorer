# Example photos

13 unedited photos (2016 to 2025), in `prototype/testdata/`. Location, serial and owner metadata were removed; phone model, date and time are still there. **Remove such metadata from any new photo before adding it: this repository is public.**

| Group | Count | Shows | Use |
|---|---|---|---|
| `tv-feed/` | 4 | Picture of the target on a CRT TV | Expected input |
| `paper-closeup/` | 5 | Card filling the frame | Ground truth |
| `paper-handheld/` | 2 | Whole card, tilted | Harder target finding |
| `context/` | 2 | Card in front of the TV; a different target with pen-circled holes | Setup; old holes |

Seen in the TV photos: rings appear as ellipses, scan lines, colour tint, a rolling band, cropped edges, small and merging holes. The TV has a video input on its front panel. All of them show finished cards, so shot-by-shot detection cannot be tested with them.

`tv-feed/` also holds two edited copies of the 33-2 photo: `... (2).jpg` with three of its four holes left, and `... - Copy.jpg` with two. With the original and the one-shot copies they make a rough stand-in for a series, shot by shot. The 74-6 photo is also in `one-shot/tv-capture/`.

A further 34 one-shot photos (20 of cards, 14 of the TV), added 2026-12-28, are in `prototype/testdata/one-shot/`. Most are heavily edited, so they do not represent real input; see the README there.
