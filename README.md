# Chess fingers for the WidowX 250 gripper

3D-printable gripper fingers for the Interbotix / Trossen **WidowX 250** robot arm, made for picking up chess
pieces.

<img src="images/plate.png" width="300" align="right">

## Printing it: quick start (Bambu H2D, ~2 h, ~45 g)

1. Download **[`print_plate.3mf`](print_plate.3mf)** and open it in Bambu Studio.
   - It holds 4 fingers: 2 + 2 spares. They're small and the same part, so no need to delete any.
   - If asked whether to load the project's settings or presets, either answer is fine: the file has no
     printer preset of its own. Use your usual H2D 0.4 nozzle / 0.16 mm profile.
2. Load **two colours of the same material**, e.g. PLA Basic **black** (filament 1) + PLA Basic **orange** or
   any bright colour (filament 2). PLA and PETG don't bond, so don't mix the two.
3. Slice and print. Everything below is already set in the file:
   - the 8 mm tip bands are on filament 2,
   - per-object settings: 5 walls, 40 % gyroid infill, 0.16 mm layers, 5 mm brim, no supports,
   - the flat, grooved gripping face lies on the plate.
4. Peel off the brim. That's it. No supports, inserts or post-processing. Nothing needs to be included when
   sending them: the arm's own M2 bolts are reused.

Fallbacks:
- If the tip bands come in as separate objects or on the wrong filament: right-click each small tip part →
  *Change filament* → 2.
- For a single colour, just print it all in one filament.
- If you'd rather start from scratch: the STLs in [`stl/`](stl/) are already in print orientation. Import
  `chess_finger_body.stl` + `chess_finger_tipband.stl` together and answer "Yes" to *load as a single object
  with multiple parts*. `chess_finger_onepiece.stl` is the single-colour version.
- Material: any PLA works (tip flex ~0.25 mm). PETG, PLA-CF and PETG-CF are fine too. Don't use TPU or silk PLA.

> Checked by slicing `print_plate.3mf` with OrcaSlicer 2.5.4 using Bambu's H2D 0.4 / 0.16 mm Standard /
> PLA Basic profiles: both filaments used, no supports, brim present, 1 h 53 min, 40 g + 4 g.
> It hasn't been opened in Bambu Studio itself yet. If it misbehaves there, use the STL fallback above.

---

## Design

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

## Files
| path | what |
|---|---|
| `print_plate.3mf` | ready-to-print plate (4 fingers, two colours, settings embedded) |
| `stl/` | the part in print orientation: body, tip band, one-piece |
| `src/chess_finger.py` | parametric generator (CadQuery). Edit the constants at the top |
| `src/make_3mf.py`, `src/bambu_settings.py` | build the plate file (see `AGENTS.md`) |
| `AGENTS.md` | notes for a coding agent asked to modify or re-slice this |

## Regenerating
```
pip install cadquery trimesh manifold3d numpy
python src/chess_finger.py stl
```
On first run the generator downloads Trossen's `Finger_Carriage.zip` (the official mounting interface,
not redistributed here) from their docs into `trossen/`.

## Lip fingers (experimental, not printed yet)
`src/lip_finger.py` → `stl/lip_finger_*.stl`. The piece rests on a 10 mm notched lip under its collar; the knight is
pinched at the head by the lip ends. Print on its side (as exported), with supports under the blade: the layers then
run along the lips. Piece sizes were estimated from photos (±2 mm). Face-to-face openings (mm), from the CAD stock
closed gap of 12 mm, which still needs a ruler check:

| piece | tip height above board | close to | open to |
|---|---|---|---|
| pawn | 23 | 29 | 41 |
| rook | 28 | 32 | 42 |
| bishop | 33 | 30 | 42 |
| queen | 41 | 28 | 45 |
| king | 42 | 30 | 47 |
| knight (close across the head's thickness) | 47 | 31 | 41 |
