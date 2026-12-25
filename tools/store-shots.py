#!/usr/bin/env python3
"""Brings the app pictures on the site in line with the App Store's.

The pictures in site/shots/ are the apps' own store pictures. When the pictures of an app
are changed in App Store Connect, the site must change too (owner, 25 Dec 2026):

    tools/store-shots.py            fetch the current store pictures and rewrite site/shots/
    tools/store-shots.py --check    say which apps' store pictures changed since; exit 1 if any

It reads Apple's public lookup for the developer account, so it sees only what is live in
the store. store-shots.json records which store picture each site picture was made from.
Needs ImageMagick (magick). FlowJitsu's three pictures are raw screens kept by hand, so
for FlowJitsu it only reports a change.
"""
import json, pathlib, re, subprocess, sys, tempfile, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "site" / "shots"
RECORD = ROOT / "store-shots.json"
DEVELOPER = 1376363500
# app: (App Store id, [(which store picture, file, width, height)])
APPS = {
    "feeds-speeds": (6851300381, [(1, "feeds-1.webp", 480, 1043), (1, "feeds-peek.webp", 320, 696)]),
    "pipefitter": (6847393886, [(2, "pipefitter-2.webp", 480, 1043), (1, "pipefitter-peek.webp", 320, 696)]),
    "crossword": (6846846409, [(1, "crossword-1.webp", 480, 1043)]),
    "joyful-noise": (6443610160, [(2, "joyful-1.webp", 480, 1043)]),
    "flowjitsu": (6757253111, []),
}

def store():
    with urllib.request.urlopen(f"https://itunes.apple.com/lookup?id={DEVELOPER}&entity=software") as r:
        return {x["trackId"]: x for x in json.load(r)["results"] if "trackId" in x}

def main():
    live = store()
    record = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    changed = []
    for app, (track, outputs) in APPS.items():
        if track not in live:
            print(f"{app}: not in the store's answer"); changed.append(app); continue
        urls = live[track]["screenshotUrls"]
        if record.get(app, {}).get("pictures") != urls: changed.append(app)
        if "--check" in sys.argv: continue
        with tempfile.TemporaryDirectory() as tmp:
            for index, name, w, h in outputs:
                big = re.sub(r"/[0-9]+x[0-9]+bb\.(jpg|png)$", "/1290x2796bb.png", urls[index - 1])
                src = pathlib.Path(tmp) / f"{index}.png"
                urllib.request.urlretrieve(big, src)
                subprocess.run(["magick", str(src), "-resize", f"{w}x{h}!", "-quality", "82", str(SHOTS / name)], check=True)
                print(f"{app}: {name} from store picture {index} (version {live[track]['version']})")
        record[app] = {"version": live[track]["version"], "pictures": urls}
    if "--check" in sys.argv:
        print("store pictures changed for: " + ", ".join(changed) if changed else "site pictures match the store")
        sys.exit(1 if changed else 0)
    RECORD.write_text(json.dumps(record, indent=1) + "\n")
    if "flowjitsu" in changed: print("flowjitsu: its store pictures changed; its site pictures are kept by hand")

main()
