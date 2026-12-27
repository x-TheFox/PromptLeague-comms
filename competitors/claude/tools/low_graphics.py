"""Turns down graphics in this project's own copy of the game (.wine), so a fanless Mac stays cool and both bots keep their speed.

python tools/low_graphics.py [on|off]   Run with the game closed. "off" restores the settings saved the first time.
"""
import re, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ini = next((ROOT / ".wine/drive_c/users").glob("*/Documents/My Games/Rocket League/TAGame/Config/TASystemSettings.ini"))
keep = ini.with_suffix(".ini.before-low-graphics")
if sys.argv[1:] == ["off"]:
    shutil.copy2(keep, ini); sys.exit("restored")
if not keep.exists(): shutil.copy2(ini, keep)
off = "DynamicDecals DynamicLights DynamicShadows LightEnvironmentShadows MotionBlur MotionBlurPause DepthOfField AmbientOcclusion Bloom bAllowLightShafts Distortion FilteredDistortion LensFlares FogVolumes AllowRadialBlur AllowImageReflections AllowImageReflectionShadowing bAllowHighQualityMaterials bUseTranslucentArenaShaders bAllowWholeSceneDominantShadows AllowApexCloth bAllowFracturedDamage SpeedTreeLeaves SpeedTreeFronds".split()
want = {k: "False" for k in off} | {"DetailMode": "0", "SkeletalMeshLODBias": "2", "ParticleLODBias": "2", "MaxAnisotropy": "0", "ResX": "640", "ResY": "360", "MaxFilterBlurSampleCount": "4"}
raw = ini.read_bytes(); text = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("latin-1")
head, sep, rest = text.partition("\n[")  # Only the first section, [SystemSettings], is the one in use.
for k, v in want.items(): head = re.sub(rf"(?m)^{k}=[^\r\n]*", f"{k}={v}", head)
out = head + sep + rest
ini.write_bytes(out.encode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else out.encode("latin-1"))
print("low graphics on")
