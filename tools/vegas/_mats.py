"""Which materials the modules name that do not exist."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import base, mats, kit
s = kit.Store(); base.library(s)
seen = set()
for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "*.py")):
    t = open(f, encoding="utf8").read()
    for w in re.findall(r'\.(?:box|block|hexa|mesh|prism|rod|drum|lathe|ball|loft|beam|steel|pipe|wavy|wall|text)\("([a-z_0-9]+)"', t):
        if w not in mats.TABLE and w not in mats.GLOW:
            seen.add((os.path.basename(f), w))
    for w in re.findall(r'(?:put|loot|loot_free|free)\([^"\n]*"([A-Z][A-Za-z0-9]+)"', t):
        if w not in s.props:
            seen.add((os.path.basename(f), w))
print("missing", sorted(seen))
