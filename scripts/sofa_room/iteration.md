# Incremental room review

Run in a working copy with the seven masters present. Set `BLENDER` to
the Blender executable if it is outside PATH. Start the cache **before**
editing. The first run regenerates all six authored masters and the
fixtures. The accepted chair is copied as supplied.

```sh
python3 scripts/sofa_room/iterate.py --draft
# Edit ROUGHNESS in scripts/sofa_room/leather.py and repeat.
python3 scripts/sofa_room/iterate.py --draft
```

Open `.sofa-room-review/draft/current/` to inspect the latest set. Each
run loads a temporary standalone copy through the published loader when
a room capture is needed. The draft uses one Cycles sample at 320 × 240,
rotated for portraits. For a full review run without flags. This also
refreshes affected public master previews and their bundled copies.
Use `--skip-review` for the masters, previews and assembly alone.
`--meshes-only` skips all renders. Both that option and `--draft` leave
public previews pending. After assembly, refresh the
[public room previews](delivery.md) separately.

```sh
"$BLENDER" -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/preview.py
```

The original `before` and `after` pairs remain separate.

For an offline comparison with original photographs in `heic_images/`,
use Python with Pillow and pillow-heif. For example, run

```sh
python3 scripts/sofa_room/compare.py --current --draft
```

Open `.sofa-room-review/draft/current.html` locally. Omit `--draft` after
a full review. Click to inspect native pixels. The first use of each
photo stores a full-size oriented image and its dimensions, mean and
standard deviation of 8-bit grayscale values. The sheet reuses those
measurements until the source, converter or decoded result changes.
Each version of a photo and converter has a distinct file name so
archived sheets retain their original reference pixels. Keep the shared
`references/` folder beside the archived runs. Changes to a photograph
do not automatically alter the measured constants in the procedural materials.

## Dependencies and public previews

- The CLI checks source and output bytes and Blender build information.
  See `RECIPES` and the assembly inputs in `iterate.py` when adding
  generators. A leather change refreshes both sofas. Board changes
  reach the stool, both cabinets and the architectural finishes.
  The private leather cache shares one set of arrays between the two
  masters. The standalone preview key includes the exported meshes,
  loader, metadata and rendering code. The packaging step copies only
  changed bytes and rewrites the repository link in the bundled notice.
  It records the copied GLBs, PNGs and loaders under
  `.sofa-room-review/packages/`. Keep this record between builds so a
  rename retires the old copy. Untracked and locally edited retired
  files are left in place. Check them before distributing a bundle.
- `review.py -- current` can refresh an already assembled room directly.
  The room key includes fixtures, poses, loader, camera, lights, sampling,
  render code, furniture inputs and the previous PNG digest. Wide views
  include indirect and reflected contributions. Only the tight console
  gap excludes the seating behind the divider, and only with the
  verified camera, scene, trajectory and environment URDF. A change to
  any of those inputs restores all furniture dependencies for the crop.
  Edit room camera records in `cameras.py` and standalone shots in
  `studio.py`. Each room camera has its own cache entry.
- The public preview command also uses `refresh_views`. All furniture
  can contribute reflections and indirect light, so every room preview
  depends on all seven masters. Opening states are part of each camera
  record. The draft and delivery sets use separate caches.
- Keep the entire ignored `.sofa-room-review/` tree local. Run one
  authoring command at a time per checkout. To start over, move
  `.sofa-room-review/iteration/` aside. No photo or cache is required
  by the standalone room.

## Repeat the shared leather comparison

1. Make a disposable checkout. Set `ROUGHNESS = .398` in `leather.py`
   for a trial finish. Run the draft command once for setup. Save this
   starting state, including the private draft outputs and cache.
2. Duplicate it twice. Keep the cache in the incremental copy and omit
   `.sofa-room-review/` in the clean copy. Set `ROUGHNESS = .366` in both
   to restore the accepted finish. Run the draft command in each copy,
   adding `--no-reuse` in the clean one. This requires a fresh cache
   directory and disables sharing the maps even within that run.
3. Compare the room settings, decoded RGB pixels, standalone and
   bundled GLBs, URDFs, semantic files and placements. Check the
   seating and robot views, rear and front framing, grain at the
   arms, cushion join and reflection on the blade. Keep the same model,
   lighting, cameras and criteria across both reviews. Count builds
   and rendered views separately from model usage.
4. In a metered session record setup separately, then the input and
   output totals for each pass including image inputs, tool responses
   and retries. Divide clean total tokens by incremental total tokens
   only if both passes meet the same quality bar. Keep any private
   captures, logs and transcripts out of the bundle and issue.

## Measured draft comparison

The test used Blender 3.6.23 on the open room with the completed windows
and shell, one export thread, Filmic, seed 13 and the unchanged lights and
exposure in `review.py`. The two passes used the same authoring scripts
and the same review session. A separate smoke test exercised all 16
generated standalone previews at reduced resolution, including a missing
rear preview. A second pass reused all 16. The private sheet decoded 11
distinct local photographs at native resolution for the 14 review views.

| Pass | Masters built | Leather map sets computed | Fixture assemblies | Room captures rendered |
| --- | ---: | ---: | ---: | ---: |
| One-time trial setup | 6 | 1 | 1 | 14 |
| Clean edit | 6 | 2 | 1 | 14 |
| Incremental edit | 2 | 1 | 0 | 13 |

Only four files in the portable asset trees changed from the trial
during the incremental pass, the two sofa GLBs and their two bundled
copies. The accepted GLBs matched the checked-in files byte for byte.
The single large sofa and all three small sofas resolved to those
updated assets. The URDFs, semantic files and placements were unchanged.

The seating and low robot views showed the set together. The three
small sofa cameras covered the arm, rear and front at distinct placements.
The large sofa join at 22.3 cm, arm at 26.3 cm and blade at 24.8 cm
retained the separation, rounded edges and narrow reflection. The small
arm at 25.5 cm showed the same piping and highlight. Denoising softens
the grain at draft size. The byte comparison with the accepted exports
supplements the drafts for fine detail.

The clean and incremental copies matched byte for byte across all 188
files under the two asset trees. All 14 camera and lighting records
matched. There was no visible difference between the paired views.
Over decoded 8-bit RGB channels the largest per-view mean absolute
difference was 0.0211 or less. The maximum channel difference was 4 on
the large arm and at most 1 elsewhere, including the reused console
detail. The console image kept its original bytes and timestamp.
Setup took 169.4 seconds, the clean run 113.9 and the incremental run
71.1. Concurrent local jobs varied during the runs, so these times
describe only this machine and session.

Model usage telemetry was unavailable for setup, clean and incremental
passes. Input and output tokens including images, tool responses and
retries are unknown for each. The baseline-to-incremental token ratio
is unavailable and the 30× stretch target is unverified.
