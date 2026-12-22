"""D415 wrist mount for the WidowX 250 gripper (not test-fitted).

Frame = the arm's gripper_link (mm): +x towards the fingertips, +y closing axis, +z up.
Two parts:
- `camera_mount`: camera bracket on a flat base. Screws on by itself: 4 x M2.5 x 6 self-tapping into the holes on the top
  face of the gripper servo (XL430: 16 x 12 mm, 4 mm deep).
- `camera_mount_clamp` (OPTIONAL, if those screws don't work out): a U that goes under the servo and up both sides,
  bolted to the four side tabs of the mount with 4 x M3 x 16 + nuts. Windows leave the servo's cable sockets free.
The camera is mounted upright (USB-C towards -y) with 2 x M3 x 6, 45 mm apart, and one 1/4"-20 x 3/8" screw in its
tripod thread underneath.
"""
import sys, math
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
HW, ZT, ZB = 14.25 + 0.5, 35.25, -11.25 - 0.25            # servo half width, top face, bottom (with clearance)
X0, X1 = 5.0, 36.0                                       # clamp length; the gripper's front plate starts past x = 36
WALL, TOP_T = 3.0, 4.0
OW = HW + WALL                                           # outer half width of the clamp
EAR, TAB_T, CLAMP_T, BOTTOM_T = 10.0, 5.0, 6.0, 4.0   # bolt tabs: width, mount's, clamp's; clamp bottom
PULL = 0.8                                               # gap between the bolt tabs, so the bolts pull the clamp snug
HOLES = [(x, y) for x in (14.0, 26.0) for y in (-8.0, 8.0)]          # servo top face
CLAMP = [(x, s * (HW + WALL + 5.0)) for x in (11.0, 30.0) for s in (-1, 1)]
TILT, FRONT = 27.0, (25.0, -27.5, 65.0)                   # camera pitch down; centre of the camera's front face
D, H = 20.05, 23.0                                       # camera depth, height
SEAT, PLATE_T, PLATE_W, PLATE_H = 3.5, 7.0, 58.0, 21.0   # M3 x 6 -> 2.5 mm into the camera (max 3); plate thickness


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
SLOT = 4.0                                               # travel of the slotted holes


def tripod_slot(start, dia, length):
    """A slot along the camera's depth direction, cut from `start` away from the camera's underside."""
    p = cq.Plane(origin=start, xDir=d, normal=(-u[0], 0, -u[2]))
    return cq.Workplane(p).slot2D(SLOT + dia, dia).extrude(length)


# --- base: flat on the servo, with a bolt tab at each corner for the optional clamp ---
def tabs(z0, z1):
    out = None
    for s_ in (-1, 1):
        a, b = sorted((s_ * (OW - 1), s_ * (OW + EAR)))
        for cx in (11.0, 30.0):
            t_ = box(cx - 4.5, cx + 4.5, a, b, z0, z1)
            out = t_ if out is None else out.union(t_)
    return out


top = box(X0, X1, -OW, OW, ZT, ZT + TOP_T).union(tabs(ZT, ZT + TAB_T))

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

# --- tripod tab: under the camera, one 1/4"-20 x 3/8" screw up into the tripod thread ---
TAB_UP, TAB, TRIPOD = -H / 2 - .3, 4.7, 10.0              # top of the tab, thickness, thread centre behind the front face
tab = prism([at(2.0, TAB_UP), at(2.0, TAB_UP - TAB), at(D + PLATE_T - 1, TAB_UP - TAB), at(D + PLATE_T + 4, -4.0),
             at(D, -4.0), at(D, TAB_UP)], y - 9, y + 9)
x, z = at(TRIPOD, TAB_UP)
top = top.union(tab).cut(tripod_slot((x + 8 * u[0], y, z + 8 * u[2]), 6.8, 30))

# --- cuts (after all unions, so nothing fills them in again) ---
top = top.cut(prism([at(-2, H / 2 + .3), at(D, H / 2 + .3), at(D, -H / 2 - .3), at(-2, -H / 2 - .3)], y - 51, y + 51))
for off in (-22.5, 22.5):                                # camera screws, heads sunk from behind
    x, z = at(D, 0)
    top = top.cut(cyl(1.7, 30, (x + 8 * d[0], y + off, z + 8 * d[2]), (-d[0], 0, -d[2])))
    top = top.cut(cyl(3.3, 40, (x - SEAT * d[0], y + off, z - SEAT * d[2]), (-d[0], 0, -d[2])))
for hx, hy in HOLES:                                     # servo screws: 3 mm under the head; slots forgive +-2 mm in x
    for z_, dia, h in ((ZT - 2, 2.8, 10), (ZT + 3, 5.4, 60)):
        top = top.cut(cq.Workplane("XY").workplane(offset=z_).center(hx, hy).slot2D(SLOT + dia, dia).extrude(h))

# weight: windows through the wedge (leaving a middle web) and through the camera plate between its screws
from_side = [(9.0, 43.5), (19.5, 43.5), (7.5, 55.0)]
for a, b in ((y + 18.0, 20.0), (y - 14.0, y + 14.0)):
    top = top.cut(prism(from_side, a, b))
top = top.cut(prism([at(D - 1, 5.5), at(D + PLATE_T + 1, 5.5), at(D + PLATE_T + 1, -5.5), at(D - 1, -5.5)], y - 14, y + 14))
# --- optional clamp: bottom, two walls, tabs under the mount's ---
u_ = box(X0, X1, -OW, OW, ZB - BOTTOM_T, ZT - PULL).cut(box(X0 - 1, X1 + 1, -HW, HW, ZB, ZT))
u_ = u_.union(tabs(ZT - PULL - CLAMP_T, ZT - PULL)).cut(box(X0 - 1, X1 + 1, -HW, HW, ZB, ZT))
u_ = u_.cut(box(X0 - 8, 15.0, -OW - 1, -HW + .1, 2.0, 26.0)).cut(box(X0 - 8, 15.0, HW - .1, OW + .1, 2.0, 26.0))
u_ = u_.cut(box(16.0, 25.0, -HW + 6, HW - 6, ZB - 20, ZB + 1))
for cx, cy in CLAMP:
    hole = cyl(1.7, 30, (cx, cy, ZT - 15), (0, 0, 1))
    top, u_ = top.cut(hole), u_.cut(hole)
# channel for the tripod screw's head and hex key, coming from below and behind
x, z = at(TRIPOD, TAB_UP - TAB)
top = top.cut(tripod_slot((x, y, z), 11.0, 60))
cq.exporters.export(top, f"{OUT}/camera_mount.stl", tolerance=0.02)
cq.exporters.export(u_, f"{OUT}/camera_mount_clamp.stl", tolerance=0.02)
for n, s in (("mount", top), ("clamp", u_)):
    print(n, "solids", len(s.solids().vals()), "valid", s.val().isValid(),
          "volume %.0f cm3" % (s.val().Volume() / 1000))
