"""Build print_plate_plain.3mf: everything on one Bambu H2D plate, in print orientation.
4 V-groove fingers and 4 lip fingers (2 + 2 spares each; body + tip band), the camera mount and its optional clamp."""
import zipfile, numpy as np, trimesh

def mesh_xml(oid, name, m):
    v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f'<object id="{oid}" name="{name}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'

def rot(deg, axis):
    return trimesh.transformations.rotation_matrix(np.radians(deg), axis)


def load(name, turn):
    m = trimesh.load(f"../stl/{name}.stl")
    m.apply_transform(turn)
    return m


# (object name, [(part name, mesh)], centre x, centre y)
plate = []
flat = np.eye(4)                       # V-groove fingers: gripping face down
tip_down = rot(-90, [0, 1, 0])         # lip fingers: standing on their tips, so the lips print flat
for i in range(4):
    plate.append((f"vgroove_finger_{i+1}", [("body", load("chess_finger_body", flat)),
                                            ("tipband", load("chess_finger_tipband", flat))], 120, 70 + i * 45))
for i in range(4):
    plate.append((f"lip_finger_{i+1}", [("body", load("lip_finger_body", tip_down)),
                                        ("tipband", load("lip_finger_tipband", tip_down))], 220, 65 + i * 55))
plate.append(("camera_mount", [("camera_mount", load("camera_mount", flat))], 285, 100))
plate.append(("camera_mount_clamp", [("camera_mount_clamp", load("camera_mount_clamp", flat))], 285, 215))

objs, items, oid = [], [], 1
for name, parts, cx, cy in plate:
    lo = np.min([m.bounds[0] for _, m in parts], 0)
    hi = np.max([m.bounds[1] for _, m in parts], 0)
    shift = -(lo + hi) / 2
    shift[2] = -lo[2]                   # shared offset keeps body and band aligned
    ids = []
    for pname, m in parts:
        m.apply_translation(shift)
        objs.append(mesh_xml(oid, f"{name}_{pname}", m))
        ids.append(oid)
        oid += 1
    comps = "".join(f'<component objectid="{i}"/>' for i in ids)
    objs.append(f'<object id="{oid}" name="{name}" type="model"><components>{comps}</components></object>')
    items.append(f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {cx} {cy} 0"/>')
    oid += 1
model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
         '<metadata name="Title">WidowX 250 chess fingers and camera mount</metadata>'
         f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
with zipfile.ZipFile("print_plate_plain.3mf", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", rels); z.writestr("3D/3dmodel.model", model)
print("wrote print_plate_plain.3mf with", len(plate), "objects")
