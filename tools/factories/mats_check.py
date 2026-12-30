"""Whether the images of every material of the table are there."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import base
bad = [n for n in base.mats.TABLE if not base.mats._find(base.mats.TABLE[n][0] + "_0_Color")]
print("MISSING", [(n, base.mats.TABLE[n][0]) for n in bad])
