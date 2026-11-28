#!/usr/bin/env python3
"""Package the actual GLB viewer and local Three.js modules into one offline HTML."""
import base64
import json
from pathlib import Path

root = Path(__file__).resolve().parent

def data_uri(mime, data):
    return 'data:' + mime + ';base64,' + base64.b64encode(data).decode('ascii')

modules = {}
for name, filename in {
    'three': 'three.module.js',
    'three-core': 'three.core.js',
    'gltf-loader': 'GLTFLoader.js',
    'orbit-controls': 'OrbitControls.js',
    'room-environment': 'RoomEnvironment.js',
    'geometry-utils': 'utils/BufferGeometryUtils.js',
}.items():
    source = (root / 'vendor' / filename).read_text()
    source = source.replace("'./three.core.js'", "'three-core'")
    source = source.replace("'./three.module.js'", "'three'").replace("'../three.module.js'", "'three'")
    source = source.replace("'./utils/BufferGeometryUtils.js'", "'geometry-utils'")
    modules[name] = data_uri('text/javascript', source.encode())

html = (root / 'demo.html').read_text()
license_text = (root / 'vendor' / 'THREE-LICENSE.txt').read_text()
html = html.replace('<head>', '<!-- Vendored Three.js 0.180.0\n' + license_text + '\n-->\n<head>')
html = html.replace("'./vendor/three.module.js'", "'three'")
html = html.replace("'./vendor/GLTFLoader.js'", "'gltf-loader'")
html = html.replace("'./vendor/OrbitControls.js'", "'orbit-controls'")
html = html.replace("'./vendor/RoomEnvironment.js'", "'room-environment'")
html = html.replace("'./GuBot.glb'", json.dumps(data_uri('model/gltf-binary', (root / 'GuBot.glb').read_bytes())))
html = html.replace('  <script type="module">', '  <script type="importmap">' + json.dumps({'imports': modules}) + '</script>\n  <script type="module">')
(root / 'standalone-preview.html').write_text(html)

# Compact variant uses the same mesh/modules for the inline UAT frame.
html = html.replace('min-height: 100vh', 'min-height: 0').replace('height: min(70vh, 720px)', 'height: 480px').replace('height: 66vh', 'height: 480px')
html = html.replace('</style>', '''
    html, body { background: transparent; }
    :root { font-family: var(--font-sans, system-ui); color: var(--foreground, #f6f0eb); background: transparent; }
    header { display: none; }
    main { padding: 0; max-width: none; }
    .readout { display: none; }
    .stage { border-radius: var(--radius, 8px); }
    .spacer { display: none; }
  </style>''')
(root / 'inline-preview.html').write_text(html)
print('Packaged standalone-preview.html and inline-preview.html (GLB + Three.js, no CDN).')
