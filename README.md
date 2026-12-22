# Chess fingers and camera mount for the WidowX 250

3D-printable parts for a Trossen / Interbotix **WidowX 250** arm that plays chess: two finger designs and a wrist mount
for the Intel RealSense D415.

<img src="images/plate.png" width="360" align="right">

## Printing it: all you need to do

**Printer:** Bambu Lab H2D, 0.4 nozzles. **About 7 hours, 145 g.**

1. Download **[`print_plate.3mf`](https://github.com/lucasmeijer/widowx-chess-fingers/raw/main/print_plate.3mf)** and
   open it in Bambu Studio (2.9 or newer). Everything is already set up, including the H2D, the textured PEI plate and
   all print settings.
2. Load **two colours of PLA Basic**: filament 1 any dark colour, filament 2 any bright one (only the fingertips, 9 g).
3. Slice and print. Leave the front door or top cover open (normal for PLA on the H2D).
4. Snap off the brims and the few supports under the two camera-mount parts. **Nothing else to do.** Please don't
   drill, glue or sand anything; just hand over all the parts.

You'll get 4 + 4 fingers (two designs, each with spares), a camera mount and its clamp. The four tall thin fingers
standing upright are meant to be like that.

> The file was built and sliced with Bambu Studio 2.9.2 without errors. These parts have not been printed before.

## V-groove fingers: Design

![grasp](images/scene.png)

A pair of identical fingers that bolt to the stock gripper carriages with the stock **M2×14** bolts. The
mounting plate is Trossen's own `Finger_Blank` interface, copied exactly (it matches the stock finger to
0.1 mm³), so the fit and the servo-angle→gap calibration stay the same.

### What changed compared with the stock fingers
| | stock | chess finger |
|---|---|---|
| reach below the carriage | 31 mm | **76 mm**: the carriage stays above a 90 mm king while the tips grip a pawn's head |
| tip width | 29 mm | **14 mm**, so the fingers fit diagonally between neighbours |
| tip thickness (closing axis) | 4 → 10 mm taper | 8 mm |
| gripping face | flat | **90° V-groove**, which pulls the piece to the finger centreline (±5 mm capture, about the arm's error) |
| tip | square | outer chamfer and rounded corners that slide off neighbouring heads; bright band for the cameras |

Simulated minimum clearance to neighbouring pieces (opening 26 mm, tips 30 mm up; negative = collision).
The closing angle is measured from the rank:

| scenario | stock 0° / 22.5° / 45° | chess 0° / 22.5° / 45° |
|---|---|---|
| pawn rank, tall pieces behind | 3.6 / −0.8 / −4.4 | 3.1 / 3.1 / **4.2** |
| pawn surrounded by 8 pawns | 3.6 / −0.8 / 1.8 | 3.1 / 3.1 / **8.6** |
| pawn surrounded by 8 kings | −7.7 / −9.6 / −4.4 | −1.4 / −0.5 / **4.2** |

**Close diagonally (45°) to the rank whenever possible.** With these fingers that direction always clears.

![section](images/section.png)

Tip stiffness (5 N grip, cantilever from the carriage): PETG 0.44 mm, PLA 0.25 mm, PLA-CF/PETG-CF ~0.22 mm,
PA6-CF 0.15 mm.

## Mounting on the arm
Unscrew each stock finger (2 × M2×14), put a chess finger on with the same bolts and the same orientation
(lip against the end of the carriage, V-groove facing the other finger), and tighten gently. If a Ø2.4 hole
is tight, run a 2.4 mm drill through it by hand.

Software after mounting:
- The fingertips are **45 mm further from the wrist** than the stock ones. Add 45 mm to your tool-centre
  point (e.g. the `ee_gripper_link` offset) and to any floor/collision checks before moving low, then
  verify with a slow touch test.
- Hold detection: a pawn head (Ø17) closes at a ~14 mm face gap, a pawn neck (Ø11) at only ~5.6 mm
  (the V-groove lets thin parts sit deep). Grip pieces by the head or widest upper part so "holding"
  stays clearly distinguishable from "closed empty".

## For the arm's owner: screws (not needed for printing)
| for | screws |
|---|---|
| fingers to gripper | the stock M2×14 bolts |
| mount to the gripper servo | 4 × M2.5 self-tapping, 6 mm (holes in the servo are 4 mm deep) |
| clamp to mount (optional) | 4 × M3 × 16 + nuts |
| camera to mount | 2 × M3 × 6 (max 3 mm into the camera), 1 × ¼"-20 × 3/8" from below (don't go longer) |

## If something doesn't fit
| problem | fallback |
|---|---|
| mount screws don't line up (holes are slotted, ±2 mm) | bolt on the clamp instead |
| no bolts or clamp doesn't hold | 2.5 mm zip ties through the side-tab holes, round under the servo |
| clamp is loose on the servo sideways | a layer of tape inside its walls |
| camera holes or tripod screw don't work | rubber bands or a zip tie round camera and mount |
| tripod tab presses on the camera | cut the tab off; the two M3 screws are enough |
| new fingers don't fit the gripper | put the stock fingers back |

## Files
| path | what |
|---|---|
| `print_plate.3mf` | ready-to-print H2D plate with everything, settings embedded |
| `stl/` | each part; the V-groove fingers are already in print orientation, the plate script turns the others |
| `src/chess_finger.py`, `src/lip_finger.py`, `src/camera_mount.py` | parametric generators (CadQuery) |
| `src/make_plate.py`, `src/bambu_settings.py` | build the plate file (see `AGENTS.md`) |
| `AGENTS.md` | notes for a coding agent asked to modify or re-slice this |

## Regenerating
See `AGENTS.md`. On first run the finger generators download Trossen's `Finger_Carriage.zip` (the official mounting
interface, not redistributed here) from their docs into `trossen/`.

## Lip fingers (experimental, not printed yet)
`src/lip_finger.py` → `stl/lip_finger_*.stl`. The piece rests on a 10 mm notched lip under its collar; the knight is
pinched at the head by the lip ends. The plate prints them standing on their tips, so the lips are flat on the bed (strongest, no supports). Piece sizes were estimated from photos (±2 mm). Face-to-face openings (mm), from the CAD stock
closed gap of 12 mm, which still needs a ruler check:

| piece | tip height above board | close to | open to |
|---|---|---|---|
| pawn | 23 | 29 | 41 |
| rook | 28 | 32 | 42 |
| bishop | 33 | 30 | 42 |
| queen | 41 | 28 | 45 |
| king | 42 | 30 | 47 |
| knight (close across the head's thickness) | 47 | 31 | 41 |

## Camera mount
`src/camera_mount.py` → `stl/camera_mount.stl`, `stl/camera_mount_clamp.stl`. The D415 sits upright (USB-C towards
-y in the gripper frame) behind the fingers, pitched 27° down. Screw the mount to the gripper servo first, then attach
the camera. The extrinsics change, so recalibrate.

