# Three.js runtime subset

Source: npm `three@0.180.0`, official package by the Three.js authors, MIT licensed ([THREE-LICENSE.txt](THREE-LICENSE.txt)). Package tarball SHA-1: `b930cabfb524f6d36bf63e874b4d866888b50487`.

Copied from `build/`: `three.module.js`, `three.core.js`. Copied from `examples/jsm/`: `loaders/GLTFLoader.js`, `controls/OrbitControls.js`, `utils/BufferGeometryUtils.js`, `environments/RoomEnvironment.js`. The example modules' imports were changed to the local relative module paths. Upstream spaces-before-tabs were normalized in `RoomEnvironment.js` and one line of `three.core.js`; runtime behavior is unchanged. No runtime/CDN install is required.

The viewer procedurally builds the separate studio environment with `RoomEnvironment`; it does not download an HDR image. Reproduce the original package with `npm pack three@0.180.0` and compare these listed source paths. Keep the license with any redistributed standalone preview/package.
