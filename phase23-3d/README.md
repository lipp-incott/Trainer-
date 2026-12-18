# Trainer Log — Phase 23 3D engine (prototype, not release-approved)

This separate research branch supersedes the *production direction* of the earlier 2D
illustrations, not the current application manifest. No change to application code, catalog,
client data, exercise identity, production assets or rollout configuration is intended.
Every model, movement, equipment mesh and surface mask in this prototype was authored
for Trainer Log. No code, rig, motion, image, model or texture was copied from the six references.

## Reference research and decisions
| Project | What we studied | Trainer Log approach | Rights gate |
|---|---|---|---|
| [OpenGym3D](https://github.com/AssiamahS/opengym3d) ([pipeline](https://github.com/AssiamahS/opengym3d/blob/main/docs/ASSET_PIPELINE.md), [factory](https://github.com/AssiamahS/opengym3d/blob/main/docs/FACTORY.md)) | Headless Blender assembly, retargeting, asset specifications, skeletal checks, prop and preview exports | Original recipe-to-scene pipeline, per-frame kinematics and eventually collision checks | MIT software; asset rights vary by source, including captured and Mixamo motions. None incorporated. |
| [Form / exercise-animations](https://github.com/blwsk/exercise-animations) ([motion design](https://github.com/blwsk/exercise-animations/blob/main/docs/motion-design.md), [provenance](https://github.com/blwsk/exercise-animations/blob/main/THIRD_PARTY_ASSETS.md)) | Shared skinned body, muscle atlas, constrained grip/foot contact, deterministic rendering | One character and equipment kit; rest-coordinate muscle masks and authored joint targets | MakeHuman base provenance states CC0; project and other assets require separate verification. None incorporated. |
| [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) | Named structures and anatomical atlas hierarchy | Plan named superficial muscle mesh regions; do not present approximate mask as medical atlas | [License notes](https://github.com/Z-Anatomy/Models-of-human-anatomy/blob/master/License.txt) and README identify attribution/share-alike and source-specific conditions; no import. |
| [Mesh2Motion](https://github.com/Mesh2Motion/mesh2motion-app) ([preview generator](https://github.com/Mesh2Motion/mesh2motion-app/blob/main/src/preview-generator/README.md)) | Skeleton adaptation, retargeting, GLB and deterministic video previews | Bake rig in Blender; publish review video first; GLB can be evaluated later | README identifies MIT code and CC0 art; verify individual assets before any import. |
| [MPFB2](https://github.com/makehumancommunity/mpfb2) ([license](https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.md)) | Parametric human modeling, base topology, rig/morph fitting | Future candidate for improved anatomy if owner permits; current mesh is entirely authored | GPLv3 software, CC0 bundled base assets according to license; outputs have stated separate terms. No import; explicit owner approval required. |
| [OpenSim](https://github.com/opensim-org/opensim-core) ([license](https://github.com/opensim-org/opensim-core/blob/main/LICENSE.txt)) | Musculoskeletal modeling, kinematics and dynamics | Future independent reference for ROM and joint validation; cannot infer muscle activation from our surface masks | Apache 2 core; models and dependencies separate; no import. |

## Working prototype
- Blender 4.3.2 headless; a single parametric sculpt with the same 17 deformation bones
  and rest-coordinate anatomical mask definitions for all three lifts.
- An authored mesh from cross-sectional lofts and surface muscle volumes, voxel union,
  smoothing, weighted armature deformation. No external assets.
- Original model geometry: steel bar shaft, sleeves, collars, 450-mm plates, bench pad,
  frame and rack. All bar parts are parented to one animated transform.
- Analytic two-bone IK and baked per-frame pose matrices in metres. Fixed floor targets
  and bar palm-center targets. Each exercise recipe is independent of mesh construction.
  The three lift-specific motion functions remain implemented in Python; the JSON recipe
  selects the motion and mask rather than providing a universal motion editor.
- Camera: orthographic three-quarter view, charcoal environment, titanium-gray character,
  crimson primary and muted red secondary muscles. 512x512 square, 20 fps, 4-second
  closed cycle, H.264 MP4 with no audio and web-optimized metadata.
- Bench press: unracking/reracking omitted; one working rep. Back squat: already unracked.
  Conventional deadlift: floor to standing and return. Not individualized prescriptions.

## Run
From this directory, Blender 4.3+ with numpy available in its bundled Python, and FFmpeg:
```sh
./render.sh bench
./render.sh squat
./render.sh deadlift
```
Each creates a compressed native Blender scene, PNG frame sequence, technical QA JSON,
H.264 MP4 and poster. Temporary scene/frames are not needed for mobile application.
Regenerate using the source; don't commit temporary frames.

## Quality gate
These are **real 3D engineering prototypes, not anatomically approved client assets**.
The skin topology, face, hand articulation, shoulder/scapular motion, trunk/pelvis
interaction, muscle region borders, physical contact and collision require refinement.
Surface highlighting indicates intended target areas, not measured activation. The
analytic checks test joint reach, bone lengths, **evaluated** palm markers and ankle
locations, and bar loop closure; these do not prove mesh-level contact or biomechanics.
No force simulation, motion capture, medical review, or phone test has been performed.
In particular, the current original character is mannequin-like; before mass production
review a higher-fidelity character and physical mesh contacts. Validate separately with
the owner/coach using side and front views. Do not silently lower the quality bar.

## Integration guidance for Claude Thread 3
Leave the existing 1.2.8 animation player and its held assets unchanged. These files are
isolated review fixtures only, with no approved asset IDs. Once visually and technically
approved: map exact catalog ID to versioned MP4 and poster, keep static picture fallback,
load video only when exercise detail is opened; use muted/playsinline, loop, preload=none,
poster, release media on close, no autoplay when reduced motion is enabled or on background
tabs. Cache immutable hashed versions under existing player rules; no client database
migration, identity changes or automatic bulk enablement. Test iOS and Android on slow
networks, memory and touch close behavior. Keep a per-asset approval record; do not enable
an animation just because file encoding and rig checks pass.

## Next gates
1. Owner review of bench prototype and desired fidelity.
2. Improve character topology (hands, shoulders, torso, legs), muscle-mask boundaries,
   multi-angle evaluation and mesh contact tests.
3. Coach review of bench, squat, deadlift. Then establish shared locked character version.
4. Expand only after approval, using existing exercise usage evidence and distinct variations.
5. Scale automated batch export and mobile checks; enable individual approved clips only.
