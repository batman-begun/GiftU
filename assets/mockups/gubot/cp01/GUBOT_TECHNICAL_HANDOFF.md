# GiftU — GuBot 3D / Animation-ready technical handoff

**Status:** Visual concept approved; implementation pending. **Scope now:** CP01 only, with CP02–04 compatibility. **Reference:** `GuBot-approved-reference.png` (included, authoritative visual target). Agent: Hermes. Do not treat this document as evidence that implementation or UAT has passed.

## 1. Product intent and locked design

GuBot is GiftU's expressive 2.5D clay-cartoon mascot, implemented as a real 3D asset rendered primarily from a flattering front/three-quarter camera. Binary Living Matrix remains a separate interactive environmental layer, not part of the mascot geometry. Preserve the existing production mascot and behavior until explicit approval.

- A warm waffle ice-cream cone, pointed rounded tip, embossed diagonal diamond lattice; a soft glossy pale vanilla/pink scoop with curled peak. No headphones, limbs or unrelated accessories.
- The viewer-right half of the face and crown is permanently softened, sagging and melting, with irregular rounded lobes and hanging drips. The approved board is the shape/color guide; avoid a symmetric scoop with merely attached spheres. Viewer-right in the canonical front view corresponds to the model's +X under the coordinate convention below.
- Melting is an identity feature, NOT a mood, damage state, or facial expression. Default, happy, wink, surprised, thinking, sleepy and angry all retain the asymmetric melt. Extra melt is a separate optional animation channel; it must return to the permanent baseline, never to a symmetric scoop.
- Cute dark expressive eyes with highlights, small curved mouth, subtle pink blush; mischievous wink/smirk is a showcase expression. Neutral is also required. Keep facial features readable despite the asymmetric surface. No baked-in expression in the body mesh or material.
- Neon platform, binary rain, particles and puddles in the concept board are scene dressing; keep them separate and optional. No text, UI or backdrop baked into GLB.

## 2. Repo discovery and change isolation

Before coding, inspect the actual GiftU repo, current branch, stack, mascot assets, state/event interfaces, Binary Matrix, existing tests and mobile layout. Record findings and commit baseline. Do not assume earlier filenames, asset sizes or framework versions are still current. Use a dedicated experimental branch (suggested `experiment/gubot-3d`), no production deployment, no destructive changes. Prefer existing tooling and pinned dependencies. Do not require paid external generation APIs. If a required dependency is missing, document it and choose a reproducible alternative.

## 3. Geometry and materials

Recommended: Blender Python headless or equivalent parametric mesh generation; Three.js for runtime. Use an actual GLB, not a billboard or sprite masquerading as 3D. Suggested coordinate convention: meters, Y up, +Z front, +X viewer-right, origin at cone tip; normalize total height to 1 unit for UI scaling. Document conversion from Blender Z-up if applicable.

- Build the scoop as a continuous closed organic surface: parametric radial profiles with asymmetric angular deformation, or implicit SDF/metaball union followed by remeshing and smoothing. Shape the curled peak and right-side sag deliberately; use smooth union for connected drips. Preserve silhouette, avoid visible seams, self-intersections and primitive stacking. A detached droplet can be a separate node.
- Cone: tapered mesh with rounded tip and rim; waffle lattice via geometry or baked normal/height map. Prefer economical geometry/texture, not thousands of independent draw calls. Ensure scoop overlaps rim naturally.
- PBR materials: creamy pink/ivory scoop with soft glossy highlights, warm matte golden cone, dark eyes/mouth and subtle blush. Tune roughness and lighting against reference; avoid white clipping. Optional clearcoat if supported. Keep scene lighting outside the GLB; test neutral studio and dark GiftU contexts.
- Keep normals consistent, transforms clean, meaningful node names, UVs where needed. Use a topology-stable final scoop mesh before creating morph targets; all morphs must share vertex count/order. Do not remesh after morph generation.
- Suggested hierarchy (names are proposed contract, adapt only with documentation): `GuBotRoot > MotionRoot > Cone, ScoopRoot > ScoopMesh, FaceRoot > EyeL, EyeR, Mouth, BlushL, BlushR`; separate `Drop`/`Puddle` nodes as needed. Face anchors must follow surface deformation (e.g. barycentric attachment or shared deformation mapping), not float or sink during squash/melt. Eyes and mouth independently controllable; no face baked into scoop texture.

## 4. Animation contract (prepare now, implement in later checkpoints)

Use independent channels: permanent identity shape; mood/expression; gaze/blink; speech; body motion; extra melt; external effects. Compose them without resetting unrelated channels. Baseline geometry already includes melt. For body deformation use shared mapping or morphs with stable topology; for facial features use morphs or procedural curves/meshes with named controls. No skeleton required for this limbless character unless justified.

Proposed API (adapt to actual repo):
```js
bot.setMood('mischievous'); // neutral, happy, wink, surprised, thinking, sleepy, angry
bot.lookAt({x: 0.2, y: -0.1}); // normalized screen input, clamped
bot.setBlink(0.0, 1.0); // independent L/R weights
bot.setSpeech({ openness: 0.5, viseme: 'A' });
bot.setExtraMelt(0.4); // 0 = permanently melted baseline
bot.bounce();
bot.reactToTouch({x: 0.2, y: 0.1});
bot.update(dt); // seconds, bounded delta
bot.dispose();
```

Use named morphs/controls such as blinkL/R, squintL/R, smile, smirk, frown, mouthOpen, visemeA/E/O/M, extraMelt, squash. These are proposed, not mandatory exact names. Document ranges and blend priorities: blink overrides eye opening, speech overlays mouth mood with bounded weights, body deformation follows motion, face anchors track body. Extra melt never changes the semantic mood. Idle breathing, bounce with squash/stretch, gaze tracking, speech and touch response must be composable. Support reduced motion, pause when hidden, deterministic reset and resource disposal. Lip sync can start with amplitude-driven mouth motion; do not claim phoneme-accurate sync without timing data.

## 5. Checkpoints and deliverables

### CP01 — Current authorized scope: appearance and animation-ready structure
1. Produce `GuBot.glb`, reproducible source (`build_gubot.py` or equivalent), and `demo.html` or a documented local preview route with orbit, zoom, reset, front/side/back presets, neutral and showcase expression if feasible without full rig. Include local run instructions and pinned dependencies; if served over HTTP, state the exact command. No dependence on a CDN for offline operation unless explicitly documented.
2. Render actual mesh screenshots front, 3/4, side, back under consistent light. Compare directly against supplied reference; iterate on silhouette, asymmetric melt, facial placement, cone and material. Do not substitute ImageGen renders for evidence. If renderer unavailable, report blocker and do not claim visual pass.
3. Validate GLB import/export, finite vertices, indices, normals, bounding box, material assignment, meaningful node names and absence of unexpected missing assets. Report mesh/triangle counts, draw calls, file size and any known geometry defects. Check for accidental gaps/intersections; intentional overlaps at rim are acceptable.
4. Submit screenshots, preview and GLB for owner review. **STOP at CP01; no CP02–04 implementation or live deployment until explicit owner approval.**

### CP02 — Facial controls (future)
Implement independent eye/mouth controls, expression presets and face attachment during deformation. Deliver control playground with sliders, mood switching and reset. Verify each mood preserves permanent melt and features remain attached across full supported deformation range.

### CP03 — Animation engine (future)
Implement idle, bounce, speech, gaze, extra melt and touch response. Demonstrate concurrent combinations (e.g. breathing + smirk + gaze + speech). Keep Binary Matrix effects separate via events. Deliver runtime modules and interactive demo; optional MP4 capture is supplementary, not the master asset.

### CP04 — GiftU integration (future)
Integrate behind feature flag with existing 2.5D mascot fallback. Preserve current game flow and matrix behavior. Test actual Android hardware/browser, touch, resize, lifecycle, memory and performance; no rollout without approval.

## 6. Acceptance and performance

CP01 visual gate is owner judgment, not triangle count. Must resemble approved reference from canonical view and remain coherent when rotated; asymmetric crown/face melt clearly visible; no headphones; no mannequin-like seams; cone and scoop distinguishable; facial features readable; highlights not blown out. Use actual rendered evidence. Technical gate: reproducible build, valid GLB, named separable face controls/anchors and topology suitable for future morphs. Full facial rig is CP02, not a CP01 completion claim.

Provisional mobile budgets (engineering proposals, not owner-approved hard limits): target GLB <= 1 MB, <= 30k triangles, <= 20 draw calls for mascot, 30 fps minimum and 60 fps desired on representative Android. Measure rather than assume; report device/browser, resolution, frame time and asset transfer size. Tune DPR, shadows and texture resolution; fallback if WebGL unavailable. Revisit budgets if visual fidelity requires tradeoffs, with evidence and owner approval.

## 7. Handoff report template

- Repo/branch/commit and baseline findings
- Files produced and exact run command
- Actual render screenshots and visual comparison (what matches, what differs)
- Validation commands/results, geometry/material metrics, known defects
- Animation-readiness evidence and what is explicitly not implemented
- Dependencies, assumptions, blockers and deviations from this brief
- CP01 status: ready for owner review / blocked (never self-approve aesthetics)

Start by inspecting the repo and reference, then implement CP01 and report. Do not silently redesign GuBot or overwrite the current production mascot.
