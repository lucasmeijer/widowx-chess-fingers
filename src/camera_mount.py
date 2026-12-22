"""D415 wrist mount for the WidowX 250 gripper (first design, not test-fitted).

Frame = the arm's gripper_link (mm): +x towards the fingertips, +y closing axis, +z up. A two-part clamp goes round
the gripper motor (28.5 x 46.5 mm section); the camera screws to a tilted plate with 2 x M3, 45 mm apart.
"""
import sys, math
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
HW, ZT, ZB = 14.25 + 0.2, 35.25 + 0.2, -11.25 - 0.2     # motor half width, top, bottom (0.2 clearance)
X0, X1, WALL = 4.0, 39.0, 4.0
TILT, FRONT = 27.0, (25.0, -27.5, 65.0)                  # camera pitch down; centre of the camera's front face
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
web = prism([(X0, ZT + WALL - 1), (15, ZT + WALL - 1), at(D + 2.5, -9)], -HW - WALL + .6, HW + WALL - .6)
ears = box(X0, X1, HW, HW + 10, ZB, ZB + 5).union(box(X0, X1, -HW - 10, -HW, ZB, ZB + 5))
saddle = box(X0, X1, -HW - WALL, HW + WALL, ZB, ZT + WALL).cut(box(X0 - 1, X1 + 1, -HW, HW, ZB - 1, ZT))
top = saddle.union(ears).union(web).union(plate)
top = top.cut(prism([at(0, H / 2 + .3), at(D, H / 2 + .3), at(D, -H / 2 - .3), at(0, -H / 2 - .3)], y - 50, y + 50))   # camera clearance
for off in (-22.5, 22.5):
    x, z = at(D, 0)
    top = top.cut(cq.Workplane().add(cq.Solid.makeCylinder(1.7, 30, cq.Vector(x + 8 * d[0], y + off, z + 8 * d[2]),
                                                          cq.Vector(-d[0], 0, -d[2]))))
    top = top.cut(cq.Workplane().add(cq.Solid.makeCylinder(3.2, 40, cq.Vector(x - PLATE_T * d[0], y + off, z - PLATE_T * d[2]),
                                                          cq.Vector(-d[0], 0, -d[2]))))
# USB-C cable guide. The socket is in the end of the camera (see PORT), pointing sideways. The cable is stiff,
# so the tray holds the plug, bends the cable once and ties it down pointing back up the arm.
# Tray coordinates: (b, s) = mm behind the camera's front face, mm from the camera's centre towards the socket end.
PORT = (15.7, 36.0)                                      # Intel's D415 model
BOOT, BEND, TAIL = 30.0, 26.0, 22.0                      # plug + boot length (MEASURE), bend radius, straight after
INNER, SIDE = 13.0, 2.0


def cable_path():
    b0, s0 = PORT
    pts = [(b0, 52.5), (b0, s0 + BOOT)]
    for i in range(1, 16):
        a = math.pi / 2 * i / 15
        pts.append((b0 + BEND * (1 - math.cos(a)), s0 + BOOT + BEND * math.sin(a)))
    pts.append((b0 + BEND + TAIL, s0 + BOOT + BEND))
    return pts


def offset(pts, o):
    out = []
    for i, p in enumerate(pts):
        a, c = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        tx, ty = c[0] - a[0], c[1] - a[1]
        n = math.hypot(tx, ty)
        out.append((p[0] - ty / n * o, p[1] + tx / n * o))
    return out


ox, oz = at(0, 0)
plane = cq.Plane(origin=(ox, y, oz), xDir=(-d[0], 0, -d[2]), normal=u)      # local x = behind, local y = towards socket


def band(o0, o1, up0, up1):
    p = cable_path()
    return cq.Workplane(plane).workplane(offset=up0).polyline(offset(p, o0) + offset(p, o1)[::-1]).close().extrude(up1 - up0)


half = INNER / 2
tray = band(-half - SIDE, half + SIDE, -7, -4)
tray = tray.union(band(half, half + SIDE, -4.1, 4)).union(band(-half - SIDE, -half, -4.1, 4))
beam = cq.Workplane(plane).workplane(offset=-10).center((D + 26) / 2, 41).rect(26 - D, 30).extrude(6)
tray = tray.union(beam)
for b, sy, along_s in ((PORT[0], 60.0, True), (PORT[0] + BEND + 12, PORT[1] + BOOT + BEND, False)):   # zip ties
    for side in (-1, 1):
        c = (b + side * (half - 1), sy) if along_s else (b, sy + side * (half - 1))
        size = (1.8, 3.4) if along_s else (3.4, 1.8)
        tray = tray.cut(cq.Workplane(plane).workplane(offset=-12).center(*c).rect(*size).extrude(20))
top = top.union(tray)
strap = box(X0, X1, -HW - 10, HW + 10, ZB - 5, ZB - 0.3)
for sx in (13, 30):
    for sy in (-1, 1):
        hole = cq.Workplane().add(cq.Solid.makeCylinder(1.7, 14, cq.Vector(sx, sy * (HW + 6), ZB - 7), cq.Vector(0, 0, 1)))
        top, strap = top.cut(hole), strap.cut(hole)
cq.exporters.export(top, f"{OUT}/camera_mount_top.stl", tolerance=0.02)
cq.exporters.export(strap, f"{OUT}/camera_mount_strap.stl", tolerance=0.02)
print("solids", len(top.solids().vals()), len(strap.solids().vals()))
