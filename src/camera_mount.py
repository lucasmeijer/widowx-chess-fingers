"""D415 wrist mount for the WidowX 250 gripper (first design, not test-fitted).

Frame = the arm's gripper_link (mm): +x towards the fingertips, +y closing axis, +z up. One part, screwed to the four
holes on the top face of the gripper servo (XL430: 16 x 12 mm, dia 2.1, 4 mm deep; M2.5 x 6 self-tapping). The sides
stay free for the servo cable. The camera screws to a tilted plate with 2 x M3, 45 mm apart.
"""
import sys, math
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
ZT = 35.25                                               # top face of the servo
X0, X1, HW, BASE_T = 5.0, 36.0, 18.0, 4.0                # base plate; the gripper's front plate starts past x = 36
HOLES = [(x, y) for x in (14.0, 26.0) for y in (-8.0, 8.0)]
TILT, FRONT = 27.0, (25.0, 27.5, 65.0)                  # camera pitch down; centre of the camera's front face
D, H = 20.05, 23.0                                       # camera depth, height
PLATE_T, PLATE_W, PLATE_H = 3.5, 60.0, 20.0              # M3 x 6 screws -> 2.5 mm into the camera (max 3)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


t = math.radians(TILT)
d = (math.cos(t), 0, -math.sin(t))                       # optical axis
u = (math.sin(t), 0, math.cos(t))                        # camera up


def at(back, up):
    """(x, z) of a point `back` mm behind the camera's front face and `up` mm above its centre line."""
    return (FRONT[0] - back * d[0] + up * u[0], FRONT[2] - back * d[2] + up * u[2])


def prism(pts, y0, y1):
    return cq.Workplane("XZ").polyline(pts).close().extrude(y1 - y0).translate((0, y1, 0))


y = FRONT[1]
plate = prism([at(D, PLATE_H / 2), at(D + PLATE_T, PLATE_H / 2), at(D + PLATE_T, -PLATE_H / 2), at(D, -PLATE_H / 2)],
              y - PLATE_W / 2, y + PLATE_W / 2)
# two ribs carry the camera plate, leaving room for a screwdriver to reach the base screws
def rib(y0, y1):
    return prism([(X0 + .5, ZT + 3), (16, ZT + 3), at(D + 2.5, -9)], y0, y1)


top = box(X0, X1, -HW, HW, ZT, ZT + BASE_T).union(rib(-3.5, 3.5)).union(rib(12.5, HW - .15)).union(plate)
top = top.cut(prism([at(0, H / 2 + .3), at(D, H / 2 + .3), at(D, -H / 2 - .3), at(0, -H / 2 - .3)], y - 50, y + 50))   # camera clearance
for off in (-22.5, 22.5):
    x, z = at(D, 0)
    top = top.cut(cq.Workplane().add(cq.Solid.makeCylinder(1.7, 30, cq.Vector(x + 8 * d[0], y + off, z + 8 * d[2]),
                                                          cq.Vector(-d[0], 0, -d[2]))))
    top = top.cut(cq.Workplane().add(cq.Solid.makeCylinder(3.2, 40, cq.Vector(x - PLATE_T * d[0], y + off, z - PLATE_T * d[2]),
                                                          cq.Vector(-d[0], 0, -d[2]))))
for hx, hy in HOLES:                                     # 3 mm under the screw head, head recessed from above
    top = top.cut(cq.Workplane().add(cq.Solid.makeCylinder(1.4, 10, cq.Vector(hx, hy, ZT - 2), cq.Vector(0, 0, 1))))
    top = top.cut(cq.Workplane().add(cq.Solid.makeCylinder(2.7, 40, cq.Vector(hx, hy, ZT + 3), cq.Vector(0, 0, 1))))

# Cable guide. The camera is mounted UPSIDE DOWN (tripod thread up), so the USB-C socket points to +y. The stiff cable
# leaves it sideways, makes one loose loop, and passes through this guide on the clamp; a zip tie holds it there, so
# the arm beyond the guide feels none of the bend.
GUIDE, GUIDE_DIR = (4.0, 39.0, 40.0), (-0.451, -0.739, 0.500)     # where the cable passes and which way it then runs
gd = cq.Vector(*GUIDE_DIR).normalized()
gup = (cq.Vector(0, 0, 1) - gd * gd.z).normalized()
gp = cq.Plane(origin=GUIDE, xDir=gd, normal=gup)                   # local x along the cable, z up
block = cq.Workplane(gp).workplane(offset=-6.5).rect(12, 10.5).extrude(10)
block = block.cut(cq.Workplane(gp).workplane(offset=-3.2).rect(20, 6.5).extrude(10))       # cable groove, 6.5 wide
for side in (-1, 1):
    block = block.cut(cq.Workplane(gp).workplane(offset=-12).center(0, side * 4.0).rect(3.4, 1.6).extrude(24))   # zip tie
gx, gy, gz = GUIDE
strut = (cq.Workplane("XY").workplane(offset=gz - 9).polyline(
    [(X0, HW - 1), (X0 + 13, HW - 1), (gx + 5, gy), (gx - 4, gy)]).close().extrude(5))
top = top.union(strut).union(block)
cq.exporters.export(top, f"{OUT}/camera_mount.stl", tolerance=0.02)
print("solids", len(top.solids().vals()), "valid", top.val().isValid())
