import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import validator from 'gltf-validator';
import * as THREE from './vendor/three.module.js';
import { GLTFLoader } from './vendor/GLTFLoader.js';

const directory = fileURLToPath(new URL('.', import.meta.url));
const bytes = readFileSync(directory + 'GuBot.glb');
const validation = await validator.validateBytes(new Uint8Array(bytes), { uri: 'GuBot.glb', maxIssues: 100 });
assert.equal(validation.issues.numErrors, 0, 'glTF validator errors');
assert.equal(validation.issues.numWarnings, 0, 'glTF validator warnings');
const arrayBuffer = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
const imported = await new Promise((resolve, reject) => new GLTFLoader().parse(arrayBuffer, '', resolve, reject));
const model = imported.scene;
assert(model.getObjectByName('GuBotRoot'));
assert(model.getObjectByName('MotionRoot'));
assert(model.getObjectByName('ConeMesh'));
assert(model.getObjectByName('ScoopRoot'));
assert(model.getObjectByName('ScoopMesh'));
assert(model.getObjectByName('FaceRoot'));
assert(model.getObjectByName('FaceNeutral'));
assert(!model.getObjectByName('FaceShowcase'), 'canonical scene must open with exactly one expression');
assert(imported.scenes[1].getObjectByName('FaceShowcase'));

const measurements = [];
for (const scene of imported.scenes) {
  scene.updateMatrixWorld(true);
  scene.traverse(node => {
    if (!node.isMesh) return;
    const position = node.geometry.getAttribute('position');
    const normal = node.geometry.getAttribute('normal');
    const indices = node.geometry.index;
    assert(node.name && node.material.name, 'named mesh and material');
    assert.equal(position.count, normal.count);
    assert.equal(indices.count % 3, 0);
    let degenerateTriangles = 0;
    let normalDisagreements = 0;
    let signedVolume = 0;
    const edges = new Map();
    const adjacency = Array.from({ length: position.count }, () => []);
    const minNormal = [Infinity, 0];
    for (let index = 0; index < position.count; index++) {
      const p = new THREE.Vector3().fromBufferAttribute(position, index);
      const n = new THREE.Vector3().fromBufferAttribute(normal, index);
      assert(p.toArray().every(Number.isFinite), node.name + ': finite position');
      assert(n.toArray().every(Number.isFinite), node.name + ': finite normal');
      const length = n.length();
      assert(Math.abs(length - 1) < 0.0001, node.name + ': unit normal');
      minNormal[0] = Math.min(minNormal[0], length);
      minNormal[1] = Math.max(minNormal[1], length);
    }
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
    const ab = new THREE.Vector3(), ac = new THREE.Vector3(), cross = new THREE.Vector3(), average = new THREE.Vector3();
    for (let index = 0; index < indices.count; index += 3) {
      const ids = [indices.getX(index), indices.getX(index + 1), indices.getX(index + 2)];
      assert(ids.every(value => Number.isInteger(value) && value >= 0 && value < position.count));
      a.fromBufferAttribute(position, ids[0]); b.fromBufferAttribute(position, ids[1]); c.fromBufferAttribute(position, ids[2]);
      cross.crossVectors(ab.subVectors(b, a), ac.subVectors(c, a));
      if (cross.lengthSq() < 1e-20) degenerateTriangles++;
      average.set(0, 0, 0);
      for (const id of ids) average.add(new THREE.Vector3().fromBufferAttribute(normal, id));
      if (cross.dot(average) < -1e-12) normalDisagreements++;
      signedVolume += a.dot(new THREE.Vector3().crossVectors(b, c)) / 6;
      for (let edge = 0; edge < 3; edge++) {
        const start = ids[edge], end = ids[(edge + 1) % 3];
        const key = Math.min(start, end) + ':' + Math.max(start, end);
        const data = edges.get(key) ?? { count: 0, orientation: 0 };
        data.count++; data.orientation += start < end ? 1 : -1; edges.set(key, data);
        adjacency[start].push(end); adjacency[end].push(start);
      }
    }
    const boundaryEdges = [...edges.values()].filter(e => e.count === 1).length;
    const nonManifoldEdges = [...edges.values()].filter(e => e.count > 2).length;
    const inconsistentEdges = [...edges.values()].filter(e => e.count === 2 && e.orientation !== 0).length;
    let components = 0;
    const visited = new Set();
    for (let vertex = 0; vertex < position.count; vertex++) {
      if (visited.has(vertex)) continue;
      components++; const stack = [vertex]; visited.add(vertex);
      while (stack.length) for (const neighbor of adjacency[stack.pop()]) if (!visited.has(neighbor)) { visited.add(neighbor); stack.push(neighbor); }
    }
    assert.equal(degenerateTriangles, 0, node.name + ': no degenerate triangles');
    assert.equal(boundaryEdges, 0, node.name + ': closed surface');
    assert.equal(nonManifoldEdges, 0, node.name + ': manifold edges');
    assert.equal(inconsistentEdges, 0, node.name + ': consistent winding');
    assert.equal(normalDisagreements, 0, node.name + ': normals agree with winding');
    assert(signedVolume > 0, node.name + ': outward volume');
    if (node.name === 'ScoopMesh') assert.equal(components, 1, 'one continuous scoop solid');
    measurements.push({ name: node.name, material: node.material.name, vertices: position.count, triangles: indices.count / 3, components, boundaryEdges, nonManifoldEdges, inconsistentEdges, degenerateTriangles, normalDisagreements, signedVolume, normalLengthRange: minNormal });
  });
}
const box = new THREE.Box3().setFromObject(model);
assert(Math.abs(box.min.y) < 1e-6, 'tip origin');
assert(Math.abs(box.max.y - 1) < 1e-5, 'unit model height');
const sums = list => ({ meshes: list.length, vertices: list.reduce((sum, m) => sum + m.vertices, 0), triangles: list.reduce((sum, m) => sum + m.triangles, 0) });
const report = {
  asset: 'GuBot.glb', sha256: createHash('sha256').update(bytes).digest('hex'), fileSizeBytes: bytes.length,
  validatorVersion: '2.0.0-dev.3.10', validator: validation.issues,
  importer: 'Three.js 0.180.0 GLTFLoader', externalResources: 0, textures: 0, animations: 0,
  bounds: { min: box.min.toArray(), max: box.max.toArray(), size: box.getSize(new THREE.Vector3()).toArray() },
  defaultScene: sums(measurements.filter(m => !m.name.startsWith('Showcase') && m.name !== 'MouthSmirk')),
  allScenes: sums(measurements), meshes: measurements,
  limits: ['No triangle-triangle self-intersection proof; visual rotation inspection supplements manifold checks.', 'Intentional cross-primitive overlaps: waffle lattice crossings, rim/scoop/cone contact and face/body contact.', 'Face anchors are static surface projections. Dynamic deformation binding, morphs and animation remain CP02–03.'],
};
writeFileSync(directory + 'validation.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ size: report.fileSizeBytes, default: report.defaultScene, all: report.allScenes, bounds: report.bounds, validator: report.validator, sha256: report.sha256 }, null, 2));
