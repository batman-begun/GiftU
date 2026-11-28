#!/usr/bin/env python3
"""Build the CP01 GuBot mesh and GLB using pinned NumPy and scikit-image for manifold extraction."""

from __future__ import annotations

import json
import math
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parent
MATERIALS = [
    {"name": "VanillaClay", "pbrMetallicRoughness": {"baseColorFactor": [0.91, 0.55, 0.61, 1], "metallicFactor": 0, "roughnessFactor": 0.25}, "doubleSided": False},
    {"name": "ConeWaffle", "pbrMetallicRoughness": {"baseColorFactor": [0.68, 0.29, 0.095, 1], "metallicFactor": 0, "roughnessFactor": 0.42}},
    {"name": "WaffleRidge", "pbrMetallicRoughness": {"baseColorFactor": [0.91, 0.49, 0.18, 1], "metallicFactor": 0, "roughnessFactor": 0.35}},
    {"name": "ConeRim", "pbrMetallicRoughness": {"baseColorFactor": [0.91, 0.46, 0.16, 1], "metallicFactor": 0, "roughnessFactor": 0.32}},
    {"name": "Espresso", "pbrMetallicRoughness": {"baseColorFactor": [0.025, 0.008, 0.010, 1], "metallicFactor": 0, "roughnessFactor": 0.26}},
    {"name": "EyeGlint", "pbrMetallicRoughness": {"baseColorFactor": [1, 0.91, 0.8, 1], "metallicFactor": 0, "roughnessFactor": 0.18}, "emissiveFactor": [0.22, 0.15, 0.12]},
    {"name": "Blush", "pbrMetallicRoughness": {"baseColorFactor": [1, 0.39, 0.52, 1], "metallicFactor": 0, "roughnessFactor": 0.38}},
]

nodes: list[dict] = []
meshes: list[dict] = []
payloads: list[tuple[list[tuple[float, float, float]], list[int], int]] = []


def add_node(name: str, parent: int | None = None, translation=None, extras=None) -> int:
    node = {"name": name}
    if translation is not None:
        node["translation"] = [round(v, 7) for v in translation]
    if extras:
        node["extras"] = extras
    nodes.append(node)
    index = len(nodes) - 1
    if parent is None:
        scene_roots.append(index)
    else:
        nodes[parent].setdefault("children", []).append(index)
    return index


def add_mesh(name: str, parent: int, vertices, faces, material: int, translation=None, extras=None) -> int:
    node = add_node(name, parent, translation, extras)
    meshes.append({"name": name, "primitives": [{"attributes": {}, "indices": 0, "material": material, "mode": 4}]})
    payloads.append((vertices, [i for face in faces for i in face], material))
    nodes[node]["mesh"] = len(meshes) - 1
    return node


def sphere(cx=0, cy=0, cz=0, rx=1, ry=1, rz=1, rings=20, sectors=28):
    vertices = [(cx, cy + ry, cz)]
    faces = []
    for i in range(1, rings):
        theta = math.pi * i / rings
        for j in range(sectors):
            phi = 2 * math.pi * j / sectors
            vertices.append((cx + rx * math.sin(theta) * math.cos(phi), cy + ry * math.cos(theta), cz + rz * math.sin(theta) * math.sin(phi)))
    bottom = len(vertices)
    vertices.append((cx, cy - ry, cz))
    for j in range(sectors):
        faces.append((0, 1 + (j + 1) % sectors, 1 + j))
        base = 1 + (rings - 2) * sectors
        faces.append((base + j, base + (j + 1) % sectors, bottom))
    for i in range(rings - 2):
        for j in range(sectors):
            a = 1 + i * sectors + j
            b = 1 + i * sectors + (j + 1) % sectors
            c = a + sectors
            d = b + sectors
            faces.extend(((a, b, c), (b, d, c)))
    return vertices, faces


def tube(points, radius=0.01, sides=8):
    vertices = []
    faces = []
    for i, point in enumerate(points):
        prev = points[max(0, i - 1)]
        nxt = points[min(len(points) - 1, i + 1)]
        tangent = unit(sub(nxt, prev))
        reference = (0, 0, 1) if abs(tangent[2]) < 0.85 else (0, 1, 0)
        normal = unit(cross(tangent, reference))
        binormal = unit(cross(tangent, normal))
        for j in range(sides):
            angle = 2 * math.pi * j / sides
            offset = add(scale(normal, math.cos(angle) * radius), scale(binormal, math.sin(angle) * radius))
            vertices.append(add(point, offset))
    for i in range(len(points) - 1):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            c, d = (i + 1) * sides + j, (i + 1) * sides + (j + 1) % sides
            faces.extend(((a, b, c), (b, d, c)))
    for j in range(1, sides - 1):
        faces.append((0, j + 1, j))
        last = (len(points) - 1) * sides
        faces.append((last, last + j, last + j + 1))
    return vertices, faces


def torus(major=0.213, minor=0.018, y=0.465, segments=64, sides=8):
    vertices, faces = [], []
    for i in range(segments):
        u = 2 * math.pi * i / segments
        for j in range(sides):
            v = 2 * math.pi * j / sides
            r = major + minor * math.cos(v)
            vertices.append((r * math.cos(u), y + minor * math.sin(v), r * math.sin(u)))
    for i in range(segments):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            c = ((i + 1) % segments) * sides + j
            d = ((i + 1) % segments) * sides + (j + 1) % sides
            faces.extend(((a, b, c), (b, d, c)))
    return vertices, faces


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scale(a, amount):
    return tuple(x * amount for x in a)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(v):
    length = math.sqrt(sum(x * x for x in v)) or 1
    return tuple(x / length for x in v)


def smooth_union(a, b, radius=0.045):
    h = max(radius - abs(a - b), 0.0) / radius
    return min(a, b) - h * h * radius * 0.25


def ellipsoid_distance(x, y, z, center, radii):
    px, py, pz = x - center[0], y - center[1], z - center[2]
    rx, ry, rz = radii
    k0 = math.sqrt((px / rx) ** 2 + (py / ry) ** 2 + (pz / rz) ** 2)
    k1 = math.sqrt((px / (rx * rx)) ** 2 + (py / (ry * ry)) ** 2 + (pz / (rz * rz)) ** 2)
    return k0 * (k0 - 1) / k1 if k1 > 1e-8 else -min(radii)


# Body, lower hem and hanging right-front drips are one smooth implicit solid.
LOBE_SPECS = [
    ((-0.257, 0.516, 0.104), (0.067, 0.058, 0.070)),
    ((-0.200, 0.499, 0.205), (0.070, 0.052, 0.065)),
    ((-0.106, 0.503, 0.254), (0.069, 0.052, 0.052)),
    ((0.012, 0.485, 0.259), (0.051, 0.077, 0.050)),
    ((0.108, 0.512, 0.244), (0.070, 0.053, 0.055)),
    ((0.227, 0.509, 0.175), (0.070, 0.061, 0.068)),
    ((0.290, 0.484, 0.089), (0.048, 0.111, 0.049)),
    ((0.314, 0.547, -0.017), (0.051, 0.053, 0.069)),
    ((0.251, 0.510, -0.167), (0.061, 0.080, 0.060)),
    ((0.120, 0.515, -0.247), (0.066, 0.048, 0.054)),
    ((-0.049, 0.510, -0.261), (0.075, 0.050, 0.047)),
    ((-0.206, 0.518, -0.191), (0.068, 0.058, 0.062)),
]


def bezier(a, b, c, d, t):
    u = 1 - t
    return tuple(u ** 3 * a[i] + 3 * u * u * t * b[i] + 3 * u * t * t * c[i] + t ** 3 * d[i] for i in range(3))


CURL = []
for step in range(23):
    t = step / 22
    point = bezier((-0.120, 0.846, -0.010), (0.176, 0.914, -0.010), (0.114, 1.136, -0.010), (-0.081, 1.042, -0.010), t)
    CURL.append((point, 0.091 * (1 - t) ** 0.83 + 0.006))


def scoop_field(x, y, z):
    # The right crown sags permanently; independent of expression.
    sag = 0.026 * max(0, x / 0.33) ** 1.4
    distance = ellipsoid_distance(x, y + sag, z, (-0.012, 0.685, 0), (0.322, 0.222, 0.281))
    for center, radii in LOBE_SPECS:
        distance = smooth_union(distance, ellipsoid_distance(x, y, z, center, radii), 0.058)
    curl_distance = 10.0
    for (a, ra), (b, rb) in zip(CURL, CURL[1:]):
        ab = sub(b, a)
        ap = (x - a[0], y - a[1], z - a[2])
        length_sq = sum(v * v for v in ab)
        t = max(0, min(1, sum(ap[i] * ab[i] for i in range(3)) / length_sq))
        q = tuple(ap[i] - t * ab[i] for i in range(3))
        curl_distance = min(curl_distance, math.sqrt(sum(v * v for v in q)) - (ra + (rb - ra) * t))
    return smooth_union(distance, curl_distance, 0.055)


def scoop_surface():
    # Lewiner marching cubes resolves ambiguous cells and retains one closed solid.
    # Sampling/remeshing occurs ONLY here, before the final topology is locked.
    import numpy as np
    from skimage.measure import marching_cubes
    spacing = 0.018
    origin = (-0.405, 0.333, -0.36)
    shape = (46, 47, 41)
    values = np.empty(shape, dtype=np.float32)
    print('Sampling continuous scoop field...', flush=True)
    for i in range(shape[0]):
        for j in range(shape[1]):
            for k in range(shape[2]):
                values[i, j, k] = scoop_field(origin[0] + i * spacing, origin[1] + j * spacing, origin[2] + k * spacing)
    print('Extracting manifold Lewiner marching-cubes surface...', flush=True)
    positions, triangles, _normals, _values = marching_cubes(values, level=0, spacing=(spacing,) * 3, method='lewiner', allow_degenerate=False)
    vertices = [tuple(float(point[axis]) + origin[axis] for axis in range(3)) for point in positions]
    faces = [tuple(int(index) for index in triangle) for triangle in triangles]
    # Smooth once at fixed topology before morph creation, preserving volume.
    adjacency = [set() for _ in vertices]
    for a, b, c in faces:
        adjacency[a].update((b, c))
        adjacency[b].update((a, c))
        adjacency[c].update((a, b))
    for amount in (0.35, -0.36):
        vertices = [tuple((1 - amount) * point[axis] + amount * sum(vertices[n][axis] for n in adjacency[index]) / len(adjacency[index]) for axis in range(3)) for index, point in enumerate(vertices)]
    volume = sum(sum(vertices[a][q] * cross(vertices[b], vertices[c])[q] for q in range(3)) for a, b, c in faces)
    if volume < 0:
        faces = [(a, c, b) for a, b, c in faces]
    return vertices, faces


def front_surface(x, y):
    # Find the frontmost zero of the same implicit field used to build the scoop.
    high = 0.37
    for step in range(120):
        z = 0.37 - step * 0.004
        if scoop_field(x, y, z) < 0:
            low = z
            break
    else:
        raise ValueError(f'Face anchor outside scoop: {x}, {y}')
    for _ in range(18):
        mid = (low + high) / 2
        if scoop_field(x, y, mid) < 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def cone_radius(t):
    return 0.009 + 0.201 * t ** 0.90


def cone_mesh(segments=48, levels=10):
    vertices, faces = [], []
    for i in range(levels + 1):
        t = i / levels
        y = 0.075 + 0.415 * t
        radius = cone_radius(t)
        for j in range(segments):
            angle = 2 * math.pi * j / segments
            vertices.append((radius * math.cos(angle), y, radius * math.sin(angle)))
    for i in range(levels):
        for j in range(segments):
            a, b = i * segments + j, i * segments + (j + 1) % segments
            c, d = (i + 1) * segments + j, (i + 1) * segments + (j + 1) % segments
            faces.extend(((a, c, b), (b, c, d)))
    tip = len(vertices)
    vertices.append((0, 0.066, 0))
    top = len(vertices)
    vertices.append((0, 0.490, 0))
    for j in range(segments):
        faces.append((tip, j, (j + 1) % segments))
        a, b = levels * segments + j, levels * segments + (j + 1) % segments
        faces.append((top, b, a))
    return vertices, faces


def waffle_lines():
    vertices, faces = [], []
    sides, steps = 6, 16
    for direction in (-1, 1):
        for start in range(12):
            start_angle = 2 * math.pi * start / 12
            points = []
            for step in range(steps):
                t = 0.06 + 0.90 * step / (steps - 1)
                y = 0.075 + 0.415 * t
                radius = cone_radius(t) + 0.0015
                angle = start_angle + direction * (4.8 * t)
                points.append((radius * math.cos(angle), y, radius * math.sin(angle)))
            line_vertices, line_faces = tube(points, 0.0048, sides)
            offset = len(vertices)
            vertices.extend(line_vertices)
            faces.extend(tuple(index + offset for index in face) for face in line_faces)
    return vertices, faces


scene_roots: list[int] = []
root = add_node("GuBotRoot", extras={"coordinateSystem": "Y-up, +Z-front, +X-viewer-right", "units": "normalized meters", "cp01": True})
motion = add_node("MotionRoot", root)
cone_group = add_node("ConeAssembly", motion)
add_mesh("ConeMesh", cone_group, *cone_mesh(), 1)
add_mesh("WaffleLattice", cone_group, *waffle_lines(), 2)
add_mesh("ConeRim", cone_group, *torus(), 3)
scoop_root = add_node("ScoopRoot", motion, extras={"identityShape": "permanently asymmetric melt", "stableTopology": True})
add_mesh("ScoopMesh", scoop_root, *scoop_surface(), 0, extras={"construction": "smooth implicit union, manifold Lewiner marching cubes", "topologyFrozenBeforeMorphs": True})
drop_vertices, drop_faces = sphere(0.292, 0.303, 0.09, 0.016, 0.025, 0.016, rings=14, sectors=20)
drop_vertices = [(x, y + max(0, (y - 0.303) / 0.025) ** 3 * 0.016, z) for x, y, z in drop_vertices]
add_mesh("Drop", motion, drop_vertices, drop_faces, 0, extras={"optional": True, "channel": "external-melt-dressing"})
face_root = add_node("FaceRoot", scoop_root, extras={"deformationBinding": "same analytic scoop field; CP01 static surface projection"})
neutral = add_node("FaceNeutral", face_root, extras={"expression": "neutral"})
showcase = add_node("FaceShowcase", extras={"expression": "mischievous wink-smirk", "usage": "separate face-library scene; replace FaceNeutral in preview"})
scene_roots.remove(showcase)


def face_anchor(name, parent, x, y):
    return add_node(name, parent, (x, y, front_surface(x, y)), {"surfaceAttachment": {"mapping": "scoop_field", "x": x, "y": y}, "deformation": "CP02 pending"})


def project_face(vertices, anchor, offset=0.003):
    x, y, z = nodes[anchor]["translation"]
    return [(vx, vy, front_surface(x + vx, y + vy) - z + vz + offset) for vx, vy, vz in vertices]


def face_ellipse(name, parent, x, y, radii, material, center=(0, 0, 0), offset=0.003):
    anchor = face_anchor("Anchor_" + name, parent, x, y)
    vertices, faces = sphere(*center, *radii, rings=8 if material == 6 else 12, sectors=16 if material == 6 else 20)
    if name == "ShowcaseEyeL":
        vertices = [(vx, vy * (0.28 if vy > 0 else 1), vz) for vx, vy, vz in vertices]
    if material == 6:
        # A thin, smooth tangent patch avoids sharp implicit-field curvature
        # changes at the cheek/hem transition while retaining its surface anchor.
        eps = 0.002
        dx = (front_surface(x + eps, y) - front_surface(x - eps, y)) / (2 * eps)
        dy = (front_surface(x, y + eps) - front_surface(x, y - eps)) / (2 * eps)
        vertices = [(vx, vy, vz + dx * vx + dy * vy + offset) for vx, vy, vz in vertices]
    else:
        vertices = project_face(vertices, anchor, offset)
    add_mesh(name, anchor, vertices, faces, material)
    return anchor


def face_line(name, parent, x, y, points, radius=0.009):
    anchor = face_anchor("Anchor_" + name, parent, x, y)
    # Catmull-Rom subdivision keeps the small mouth/wink silky rather than angular.
    smooth = []
    for index in range(len(points) - 1):
        p0, p1, p2, p3 = points[max(0, index - 1)], points[index], points[index + 1], points[min(index + 2, len(points) - 1)]
        for step in range(6):
            t = step / 6
            smooth.append(tuple(0.5 * ((2 * p1[q]) + (-p0[q] + p2[q]) * t + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * t * t + (-p0[q] + 3 * p1[q] - 3 * p2[q] + p3[q]) * t ** 3) for q in range(3)))
    smooth.append(points[-1])
    vertices, faces = tube(smooth, radius, 8)
    add_mesh(name, anchor, project_face(vertices, anchor, 0.007), faces, 4)


for parent, prefix in ((neutral, "Neutral"), (showcase, "Showcase")):
    for suffix, x in (("L", -0.131), ("R", 0.128)):
        if parent == showcase and suffix == "R":
            face_line("ShowcaseWinkR", parent, x, 0.713, [(-0.050, -0.001, 0), (-0.027, 0.026, 0), (0, 0.034, 0), (0.029, 0.023, 0), (0.049, 0, 0)], 0.010)
        else:
            face_ellipse(prefix + "Eye" + suffix, parent, x, 0.682 if parent == showcase else 0.689, (0.048, 0.051, 0.021), 4)
            face_ellipse(prefix + "EyeHighlight" + suffix, parent, x - 0.012, 0.683 if parent == showcase else 0.707, (0.013, 0.014, 0.006), 5, offset=0.024)
    face_ellipse(prefix + "BlushL", parent, -0.206, 0.603, (0.039, 0.018, 0.003), 6, offset=0.002)
    face_ellipse(prefix + "BlushR", parent, 0.209, 0.600, (0.030, 0.015, 0.003), 6, offset=0.002)
face_line("MouthNeutral", neutral, 0, 0.600, [(-0.042, 0.010, 0), (-0.022, -0.004, 0), (0, -0.008, 0), (0.024, 0, 0), (0.040, 0.014, 0)], 0.006)
face_line("MouthSmirk", showcase, 0, 0.600, [(-0.058, 0.005, 0), (-0.025, -0.003, 0), (0.016, 0.004, 0), (0.050, 0.023, 0), (0.067, 0.043, 0)], 0.007)
# Smirking upper lid is separate from the open eye, never carved into the body.
face_line("ShowcaseLidL", showcase, -0.131, 0.704, [(-0.047, 0.008, 0), (0, 0.003, 0), (0.047, 0, 0)], 0.008)

# Normalize tip to origin and complete asset height to exactly one unit. Every
# translation and vertex follows the same affine mapping (no runtime scale fix).
world_min = min(v[1] for vertices, _, _ in payloads[:4] for v in vertices)
world_max = max(v[1] for vertices, _, _ in payloads[:4] for v in vertices)
normalization = 1 / (world_max - world_min)
for index, (vertices, indices, material) in enumerate(payloads):
    # Only mesh vertices without parent translations contribute their world Y;
    # local face vertices are scaled but never have the world origin subtracted.
    node = next(n for n in nodes if n.get("mesh") == index)
    local_face = node["name"].startswith(("Neutral", "Showcase", "Mouth"))
    payloads[index] = ([(x * normalization, (y if local_face else y - world_min) * normalization, z * normalization) for x, y, z in vertices], indices, material)
for node in nodes:
    if "translation" in node:
        x, y, z = node["translation"]
        node["translation"] = [x * normalization, (y - world_min) * normalization, z * normalization]
nodes[root]["extras"].update({"height": 1.0, "normalizationScale": normalization, "sourceTipY": world_min})

blob = bytearray()
buffer_views = []
accessors = []


def append_view(data: bytes, target: int) -> int:
    while len(blob) % 4:
        blob.append(0)
    offset = len(blob)
    blob.extend(data)
    buffer_views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data), "target": target})
    return len(buffer_views) - 1


def append_accessor(view: int, component: int, count: int, kind: str, minimum=None, maximum=None) -> int:
    accessor = {"bufferView": view, "componentType": component, "count": count, "type": kind}
    if minimum is not None:
        accessor["min"] = minimum
        accessor["max"] = maximum
    accessors.append(accessor)
    return len(accessors) - 1


for mesh_index, (vertices, indices, _material) in enumerate(payloads):
    normals = [(0.0, 0.0, 0.0) for _ in vertices]
    for i in range(0, len(indices), 3):
        ia, ib, ic = indices[i:i + 3]
        normal = cross(sub(vertices[ib], vertices[ia]), sub(vertices[ic], vertices[ia]))
        for vertex in (ia, ib, ic):
            normals[vertex] = add(normals[vertex], normal)
    normals = [unit(n) for n in normals]
    position_view = append_view(struct.pack("<" + "f" * (len(vertices) * 3), *(v for row in vertices for v in row)), 34962)
    normal_view = append_view(struct.pack("<" + "f" * (len(normals) * 3), *(v for row in normals for v in row)), 34962)
    index_view = append_view(struct.pack("<" + "H" * len(indices), *indices), 34963)
    low = [min(v[a] for v in vertices) for a in range(3)]
    high = [max(v[a] for v in vertices) for a in range(3)]
    meshes[mesh_index]["primitives"][0]["attributes"] = {
        "POSITION": append_accessor(position_view, 5126, len(vertices), "VEC3", low, high),
        "NORMAL": append_accessor(normal_view, 5126, len(normals), "VEC3"),
    }
    meshes[mesh_index]["primitives"][0]["indices"] = append_accessor(index_view, 5123, len(indices), "SCALAR")

document = {
    "asset": {"version": "2.0", "generator": "GiftU GuBot CP01 parametric implicit builder"},
    "scene": 0,
    "scenes": [{"name": "GuBot CP01 — neutral", "nodes": scene_roots}, {"name": "Showcase face library", "nodes": [showcase]}],
    "nodes": nodes,
    "meshes": meshes,
    "materials": MATERIALS,
    "buffers": [{"byteLength": len(blob)}],
    "bufferViews": buffer_views,
    "accessors": accessors,
}
json_bytes = json.dumps(document, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
while len(json_bytes) % 4:
    json_bytes += b" "
while len(blob) % 4:
    blob.append(0)
total_length = 12 + 8 + len(json_bytes) + 8 + len(blob)
glb = struct.pack("<4sII", b"glTF", 2, total_length)
glb += struct.pack("<I4s", len(json_bytes), b"JSON") + json_bytes
glb += struct.pack("<I4s", len(blob), b"BIN\x00") + blob
output = ROOT / "GuBot.glb"
output.write_bytes(glb)
print(f"Built {output.name}: {len(glb):,} bytes, {len(meshes)} meshes, {sum(len(p[0]) for p in payloads):,} vertices, {sum(len(p[1]) // 3 for p in payloads):,} triangles")
