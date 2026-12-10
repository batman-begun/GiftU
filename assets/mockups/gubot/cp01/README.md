# GuBot CP01 · appearance and animation-ready structure

**Draft for owner UAT · 28/11/2026.** This is an isolated experiment based on GiftU `a9456a0`, branch `experiment/gubot-cp01`, tracked in [issue #7](https://github.com/batman-begun/GiftU/issues/7). Production remains the clay atlas in `sites/web/` and GiftU v0.5.0 on [Live Testbed](https://giftu.batmanbegun.chatgpt.site/). CP02–04 and deployment require explicit owner approval.

## Deliverables

| File | Purpose / status |
| --- | --- |
| [GuBot.glb](GuBot.glb) | Actual 3D mascot; default neutral scene plus optional showcase face-library scene. Draft, pending UAT. |
| [build_gubot.py](build_gubot.py) | Reproducible implicit scoop, parametric cone/waffle/face geometry and binary glTF writer. |
| [demo.html](demo.html) | Orbit, zoom, reset, front/3⁄4/side/back, neutral/showcase and GiftU/studio contexts. |
| [make_standalone.py](make_standalone.py) | Packs the same GLB and vendored modules into an offline HTML; generates `standalone-preview.html` and compact `inline-preview.html`. |
| [package_uat.py](package_uat.py) | Produces `GiftU-GuBot-CP01-UAT.zip` and a SHA-256 file manifest, excluding npm/virtualenv and unrelated QA files. |
| [screenshots/](screenshots/) | Actual Chromium renders of the delivered GLB, including four directions, neutral, studio and 390px viewport. |
| [REPORT.md](REPORT.md) | Visual comparison, geometry/material metrics, limitations and CP01 UAT status. |
| [validation.json](validation.json), [browser-validation.json](browser-validation.json) | Machine-readable geometry/import and browser evidence. |
| [validate.mjs](validate.mjs), [capture.mjs](capture.mjs) | Repeatable validation/capture commands; pinned in [package-lock.json](package-lock.json). |
| [GuBot-approved-reference.png](GuBot-approved-reference.png) | Approved visual-concept baseline supplied in the owner's ZIP. Preserve unchanged; this approval does **not** approve the new mesh. |
| [GUBOT_TECHNICAL_HANDOFF.md](GUBOT_TECHNICAL_HANDOFF.md) | Original supplied brief, unchanged. Authoritative for this experiment. |

Reference SHA-256: `80466f1d712c6112833913fabfb023837fe9d0494220f11a4a33e9cb0a5dfdb8`. Asset/source origin: owner-supplied reference plus geometry written for this repo; no external generation service, private media or player data.

## Run the preview

From the **repo root**, no npm/Python packages are needed to view the committed GLB:

```sh
python3 -m http.server 4174 --bind 127.0.0.1 --directory assets/mockups/gubot/cp01
```

Open `http://127.0.0.1:4174/demo.html`. All runtime resources are local, including Three.js **0.180.0** and its MIT license in `vendor/`. No CDN, textures, environment downloads or paid APIs. Drag to orbit; scroll/pinch or use ± to zoom. For a single file that also opens from `file://`, run `python3 assets/mockups/gubot/cp01/make_standalone.py`, then open the generated `standalone-preview.html`.

To regenerate the UAT archive after building/capturing, run `python3 assets/mockups/gubot/cp01/package_uat.py`. The archive includes the offline standalone preview, GLB, source, pinned dependencies, reference, screenshots, reports and license; generated HTML/ZIP are distribution artifacts, not additional source baselines.

## Rebuild and verify

Verified toolchain: macOS ARM64, Python **3.14.5**, Node **26.13.1**, npm **11.20.0**. Build environment is local to this experiment; root GiftU dependencies/scripts remain untouched.

```sh
cd assets/mockups/gubot/cp01
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
npm ci
npx playwright install chromium
npm run build
npm run validate
npm run standalone
```

In another terminal run the HTTP command above. Then, from `assets/mockups/gubot/cp01`, run `npm run capture`. It exercises controls, captures images and records the browser/GPU/viewport and frame timings. `GUBOT_PREVIEW_URL` can override the local URL. Initial package/browser installation requires network; viewing is offline. `requirements.txt` pins the complete installed Python dependency set. A different platform/Python may lack matching binary wheels; the verified Python is stated rather than silently falling back to a different mesher.

From repo root, `npm test` still builds/tests the production GiftU source. It does not publish or integrate this experiment.

## Geometry and future controls

- Coordinate convention: Y up, +Z front, +X viewer-right in canonical front view. Tip `(0,0,0)`, total height **1.0** normalized meter. No Blender axis conversion; generator already uses Y up. Bounds are in `validation.json`.
- `GuBotRoot > MotionRoot > ConeAssembly {ConeMesh, WaffleLattice, ConeRim}`, `ScoopRoot {ScoopMesh, FaceRoot > FaceNeutral}`, and optional `Drop`. All are named nodes; cone and scoop retain separate PBR materials. Waffle strokes share one geometry/primitive, rather than one draw per stroke.
- `ScoopMesh` is one closed smooth implicit union of crown, curled peak, hem and hanging right-side melt. Lewiner marching cubes and smoothing run before export; final indices are frozen. Do not remesh after future morph targets are authored.
- Each eye, highlight, blush, mouth, lid/wink has a separate named geometry and `Anchor_*` node. Face locations are projected from the same analytic scoop field. Blush uses the local tangent plane. Surface mapping parameters live in node extras/source; these are **static CP01 anchors**, not a tested dynamic attachment rig.
- GLB scene 0 opens neutral with no overlapping alternate face. Scene 1 is the optional `FaceShowcase` library. The viewer attaches scene 1 under `FaceRoot` and shows exactly one face group. This is a CP01 pose switch, not CP02 mood blending.
- No animation clips, bones, morph targets, seven-mood rig, blink/gaze/speech/melt engine or GiftU event adapter are implemented. Future independent controls can target these nodes; no `setMood` API is claimed yet. Body baseline permanently includes melt in both poses.
- Future composition contract: permanent scoop topology first; mood supplies eye/mouth baseline; blink overrides eye opening; speech overlays mouth mood with bounded weights; body/melt deformation must update face attachment through the same mapping or barycentric binding. Extra melt zero returns to this asymmetric baseline. Numeric ranges/blending tests belong to CP02–03.
- Preview platform, lights and procedural studio environment stay outside GLB. Optional droplet is a separate node. There is no text/UI/backdrop/Matrix geometry in the asset. GLB uses scalar PBR colors and no textures, so UVs are not needed at CP01.

First next action: owner reviews the GLB/preview and images against the approved board. Record requested CP01 corrections or approval before any CP02 work. Do not replace production assets or publish this branch.
