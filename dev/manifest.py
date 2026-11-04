#!/usr/bin/python3 -I
"""manifest.py FILE set NAME key=value...  |  manifest.py FILE get NAME key  |  manifest.py FILE names
MANIFEST.json holds one object per image, keyed by name; set merges keys into it."""
import json, os, sys
f, cmd = sys.argv[1], sys.argv[2]
m = json.load(open(f)) if os.path.exists(f) else {"images": {}}
if cmd == "set":
    e = m["images"].setdefault(sys.argv[3], {})
    for kv in sys.argv[4:]:
        k, v = kv.split("=", 1)
        e[k] = int(v) if k == "size" else v
    json.dump(m, open(f + ".new", "w"), indent=2, sort_keys=True)
    open(f + ".new", "a").write("\n")
    os.replace(f + ".new", f)
elif cmd == "get":
    print(m["images"].get(sys.argv[3], {}).get(sys.argv[4], ""))
elif cmd == "names":
    print("\n".join(sorted(m["images"])))
