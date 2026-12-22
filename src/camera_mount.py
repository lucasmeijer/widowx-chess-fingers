"""D415 wrist mount for the WidowX 250 gripper (not test-fitted).

Frame = the arm's gripper_link (mm): +x towards the fingertips, +y closing axis, +z up.
Two parts: `camera_mount` (camera bracket + cable guide + upper clamp) and `camera_mount_strap`, which together wrap
all the way round the gripper servo (XL430, 28.5 x 46.5 mm section). Hold it either way or both:
- 4 x M2.5 x 6 self-tapping into the holes on the servo's top face (16 x 12 mm, 4 mm deep),
- 4 x M3 x 20 + nuts through the clamp ears and the strap.
The camera is mounted upside down (USB-C towards +y) with 2 x M3 x 6, 45 mm apart. Windows in both clamp walls leave
the servo's cable sockets free.
"""
import sys, math
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
HW, ZT, ZB = 14.25 + 0.2, 35.25, -11.25 - 0.2            # servo half width, top face, bottom (with clearance)
X0, X1 = 5.0, 36.0                                       # clamp length; the gripper's front plate starts past x = 36
WALL, TOP_T = 5.0, 6.0
OW = HW + WALL                                           # outer half width of the clamp
EAR, EAR_T, STRAP_T = 11.0, 7.0, 7.0
HOLES = [(x, y) for x in (14.0, 26.0) for y in (-8.0, 8.0)]          # servo top face
CLAMP = [(x, s * (HW + WALL + 5.0)) for x in (12.0, 29.0) for s in (-1, 1)]
TILT, FRONT = 27.0, (25.0, 27.5, 65.0)                   # camera pitch down; centre of the camera's front face
D, H = 20.05, 23.0                                       # camera depth, height
SEAT, PLATE_T, PLATE_W, PLATE_H = 3.5, 9.0, 62.0, 21.0   # M3 x 6 -> 2.5 mm into the camera (max 3); plate thickness


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(r, length, start, direction):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, length, cq.Vector(*start), cq.Vector(*direction)))


t = math.radians(TILT)
d = (math.cos(t), 0, -math.sin(t))                       # optical axis
u = (math.sin(t), 0, math.cos(t))                        # camera up


def at(back, up):
    """(x, z) of a point `back` mm behind the camera's front face and `up` mm above its centre line."""
    return (FRONT[0] - back * d[0] + up * u[0], FRONT[2] - back * d[2] + up * u[2])


def prism(pts, y0, y1):
    return cq.Workplane("XZ").polyline(pts).close().extrude(y1 - y0).translate((0, y1, 0))


y = FRONT[1]

# --- clamp: top, two walls, ears ---
top = box(X0, X1, -OW, OW, ZB, ZT + TOP_T).cut(box(X0 - 1, X1 + 1, -HW, HW, ZB - 1, ZT))
for s in (-1, 1):
    a, b = sorted((s * (OW - 1), s * (OW + EAR)))
    top = top.union(box(X0, X1, a, b, ZB, ZB + EAR_T))

# --- camera bracket: a thick plate behind the camera on a solid wedge as wide as the plate ---
plate = prism([at(D, PLATE_H / 2), at(D + PLATE_T, PLATE_H / 2), at(D + PLATE_T, -PLATE_H / 2), at(D, -PLATE_H / 2)],
              y - PLATE_W / 2, y + PLATE_W / 2)
z0 = ZT + TOP_T - 1.0
foot = [cq.Vector(*p) for p in ((X0, -OW, z0), (28, -OW, z0), (28, OW, z0), (X0, OW, z0))]
def back(up, yy):
    x, z = at(D + PLATE_T - 1.0, up)
    return cq.Vector(x, yy, z)
head = [back(-PLATE_H / 2 + .2, y - PLATE_W / 2), back(PLATE_H / 2 - .2, y - PLATE_W / 2),
        back(PLATE_H / 2 - .2, y + PLATE_W / 2), back(-PLATE_H / 2 + .2, y + PLATE_W / 2)]
# head ordered to match foot: (low, -y) (high, -y) (high, +y) (low, +y)
head = [head[1], head[0], head[3], head[2]]
wedge = cq.Workplane().add(cq.Solid.makeLoft([cq.Wire.makePolygon(foot, close=True),
                                              cq.Wire.makePolygon(head, close=True)], ruled=True))
top = top.union(wedge).union(plate)

# --- cable guide: the stiff USB-C cable leaves the socket, makes one loose loop and is tied down here ---
GUIDE, GUIDE_DIR = (4.0, 39.0, 40.0), (-0.451, -0.739, 0.500)
gd = cq.Vector(*GUIDE_DIR).normalized()
gup = (cq.Vector(0, 0, 1) - gd * gd.z).normalized()
gp = cq.Plane(origin=GUIDE, xDir=gd, normal=gup)
gx, gy, gz = GUIDE
strut = cq.Workplane("XY").workplane(offset=gz - 12).polyline(
    [(X0, OW - 3), (30, OW - 3), (gx + 9, gy + 3), (gx - 7, gy + 3)]).close().extrude(9)
block = cq.Workplane(gp).workplane(offset=-8).rect(16, 15).extrude(12)
top = top.union(strut).union(block)

# --- cuts (after all unions, so nothing fills them in again) ---
top = top.cut(box(X0 - 8, X1, -HW, HW, ZB, ZT))                                   # the servo itself
top = top.cut(box(X0 - 8, 15.0, -OW - 1, -HW + .1, 2.0, 26.0))                    # windows for the servo cables
top = top.cut(box(X0 - 8, 15.0, HW - .1, OW + .1, 2.0, 26.0))
top = top.cut(prism([at(-2, H / 2 + .3), at(D, H / 2 + .3), at(D, -H / 2 - .3), at(-2, -H / 2 - .3)], y - 51, y + 51))
top = top.cut(cq.Workplane(gp).workplane(offset=-3.2).rect(24, 6.5).extrude(12))  # cable groove
for side in (-1, 1):
    top = top.cut(cq.Workplane(gp).workplane(offset=-14).center(0, side * 4.8).rect(4, 2).extrude(28))   # zip tie
for off in (-22.5, 22.5):                                # camera screws, heads sunk from behind
    x, z = at(D, 0)
    top = top.cut(cyl(1.7, 30, (x + 8 * d[0], y + off, z + 8 * d[2]), (-d[0], 0, -d[2])))
    top = top.cut(cyl(3.3, 40, (x - SEAT * d[0], y + off, z - SEAT * d[2]), (-d[0], 0, -d[2])))
for hx, hy in HOLES:                                     # servo screws: 3 mm under the head
    top = top.cut(cyl(1.4, 10, (hx, hy, ZT - 2), (0, 0, 1)))
    top = top.cut(cyl(2.7, 60, (hx, hy, ZT + 3), (0, 0, 1)))

strap = box(X0, X1, -OW - EAR, OW + EAR, ZB - STRAP_T, ZB - 0.4)
for cx, cy in CLAMP:
    hole = cyl(1.7, 40, (cx, cy, ZB - 20), (0, 0, 1))
    top, strap = top.cut(hole), strap.cut(hole)
    top = top.cut(cyl(3.4, 14, (cx, cy, ZB + EAR_T - .1), (0, 0, 1)))             # room for the nut and a spanner
cq.exporters.export(top, f"{OUT}/camera_mount.stl", tolerance=0.02)
cq.exporters.export(strap, f"{OUT}/camera_mount_strap.stl", tolerance=0.02)
for n, s in (("mount", top), ("strap", strap)):
    print(n, "solids", len(s.solids().vals()), "valid", s.val().isValid(),
          "volume %.0f cm3" % (s.val().Volume() / 1000))
