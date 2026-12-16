# Notes for coding agents

The human's goal is usually just **"print these"**. In that case: open `print_plate.3mf` in Bambu Studio,
load two colours of the same material (filament 1 dark, filament 2 bright), slice and print. Don't
regenerate anything. The README's quick start has the fallbacks.

## Invariants: do not change
- **Mounting interface** (the plate with the C-slot, the two Ø2.4 holes 20 mm apart, the lip): it is
  Trossen's `Finger_Blank.stl` trimmed to the stock 29 × 14 mm envelope, and must stay byte-for-byte
  geometric. `src/chess_finger.py` unions it in, so never remodel it.
- **Gripping-face plane** (y = −1 in the Trossen frame, z = 0 in the print-oriented STLs): moving it
  changes the robot's servo-angle → gap calibration.
- Both fingers are the **same part** (mounted rotated 180°). Keep the design symmetric about its
  centreline (z = 0 in the Trossen frame).
- Print orientation is gripping face down. The V-groove walls are exactly 45°, so no supports are
  needed. Keep any new feature at ≤ 45° overhang.

## Pipeline
1. `python src/chess_finger.py stl` → `stl/chess_finger_{body,tipband,onepiece}.stl` (print orientation).
   Deps: `cadquery trimesh manifold3d numpy`. The first run downloads Trossen's CAD into `trossen/`
   (gitignored; their server needs a browser-like User-Agent, which the script sends).
   Tunables at the top: `X_TIP` (length), `W` (tip width), `V_HALF`/`V_DEPTH` (groove), `BAND` (tip
   band height).
2. `cd src && python make_3mf.py 4` → `print_plate_plain.3mf`, a plain core-spec 3MF with 4 objects × 2
   parts and no settings.
3. Open or re-export it with Bambu Studio / OrcaSlicer (CLI:
   `orca-slicer --export-3mf out.3mf --outputdir o print_plate_plain.3mf`) to get the Bambu project
   format. Unzip it, **delete `Metadata/project_settings.config`** (otherwise it carries an empty
   printer preset), run `python src/bambu_settings.py <dir>` (part names, tip band → filament 2,
   per-object walls/infill/brim), and zip it back as `print_plate.3mf`.
4. Verify by slicing headless with flattened Bambu H2D presets (Orca's CLI can't resolve `inherits`, so
   merge the inheritance chain from `resources/profiles/BBL/{machine,process,filament}` into standalone
   JSONs first). Expected: both T0/T1 used, 0 support features, brim present, ~1 h 55 min for 4 fingers.

## Sanity checks after any geometry change
- All three STLs watertight. The body + band volumes sum to the one-piece volume.
- The mount region (x > −9.5 in the Trossen frame) still equals the stock `Finger.stl` (XOR volume ≈ 0).
- No downward-facing faces steeper than 45° above z = 0.2 mm in the print-oriented one-piece STL.
