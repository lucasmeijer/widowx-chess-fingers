"""Build print_plate.3mf: 4 fingers (2 + 2 spares), each one object with two parts (body + tip band)."""
import sys, zipfile, numpy as np, trimesh

def mesh_xml(oid, name, m):
    v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f'<object id="{oid}" name="{name}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'

body = trimesh.load("../stl/chess_finger_body.stl"); band = trimesh.load("../stl/chess_finger_tipband.stl")
c = (body.bounds[0] + body.bounds[1]) / 2; c[2] = 0
for m in (body, band): m.apply_translation(-c)          # shared offset keeps the parts aligned
objs, comps, items, oid = [], [], [], 1
N = int(sys.argv[1]) if len(sys.argv) > 1 else 4
for i in range(N):
    b, t, o = oid, oid + 1, oid + 2; oid += 3
    objs.append(mesh_xml(b, f"finger{i+1}_body", body))
    objs.append(mesh_xml(t, f"finger{i+1}_tipband", band))
    objs.append(f'<object id="{o}" name="chess_finger_{i+1}" type="model"><components>'
                f'<component objectid="{b}"/><component objectid="{t}"/></components></object>')
    y = 160 + (i - (N - 1) / 2) * 40
    items.append(f'<item objectid="{o}" transform="1 0 0 0 1 0 0 0 1 160 {y:.1f} 0"/>')
model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
         '<metadata name="Title">WidowX 250 chess fingers</metadata>'
         f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
with zipfile.ZipFile("print_plate_plain.3mf", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", rels); z.writestr("3D/3dmodel.model", model)
print("wrote print_plate_plain.3mf with", N, "fingers")
