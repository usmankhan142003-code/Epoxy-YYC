Rough film (480p, Seedance 2.5 drafts, made 31 Dec 2026). Finish each in 1080p from its draft within 7 days, 16 credits per second.

| Clip | Part | Seconds | Draft job |
|---|---|---|---|
| r1 | street to front door | 4 | 9d7fe7dc-933c-48c1-944e-0923440f1aa8 |
| r2 | front door to living room | 11 | 1233cd86-e950-48b2-8846-64862e3d0673 |
| r3 | hall, stairs, front bedroom | 12 | d3c2a150-1895-4d40-bff4-39de01da9dbb |
| r4 | second bedroom, primary, ensuite | 9 | dcc0076c-bc01-46ab-93f5-3e2cda4e823a |

`join.py` joins the clips and brightens the dim halls.

## Clip 3 redo
- New r3 draft job: 318403a1-9dde-4c18-9cd5-ed65ec89ddfc (closed door, dark entry closet, straight skirt, white risers). r3-old.mp4 is the previous take.
- tidy3.py paints out two pictures the AI added (upstairs hall, front bedroom) and keeps the garden view from the old take for the first second. It needs the frames of both takes (s3 = old, s3b = new, output s3c) and must be redone on the 1080p version.

## 1080p finals
- r1-1080p.mp4: job cfee4d56-8495-4f69-947c-b9efb90bc920, 64 credits. Matches the draft frame for frame. Finalizing needs draft_job_id, resolution 1080p AND the original prompt.
- Still to do by about 7 Jan 2027: r2 (176), r3 (192), r4 (144). The door/stairs fix and tidy3 must be redone on these.
- All four 1080p clips are done: r2 job 0412e7be-7078-4e05-b261-cf53b6156d61, r3 c288e165-fb4b-4af2-b097-a11a5ef84369, r4 f30a54a7-9637-47ce-bcc2-d70bb05717a4. No rough clips are left to finish.
- walk-1080p.mp4: joined film, 872 frames, 24 fps. Order: doorfix_hd.py, tidy3_hd.py, bridge.py (7 in-between frames where clip 2 meets clip 3), join_hd.py.
- Optical-flow smoothing to 60 fps bent the walls in fast turns. Do not use it.

## 60 fps version (`walk-1080p-60.mp4`), 0 credits
Order: `trk2.py` → `stair2.py`/`stair3.py` (stairs behind the door locked to the door frame) → `doorfix_hd3.py` → `join_hd.py` → `seam12.py` (hides the sideways jump between clips 1 and 2) → `mot.py` + `times.py` → `rife60v.py`.
- The AI clips are not evenly timed: about every 4th frame jumps double. `times.py` measures this and puts each frame at its true time. Smoothing without it gives stutter.
- Around the front door, neighbouring frames are zoom-aligned before smoothing, or the railing bars go wavy.
- Never run `join_hd.py` while `rife60v.py` is reading its frames.
