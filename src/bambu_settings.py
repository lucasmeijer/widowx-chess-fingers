"""Post-process a plate 3MF re-exported by OrcaSlicer/Bambu Studio (Bambu project format):
name the parts, put every tip band on filament 2 and embed the per-object print settings.
Usage: unzip the exported 3MF into DIR, delete DIR/Metadata/project_settings.config (so the printer's own
presets are used), run `python bambu_settings.py DIR`, then zip DIR's contents back into a .3mf."""
import re, sys

SETTINGS = [("wall_loops", "5"), ("sparse_infill_density", "40%"), ("sparse_infill_pattern", "gyroid"),
            ("layer_height", "0.16"), ("brim_type", "outer_only"), ("brim_width", "5"), ("enable_support", "0")]
p = f"{sys.argv[1]}/Metadata/model_settings.config"
s = open(p).read()
extra = "".join(f'    <metadata key="{k}" value="{v}"/>\n' for k, v in SETTINGS)


def fix(m):
    o = m.group(0).replace('<metadata key="extruder" value="1"/>\n', '<metadata key="extruder" value="1"/>\n' + extra, 1)
    body, band = re.findall(r'<part id="\d+" subtype="normal_part">.*?</part>', o, re.S)  # band = 2nd part
    b = re.sub(r'(<metadata key="name" value=")[^"]*"', r'\1body (filament 1: dark)"', body, count=1)
    t = re.sub(r'(<metadata key="name" value=")[^"]*"', r'\1tip band (filament 2: bright)"', band, count=1)
    t = t.replace('<metadata key="matrix"', '<metadata key="extruder" value="2"/>\n      <metadata key="matrix"', 1)
    return o.replace(body, b).replace(band, t)


open(p, "w").write(re.sub(r'<object id="\d+".*?</object>', fix, s, flags=re.S))
