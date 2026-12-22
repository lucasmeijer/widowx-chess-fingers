"""Post-process the plate 3MF exported by OrcaSlicer (Bambu project format): name the parts, put every tip band on
filament 2, embed the per-object print settings and select the textured plate.
Usage: unzip the exported 3MF into DIR, run `python bambu_settings.py DIR`, then zip DIR's contents back into a .3mf."""
import json, re, sys

COMMON = [("wall_loops", "5"), ("sparse_infill_pattern", "gyroid"), ("brim_type", "outer_only")]
SETTINGS = {  # by object name prefix
    "vgroove_finger": [("sparse_infill_density", "40%"), ("brim_width", "5"), ("enable_support", "0")],
    "lip_finger": [("sparse_infill_density", "40%"), ("brim_width", "8"), ("enable_support", "0")],
    # (the only overhang is a 2 mm ledge under the mounting plate: support would be a 75 mm tower for nothing)
    "camera_mount": [("sparse_infill_density", "30%"), ("brim_width", "5"), ("enable_support", "1"),
                     ("support_type", "tree(auto)")],
}
p = f"{sys.argv[1]}/Metadata/model_settings.config"
s = open(p).read()


def fix(m):
    o = m.group(0)
    name = re.search(r'<metadata key="name" value="([^"]*)"', o).group(1)
    settings = next(v for k, v in SETTINGS.items() if name.startswith(k))
    extra = "".join(f'    <metadata key="{k}" value="{v}"/>\n' for k, v in COMMON + settings)
    o = o.replace('<metadata key="extruder" value="1"/>\n', '<metadata key="extruder" value="1"/>\n' + extra, 1)
    parts = re.findall(r'<part id="\d+" subtype="normal_part"[^>]*>.*?</part>', o, re.S)
    assert len(parts) == (2 if "finger" in name else 1), (name, len(parts))
    if len(parts) == 2:                                   # fingers: the second part is the tip band
        body, band = parts
        b = re.sub(r'(<metadata key="name" value=")[^"]*"', r'\1body (filament 1: dark)"', body, count=1)
        t = re.sub(r'(<metadata key="name" value=")[^"]*"', r'\1tip band (filament 2: bright)"', band, count=1)
        t = t.replace('<metadata key="matrix"', '<metadata key="extruder" value="2"/>\n      <metadata key="matrix"', 1)
        o = o.replace(body, b).replace(band, t)
    return o


open(p, "w").write(re.sub(r'<object id="\d+".*?</object>', fix, s, flags=re.S))

# keep the printer settings in the project; choose the plate the H2D normally has (the profile defaults to Cool Plate,
# whose bed temperature is too low for PLA to stick to textured PEI)
p = f"{sys.argv[1]}/Metadata/project_settings.config"
c = json.load(open(p))
c["curr_bed_type"] = "Textured PEI Plate"
# one 0.4 nozzle on each side of the H2D; without this Bambu Studio's slicer stops with "No valid nozzle found"
c["extruder_nozzle_stats"] = ["Standard#1", "Standard#1"]
json.dump(c, open(p, "w"), indent=4)
