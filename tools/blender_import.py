"""Brings Benin3D zones into Blender at their right places.
In Blender: Scripting tab, Open, choose this file, set FOLDER and NEAR, press Run.
Or: blender --python tools/blender_import.py"""
import json, math, os
import bpy

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models")  # Change this if Blender can't find it
NEAR = "Statue de l'Amazone"  # A name from places.json
REACH = 300                   # Meters around it

with open(os.path.join(FOLDER, "zones.json"), encoding="utf-8") as f: zones = json.load(f)
with open(os.path.join(FOLDER, "places.json"), encoding="utf-8") as f: places = json.load(f)
place = next(p for p in places if NEAR.lower() in p["name"].lower())
half = zones["size"] / 2
for z in zones["zones"]:
    away = math.hypot(max(0, abs(z["x"] - place["x"]) - half), max(0, abs(z["z"] - place["z"]) - half))
    if away > REACH: continue
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(FOLDER, z["id"] + ".glb"))
    holder = bpy.data.objects.new(z["id"], None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = (z["x"], -z["z"], 0)  # Blender has z up and y north
    for o in set(bpy.data.objects) - before - {holder}:
        if o.parent is None: o.parent = holder
    print("Loaded", z["id"])
