# CP01 validation and UAT report

**Status: ready for owner review; aesthetics not self-approved.** Experimental branch `experiment/gubot-cp01`, base `a9456a0f31916a1070dce15c3339db4a985b3a01`. [Issue #7](https://github.com/batman-begun/GiftU/issues/7). No production integration, merge or Sites publish. See [README](README.md) for exact run/rebuild commands and file index.

## Repository discovery

- GitHub CLI authenticated as **batman-begun**, active account; origin `https://github.com/batman-begun/GiftU`. Initial local main `d3244b8` was 18 commits behind; fetched and fast-forwarded to `a9456a0` before reading the current repo handoff. No open PR existed for this task. Rechecked remote main before handoff.
- Existing untracked `.DS_Store`, `docs/.DS_Store`, `docs/QA_CREATOR_LEAD_REVIEW_V0.3.0.md` and `docs/qa-evidence/` were preserved and excluded from commits.
- Production is plain ES modules/DOM/Canvas, Node 24+ local Worker/SQLite preview, no frontend framework or Three.js dependency. `sites/web/gubot.js` creates layered CSS atlas sprites and exposes `show(screen,item)` and `react(reaction,duration)`; `app.js` coordinates these with Matrix and sound. No stable 3D adapter exists. Current `gubot-clay-v1.webp` stays unchanged.
- Read README, PRODUCT, HANDOFF, AGENTS and asset indexes. `npm run dev` started GiftU at `127.0.0.1:4173`; `npm test` passed 6/6 both before and after asset work. This task's browser checks target the isolated CP01 model, not a renewed two-link end-to-end production UAT.
- The supplied brief overrides older visual direction **only for this experiment**: approved 3D board is the CP01 target; old binary/atlas references remain production history. Baseline artwork is not evidence that the new model passed UAT.

## Actual rendered appearance

Evidence: [front](screenshots/front.png), [3⁄4](screenshots/three-quarter.png), [side](screenshots/side.png), [back](screenshots/back.png), [neutral](screenshots/neutral.png), [studio](screenshots/studio.png), [390px viewport](screenshots/mobile.png). `*-mesh.png` crops show the actual stage. These are Chromium WebGL renders of **GuBot.glb**, not image-generation outputs. Camera presets vary; model, light rig and exposure stay constant across the four-direction set.

Direct comparison with [approved board](GuBot-approved-reference.png):

| Feature | Observed match / difference for owner review |
| --- | --- |
| Identity | Ice-cream cone, warm gold waffle, ivory/pink glossy clay, curved peak, dark eyes/highlight, blush and smirk retained. No limbs/headphones/accessories. |
| Permanent melt | Right crown sags; a long hanging right drip and uneven hem remain identical when neutral/showcase changes. Scoop is a continuous solid, not stacked visible sphere meshes. |
| Crown/hem | Hook curls in the intended direction. Current lower hem is more lumpy/faceted than the board's smooth glossy skirt; back contour is less sculpted. This is a visible UAT difference. |
| Face | Neutral and wink/smirk are readable at 390px. Open showcase eye is half-lidded; mouth/wink are independent geometry. The board's face proportions and soft blush are not pixel-matched; patches have harder edges. |
| Cone | Rounded tip/rim and embossed diagonal diamond lattice present. Geometry lattice is thinner/more regular than the board; cone color depends on preview lighting. |
| Material / dressing | Pink/ivory body and gold cone remain distinguishable in studio and dark contexts without white clipping over the face. Board's cinematic neon, glow, particles, binary rain and puddles are intentionally not reproduced in GLB. Preview rings are optional external dressing. |

Render inspection iterated on culling/normals, face placement, curled crown, front-visible right drip, mesh continuity and lighting. Final views show no visible open scoop seam, backside face leakage or accidental rim gap; rim/scoop overlap and waffle crossings are intentional. Small surface-net artifacts in earlier attempts are not in the final marching-cubes mesh. Final marching-cubes sampling still produces visible low-resolution lumpiness in the hem; it is disclosed rather than treated as an aesthetic pass.

## Technical validation

`node validate.mjs` passed:

- Khronos glTF validator **2.0.0-dev.3.10**: **0 errors, 0 warnings, 0 infos, 0 hints**.
- Three.js **0.180.0 GLTFLoader** imports both scenes. Canonical scene is neutral; optional showcase face is separate. No external buffers, missing assets or textures.
- Every vertex/normal finite; normals unit length; valid triangle indices/materials; no degenerate triangles, open boundary edges, non-manifold edges, inconsistent winding or face-normal disagreements. Positive signed volume for each mesh; scoop is **one connected closed component**. Waffle has 24 intentional closed crossing strokes batched in one mesh.
- Bounds min `(-0.324615, 0, -0.299271)`, max `(0.354961, 1, 0.300028)`; dimensions `(0.679576, 1, 0.599299)`. Tip origin and unit height asserted.

| Metric | Final asset |
| --- | ---: |
| GLB transfer size | **463,368 bytes** (452.5 KiB) |
| All stored scenes | 19 meshes / 12,386 vertices / 24,608 triangles |
| Neutral scene, including optional droplet | 12 meshes / 11,210 vertices / 22,284 triangles |
| Showcase scene after pose swap | 12 visible meshes / 12 base draw submissions |
| PBR materials / textures | 7 / 0 |
| Bones / morphs / animation clips | 0 / 0 / 0 |

Exact mesh breakdown and GLB SHA-256 are in [validation.json](validation.json). Size, triangles and base model draws fit the brief's **provisional** ≤1 MB / ≤30k / ≤20 proposals. Actual render calls include lighting/transparency passes: measured **19** including optional rings/platform. No claim that the provisional Android frame-rate budget passed.

`node capture.mjs` passed orbit drag, zoom, reset, four camera presets, neutral/showcase switching, studio/GiftU contexts and 390px layout without horizontal overflow. Zero JS errors, failed resources or CDN requests. Generated single-file preview also loaded its embedded GLB from `file://`; no HTTP server required for that artifact. [browser-validation.json](browser-validation.json) contains exact browser/GPU/frame data.

Measured environment: macOS ARM64, Chromium **159.0.8154.6**, WebGL 2 via **SwiftShader software Vulkan**, 1280×960 viewport / 1118×670 canvas, DPR 1. Last recorded continuous-render sample: mean RAF interval **38.15 ms** (~26.2 fps), p95 **50.1 ms**, mean CPU render submission **0.077 ms**. This software-renderer sample is below the provisional 30 fps goal and is **not Android evidence**. The 390×844 check is layout simulation only. No Android device, hardware GPU timing, battery/memory, Safari or WebGL-unavailable fallback test was performed.

## Reproducibility, architecture and limits

- Builder dependencies are pinned in `requirements.txt`; npm tools are pinned with lockfile; runtime Three.js is vendored with MIT license. No Blender installed; reproducible implicit construction is the chosen equivalent. Python 3.14 needed scikit-image 0.26.0 binary wheels; all final versions are recorded. No paid generation API.
- GLB is exported directly and re-imported with an independent loader plus official validator. There is no DCC round-trip export assertion. Rebuilt with `/tmp/giftu-mesh-venv/bin/python assets/mockups/gubot/cp01/build_gubot.py`; `cmp` against the previous final GLB returned exit 0. SHA-256: `26629ca5859ab7f21e48a799b0dc6400e235949c7b7185c73449e6d18721f8da`.
- Topology is finalized before any future morphs. Separate MotionRoot/ScoopRoot/FaceRoot, analytic attachment metadata and individual face anchors support CP02–03; no dynamic deformation-binding, facial morph/control rig, idle/bounce, speech/lip-sync, gaze or extra-melt implementation is claimed.
- Runtime demo pauses while hidden and disposes renderer/geometry/material resources on page exit. No autonomous mascot animation is running; reduced-motion users see the same static pose and can orbit manually.
- Geometry checks prove closed manifold topology and consistent winding, **not** a complete triangle-triangle self-intersection proof. Intentional overlaps remain between rim/cone/scoop, face patches/body, and crossed waffle strokes. Thin face patches need deformation-range verification in CP02. No UVs are needed for scalar-color materials; no platform/lighting/UI/backdrop is embedded in GLB.
- Existing live production remains [GiftU v0.5.0](https://giftu.batmanbegun.chatgpt.site/). CP04 feature flag/fallback/integration has not begun. No changes to Worker, migrations, player data or shipped mascot.

## Owner UAT gate

Review the front/3⁄4 silhouette, sag/right drip, curled peak, face proportions, waffle and highlights against the supplied board; rotate through side/back and compare neutral/showcase. Record approval or CP01 corrections in the experimental PR. **STOP at CP01.** CP02–04 and production rollout remain unapproved.
