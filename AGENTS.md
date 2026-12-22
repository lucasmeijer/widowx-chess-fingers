# Notes for coding agents

The human's goal is usually just **"print these"**. In that case: open `print_plate.3mf` in Bambu Studio,
load PLA Basic in two colours (filament 1 dark, filament 2 bright), slice and print. Don't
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
1. `python src/chess_finger.py stl`, `python src/lip_finger.py stl`, `python src/camera_mount.py stl`.
   Deps: `cadquery trimesh manifold3d numpy`. The first run downloads Trossen's CAD into `trossen/` (gitignored).
2. `cd src && python make_plate.py` → `print_plate_plain.3mf`: all parts placed in print orientation, no settings.
3. Flatten Bambu's H2D 0.4 machine, 0.16 mm process and two PLA Basic filament presets (Orca's CLI can't resolve
   `inherits`/`include`; colours in the filament files; `wipe_tower_x` 40, `wipe_tower_y` 230), then
   `orca-slicer --load-settings "m.json;p.json" --load-filaments "f1.json;f2.json" --arrange 0 --export-3mf plate.3mf`.
4. Unzip, run `python src/bambu_settings.py <dir>` (part names, tip band → filament 2, per-object settings, textured
   plate), zip back as `print_plate.3mf`. **Keep `Metadata/project_settings.config`**: without it Orca moves objects and
   reports G-code conflicts.
5. Verify: `orca-slicer --arrange 0 --slice 0 print_plate.3mf` → "Success", 581 layers, ~6 h 20 min, ~145 g, support only
   on the two camera-mount parts.

## Sanity checks after any geometry change
- All three STLs watertight. The body + band volumes sum to the one-piece volume.
- The mount region (x > −9.5 in the Trossen frame) still equals the stock `Finger.stl` (XOR volume ≈ 0).
- No downward-facing faces steeper than 45° above z = 0.2 mm in the print-oriented one-piece STL.
