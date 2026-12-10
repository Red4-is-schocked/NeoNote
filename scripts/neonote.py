#!/usr/bin/env python3
# NeoNote rebrand: runs before the build. Change the settings below and rebuild.
import json, os, re, shutil

APP_NAME = "Neonote"                   # name under the icon and inside the app
ACCENT   = (0.659, 0.333, 0.969)       # accent colour (red, green, blue from 0 to 1) - neon purple
ICON_PNG = "scripts/neonote-icon.png"  # 1024x1024 app icon

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

# 0. Fix: Microsoft deleted the onnxruntime package repo, so fetch the same version from a copy of it
OLD = "https://github.com/microsoft/onnxruntime-swift-package-manager"
NEW = "https://github.com/Entertech/onnxruntime-swift-package-manager.git"
REV = "b7fb7f7dea8a2469e6335d95a61b8f36d0dc83b2"   # the exact 1.24.2 commit BitChord uses
p = "BitChordKit/Package.swift"
s = open(p).read()
s = s.replace(f'.package(url: "{OLD}", exact: "1.24.2")', f'.package(url: "{NEW}", revision: "{REV}")')
open(p, "w").write(s)
for p in ["BitChordKit/Package.resolved", "BitChord.xcworkspace/xcshareddata/swiftpm/Package.resolved"]:
    if os.path.exists(p):
        d = json.load(open(p))
        for pin in d.get("pins", []):
            if pin.get("identity") == "onnxruntime-swift-package-manager":
                pin["location"] = NEW
                pin["state"] = {"revision": REV}
        json.dump(d, open(p, "w"), indent=2)
print("onnxruntime source fixed")

# 1. Name under the icon
p = "App/BitChord.xcodeproj/project.pbxproj"
s = open(p).read()
s = s.replace("INFOPLIST_KEY_CFBundleDisplayName = BitChord;", f'INFOPLIST_KEY_CFBundleDisplayName = "{APP_NAME}";')
open(p, "w").write(s)

# 2. Text inside the app (only the translated text, never the keys the code uses)
def fix(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "value" and isinstance(v, str):
                o[k] = v.replace("BitChord", APP_NAME)
            else:
                fix(v)
    elif isinstance(o, list):
        for v in o: fix(v)
n = 0
for dirpath, _, files in os.walk("App"):
    for f in files:
        if f.endswith(".xcstrings"):
            fp = os.path.join(dirpath, f)
            d = json.load(open(fp, encoding="utf-8"))
            before = json.dumps(d)
            fix(d.get("strings", {}))
            if json.dumps(d) != before:
                n += 1
                json.dump(d, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("text files changed:", n)

# 3. Accent colour
p = "App/BitChord/Assets.xcassets/AccentColor.colorset/Contents.json"
d = json.load(open(p))
r, g, b = ACCENT
d["colors"][0]["color"]["components"] = {"alpha": "1.000", "red": f"{r:.3f}", "green": f"{g:.3f}", "blue": f"{b:.3f}"}
json.dump(d, open(p, "w"), indent=2)

# 4. App icon
icon = "App/BitChord/AppIcon.icon"
shutil.rmtree(icon)
os.makedirs(icon + "/Assets")
shutil.copy(ICON_PNG, icon + "/Assets/neonote.png")
json.dump({
    "fill": {"solid": "srgb:0.00000,0.00000,0.00000,1.00000"},
    "groups": [{"layers": [{"name": "neonote", "image-name": "neonote.png", "glass": False,
                            "position": {"scale": 1, "translation-in-points": [0, 0]}}]}],
    "supported-platforms": {"squares": "shared"}
}, open(icon + "/icon.json", "w"), indent=2)
print("Rebranded as", APP_NAME)
