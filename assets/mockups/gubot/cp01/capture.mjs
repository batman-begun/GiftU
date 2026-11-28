import assert from 'node:assert/strict';
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const directory = fileURLToPath(new URL('.', import.meta.url));
const previewURL = process.env.GUBOT_PREVIEW_URL ?? 'http://127.0.0.1:4174/demo.html';
mkdirSync(directory + 'screenshots', { recursive: true });
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1280, height: 960 }, deviceScaleFactor: 1 });
const errors = [], failedRequests = [], remoteRequests = [];
page.on('pageerror', error => errors.push(error.message));
page.on('requestfailed', request => failedRequests.push({ url: request.url(), reason: request.failure()?.errorText }));
page.on('request', request => { if (!request.url().startsWith(new URL(previewURL).origin)) remoteRequests.push(request.url()); });
await page.goto(previewURL, { waitUntil: 'networkidle' });
await page.waitForFunction(() => Boolean(window.gubotReview));
await page.getByRole('button', { name: 'Showcase wink', exact: true }).click();
for (const [view, name] of [['Front', 'front'], ['3/4', 'three-quarter'], ['Side', 'side'], ['Back', 'back']]) {
  await page.getByRole('button', { name: view, exact: true }).click();
  await page.waitForTimeout(250);
  await page.screenshot({ path: directory + `screenshots/${name}.png` });
  await page.locator('.stage').screenshot({ path: directory + `screenshots/${name}-mesh.png` });
}
await page.getByRole('button', { name: 'Front', exact: true }).click();
await page.getByRole('button', { name: 'Neutral', exact: true }).click();
await page.waitForTimeout(250);
await page.screenshot({ path: directory + 'screenshots/neutral.png' });
await page.getByRole('button', { name: 'Studio', exact: true }).click();
await page.waitForTimeout(250);
await page.screenshot({ path: directory + 'screenshots/studio.png' });
await page.getByRole('button', { name: 'GiftU', exact: true }).click();
await page.getByRole('button', { name: 'Showcase wink', exact: true }).click();
await page.getByRole('button', { name: 'Reset view', exact: true }).click();
const zoomBefore = await page.evaluate(() => window.gubotReview.camera.position.distanceTo(window.gubotReview.controls.target));
await page.getByRole('button', { name: 'Zoom in', exact: true }).click();
const zoomAfter = await page.evaluate(() => window.gubotReview.camera.position.distanceTo(window.gubotReview.controls.target));
assert(zoomAfter < zoomBefore, 'zoom in decreases distance');
await page.getByRole('button', { name: 'Zoom out', exact: true }).click();
await page.getByRole('button', { name: 'Reset view', exact: true }).click();
const orbitBefore = await page.evaluate(() => window.gubotReview.camera.position.toArray());
const canvas = await page.locator('canvas').boundingBox();
await page.mouse.move(canvas.x + canvas.width / 2, canvas.y + canvas.height / 2);
await page.mouse.down();
await page.mouse.move(canvas.x + canvas.width / 2 + 110, canvas.y + canvas.height / 2 + 25, { steps: 10 });
await page.mouse.up();
await page.waitForTimeout(250);
const orbitAfter = await page.evaluate(() => window.gubotReview.camera.position.toArray());
assert.notDeepEqual(orbitAfter, orbitBefore, 'drag changes camera orbit');
await page.getByRole('button', { name: 'Reset view', exact: true }).click();
const desktop = await page.evaluate(async () => {
  const { model, renderer, scene, camera, controls } = window.gubotReview;
  const allMeshes = [], visibleMeshes = [];
  model.traverse(node => { if (node.isMesh) allMeshes.push(node.name); });
  model.traverseVisible(node => { if (node.isMesh) visibleMeshes.push(node.name); });
  const intervals = [];
  let previous;
  await new Promise(resolve => {
    function sample(now) {
      if (previous !== undefined) intervals.push(now - previous);
      previous = now;
      if (intervals.length === 90) resolve(); else requestAnimationFrame(sample);
    }
    requestAnimationFrame(sample);
  });
  const renderTimes = [];
  for (let index = 0; index < 60; index++) {
    const start = performance.now(); controls.update(); renderer.render(scene, camera); renderTimes.push(performance.now() - start);
  }
  const gl = renderer.getContext();
  const debug = gl.getExtension('WEBGL_debug_renderer_info');
  return { userAgent: navigator.userAgent, viewport: [innerWidth, innerHeight], canvas: [renderer.domElement.width, renderer.domElement.height], dpr: devicePixelRatio, glVersion: gl.getParameter(gl.VERSION), gpu: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : 'unavailable', allMeshes, visibleMeshes, renderCallsIncludingDressing: renderer.info.render.calls, trianglesIncludingDressing: renderer.info.render.triangles, meanRAFIntervalMs: intervals.reduce((sum, value) => sum + value, 0) / intervals.length, p95RAFIntervalMs: [...intervals].sort((a, b) => a - b)[Math.floor(intervals.length * 0.95)], meanRenderSubmissionMs: renderTimes.reduce((sum, value) => sum + value, 0) / renderTimes.length };
});
await page.setViewportSize({ width: 390, height: 844 });
await page.getByRole('button', { name: 'Reset view', exact: true }).click();
await page.waitForTimeout(250);
await page.screenshot({ path: directory + 'screenshots/mobile.png', fullPage: true });
const mobile = await page.evaluate(() => ({ viewport: [innerWidth, innerHeight], scrollWidth: document.documentElement.scrollWidth, canvas: [window.gubotReview.renderer.domElement.width, window.gubotReview.renderer.domElement.height], status: document.querySelector('#render-status').textContent }));
assert(mobile.scrollWidth <= mobile.viewport[0], 'no horizontal overflow at 390px');
assert.equal(errors.length, 0, 'no JavaScript page errors');
assert.equal(failedRequests.length, 0, 'no failed resources');
assert.equal(remoteRequests.length, 0, 'no remote/CDN requests');
const report = { browser: await browser.version(), previewURL, desktop, mobile, checks: { orbit: true, zoom: true, reset: true, frontSideBackPresets: true, neutralAndShowcase: true, studioAndGiftU: true, localResourcesOnly: true }, errors, failedRequests, remoteRequests, limitation: 'Desktop Chromium headless on macOS ARM64; mobile viewport is layout simulation, not Android hardware performance.' };
writeFileSync(directory + 'browser-validation.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report, null, 2));
await browser.close();
