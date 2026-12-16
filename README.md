# Chess fingers for the WidowX 250 gripper

3D-printable gripper fingers for the Interbotix / Trossen **WidowX 250** (and other X-series arms with the same
finger carriage), designed for picking Staunton chess pieces (~30 mm bases on ~32.6 mm squares).

![grasp](scene.png)

A pair of identical fingers that bolt to the stock gripper carriages with the stock **M2×14** bolts. The
mounting plate is Trossen's own `Finger_Blank` interface, copied exactly (it matches the stock finger to
0.1 mm³), so the fit and the servo-angle→gap calibration stay the same.

## What changed compared with the stock fingers
| | stock | chess finger |
|---|---|---|
| reach below the carriage | 31 mm | **76 mm**: the carriage stays above a 90 mm king while the tips grip a pawn's head |
| tip width | 29 mm | **14 mm**, so the fingers fit diagonally between neighbours |
| tip thickness (closing axis) | 4 → 10 mm taper | 8 mm |
| gripping face | flat | **90° V-groove**, which pulls the piece to the finger centreline (±5 mm capture, about the arm's error) |
| tip | square | outer chamfer and rounded corners that slide off neighbouring heads; orange band for the cameras |

Simulated minimum clearance to neighbouring pieces (opening 26 mm, tips 30 mm up; negative = collision).
The closing angle is measured from the rank:

| scenario | stock 0° / 22.5° / 45° | chess 0° / 22.5° / 45° |
|---|---|---|
| pawn rank, tall pieces behind | 3.6 / −0.8 / −4.4 | 3.1 / 3.1 / **4.2** |
| pawn surrounded by 8 pawns | 3.6 / −0.8 / 1.8 | 3.1 / 3.1 / **8.6** |
| pawn surrounded by 8 kings | −7.7 / −9.6 / −4.4 | −1.4 / −0.5 / **4.2** |

**Close diagonally (45°) to the rank whenever possible.** With these fingers that direction always clears.

![section](section.png)

Tip stiffness (5 N grip, cantilever from the carriage): PETG 0.44 mm, PLA 0.25 mm, PLA-CF/PETG-CF ~0.22 mm,
PA6-CF 0.15 mm.

## Printing (Bambu H2D)
- **Print 2 copies.** Both fingers are the same part.
- Files are already in print orientation: the **gripping face (the one with the V-groove) is flat on the
  plate**. There are no overhangs steeper than 45°, so no supports are needed.
- Two colours: import `chess_finger_body.stl` + `chess_finger_tipband.stl` **together** and answer "Yes"
  to *load as a single object with multiple parts*. Give the body a dark colour and the 8 mm tip band a
  bright one (orange or magenta). Use the **same material** for both parts (PLA+PLA or PETG+PETG), because
  PLA and PETG don't bond.
  For one colour, use `chess_finger_onepiece.stl`.
- Material: PETG-CF or PLA-CF is best (stiff, matte). Plain PLA or PETG works too.
- 0.4 mm nozzle, 0.12–0.16 mm layers, **5 walls**, 40 % infill (gyroid), 5 mm brim (long, narrow part).
- Check the M2 holes (Ø2.4) are clear before mounting. If they're tight, run a 2.4 mm drill through by hand.

## Mounting
Unscrew each stock finger (2 × M2×14), put the chess finger on with the same bolts and the same
orientation (lip against the end of the carriage, V-groove facing the other finger), and tighten gently.

## Software after mounting
- The fingertips are **45 mm further from the wrist** than the stock ones. Add 45 mm to your tool-centre
  point (e.g. the `ee_gripper_link` offset) and to any floor/collision checks before moving low, then
  verify with a slow touch test.
- Hold detection: a pawn head (Ø17) closes at a ~14 mm face gap, a pawn neck (Ø11) at only ~5.6 mm
  (the V-groove lets thin parts sit deep). Grip pieces by the head or widest upper part so "holding"
  stays clearly distinguishable from "closed empty".

## Regenerating
`chess_finger.py` rebuilds the STLs. The parameters at the top set the length, width, V size and tip band.
On first run it downloads Trossen's `Finger_Carriage.zip` (the official mounting interface) from their docs.

```
pip install cadquery trimesh manifold3d numpy
python chess_finger.py .
```
