"""Chess fingers for the Interbotix WidowX 250 gripper carriage.

Frame = Trossen's Finger_Blank.stl frame (mm): +x towards the gripper (tip at -x), y = closing axis with the
gripping face on the y=-1 plane (material on +y), z = finger width. Two identical copies (one per carriage).
"""
import os, sys
import cadquery as cq
import numpy as np
import trimesh
import manifold3d  # noqa: F401  (trimesh boolean engine)

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FACE = -1.0          # gripping-face plane (same as stock -> same gap/servo calibration)
X_ROOT = -11.0       # blade starts inside the stock lip (-12.55..-9.55)
X_NECK = -38.0       # end of the taper
X_TIP = -88.0        # fingertip (stock tip is -43.15) -> +45 mm reach
W = 14.0             # blade width (z) below the neck
# Lips: the piece rests on them, under its collar. A 90-degree V notch centres the stem. The finger faces stay
# far enough apart to clear every collar, so the lips have to reach well inward.
LIP_REACH, LIP_NOTCH, LIP_T = 10.0, 4.0, 3.0   # reach from the face, notch depth, thickness
BAND = 8.0           # bright tip band height for the cameras


def section(x, w, t, shoulder):
    """6-point blade section at station x: flat face at y=FACE, tapered outer side, thickness t."""
    h = w / 2
    pts = [(-h, FACE), (h, FACE), (h, FACE + shoulder), (h - 3, FACE + t), (-(h - 3), FACE + t),
           (-h, FACE + shoulder)]
    # workplane normal -x so that local (X, Y) = (z, y) ... build with explicit 3D points instead
    return cq.Wire.makePolygon([cq.Vector(x, y, z) for z, y in pts], close=True)


root = section(X_ROOT, 29.0, 13.0, 9.0)
neck = section(X_NECK, W, 8.0, 4.0)
tip = section(X_TIP, W, 8.0, 4.0)
blade = cq.Solid.makeLoft([root, neck], ruled=True).fuse(cq.Solid.makeLoft([neck, tip], ruled=True))
blade = cq.Workplane().add(blade).combine()

# tip: outer chamfer (slides off neighbouring heads) + rounded corners in z
cham = (cq.Workplane("XY").polyline([(X_TIP - 1, FACE + 2.0), (X_TIP + 9, FACE + 9), (X_TIP - 1, FACE + 9)])
        .close().extrude(20, both=True))
blade = blade.cut(cham)
for s in (1, -1):
    corner = (cq.Workplane("XZ").polyline([(X_TIP - 1, s * (W / 2 - 3)), (X_TIP + 3, s * (W / 2 + 1)),
                                           (X_TIP - 1, s * (W / 2 + 1))]).close().extrude(20, both=True))
    blade = blade.cut(corner)
# the lip at the very tip, pointing at the other finger (-y)
tipy = FACE - LIP_REACH
lip_pts = [(-W / 2, FACE + 2), (W / 2, FACE + 2), (W / 2, tipy), (LIP_NOTCH, tipy), (0, tipy + LIP_NOTCH),
           (-LIP_NOTCH, tipy), (-W / 2, tipy)]
lip = cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(
    [cq.Vector(X_TIP, y, z) for z, y in lip_pts], close=True)), cq.Vector(LIP_T, 0, 0))
blade = blade.union(cq.Workplane().add(lip))
cq.exporters.export(blade, f"{OUT}/_blade_tmp.stl", tolerance=0.02, angularTolerance=0.1)

# union with Trossen's mount (trimmed to the stock finger's 29 x 14 envelope)
BLANK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "trossen", "Finger_Blank.stl")
if not os.path.exists(BLANK):  # Trossen's official finger-carriage CAD (not redistributed here)
    import io, urllib.request, zipfile
    url = ("https://docs.trossenrobotics.com/interbotix_xsarms_docs/_downloads/"
           "81582976062dad4ddbeb35d2dd7c13d0/Finger_Carriage.zip")
    os.makedirs(os.path.dirname(BLANK), exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})).read())) as z:
        open(BLANK, "wb").write(z.read("Finger_Blank.stl"))
mount = trimesh.load(BLANK)
env = trimesh.creation.box(bounds=[[-20, -2, -14.5], [6, 13, 14.5]])
mount = trimesh.boolean.intersection([mount, env], engine="manifold")
bl = trimesh.load(f"{OUT}/_blade_tmp.stl")
finger = trimesh.boolean.union([mount, bl], engine="manifold")
os.remove(f"{OUT}/_blade_tmp.stl")
bandbox = trimesh.creation.box(bounds=[[X_TIP - 2, -20, -20], [X_TIP + BAND, 20, 20]])
band = trimesh.boolean.intersection([finger, bandbox], engine="manifold")
body = trimesh.boolean.difference([finger, bandbox], engine="manifold")
# export in print orientation: on its side (z up), so layers run along the lips (needs supports under the blade)
for m in (finger, band, body):
    m.apply_translation([0, 0, 14.5])
finger.export(f"{OUT}/lip_finger_onepiece.stl")
band.export(f"{OUT}/lip_finger_tipband.stl")
body.export(f"{OUT}/lip_finger_body.stl")
for n, m in [("onepiece", finger), ("body", body), ("tipband", band)]:
    print(n, "watertight", m.is_watertight, "vol %.0f mm3" % m.volume, "bounds", m.bounds.round(2).tolist())
