# Throwaway test script

Answers one question before any app is built: can frame differencing score one shot at a time from a webcam on the TV? Delete or replace it once answered. It does not choose the app's language.

```bash
pip install -r requirements.txt
python test_score.py                      # synthetic self-check
python score.py recording.mp4 --manual 10,9,8,9
```

On the first picture (clean target), click the top, right, bottom and left edge of the black circle. The points are printed; pass them back with `--points` to repeat a run. Results go to `out/`: `shots.csv` and one rectified picture per shot, with the expected rings drawn in green. **If the green rings do not sit on the printed ones, the scores are not to be trusted.**

A source can also be a folder of pictures, one per state: clean, after shot 1, after shot 2, ...

Not handled: CRT tube curvature, a camera that is moved by more than a small shake, and a pellet passing cleanly through an existing hole (nothing to see). Confidence values are uncalibrated, and the thresholds at the top of `score.py` are untuned on real recordings.

## Ring geometry

`rings/` answers a second question: once the hole is found, can the printed rings alone give the score and the "check this" flag? They can, on 31 of 32 test photos, and the other is flagged. It does not find the hole; positions were marked by hand in the JSON files there. Lessons are in the [decision log](../docs/decision-log.md#lfm2-vl-and-smolvlm-test-2026-12-28).

```bash
python rings/rings.py     # value, distance to the nearest line, flag
python rings/jitter.py    # how exact the hole position must be
```
