#!/usr/bin/python3 -I
"""macos-gui.py NAME CMD...: see and drive the screen of the dev-images macOS
guest NAME, through its QMP socket.
  show                 OCR the screen: line of text with its centre
  click "TEXT" [N]     click the Nth (1st) line that holds TEXT
  at X Y               click at screen pixels
  scroll X Y N         turn the wheel N notches down with the pointer at X Y
  key K...             press keys (QEMU qcodes; a+b for a chord)
  type "text"          type it
  typefile FILE        type FILE's first line (a password, kept off the command line)
  wait "TEXT" SECONDS  until TEXT is on screen
Needs tesseract and Pillow here, docker, and the guest running."""
import json, os, subprocess, sys, time
name = sys.argv.pop(1)
here = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "mirror", "dev", "work", "vm-" + name)
qemu = subprocess.Popen(["docker", "exec", "-i", "dev-vm-" + name, "socat", "-", "UNIX-CONNECT:/vm/qmp.sock"],
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
def qmp(cmd, **args):
    qemu.stdin.write(json.dumps({"execute": cmd, "arguments": args}) + "\n"); qemu.stdin.flush()
    while True:
        line = qemu.stdout.readline()
        if not line: sys.exit("qmp: no answer from " + name)
        r = json.loads(line)
        if "return" in r: return r["return"]
        if "error" in r: sys.exit("qmp: " + r["error"]["desc"])
qemu.stdout.readline(); qmp("qmp_capabilities")

def screen():
    ppm = os.path.join(here, "screen.ppm")
    qmp("screendump", filename="/vm/screen.ppm")
    with open(ppm, "rb") as f:
        f.readline(); w, h = map(int, f.readline().split())
    big = os.path.join(os.environ.get("TMPDIR", "."), "macos-gui-%s.png" % name)
    subprocess.run(["python3", "-I", "-c", "import sys\nfrom PIL import Image\ni=Image.open(sys.argv[1]).convert('L');i.resize((i.width*2,i.height*2)).save(sys.argv[2])", ppm, big], check=True)
    tsv = subprocess.run(["tesseract", big, "-", "--psm", "11", "tsv"], capture_output=True, text=True).stdout
    lines = {}
    for row in tsv.splitlines()[1:]:
        c = row.split("\t")
        if len(c) == 12 and c[11].strip():
            lines.setdefault(tuple(c[1:5]), []).append((int(c[6]) // 2, int(c[7]) // 2, int(c[8]) // 2, int(c[9]) // 2, c[11]))
    out = []
    for ws in lines.values():
        x0 = min(a[0] for a in ws); x1 = max(a[0] + a[2] for a in ws)
        y0 = min(a[1] for a in ws); y1 = max(a[1] + a[3] for a in ws)
        out.append((" ".join(a[4] for a in ws), (x0 + x1) // 2, (y0 + y1) // 2))
    return w, h, out

def at(x, y, w, h):
    move = [{"type": "abs", "data": {"axis": "x", "value": x * 32767 // w}},
            {"type": "abs", "data": {"axis": "y", "value": y * 32767 // h}}]
    qmp("input-send-event", events=move); time.sleep(0.3)
    for down in (True, False):
        qmp("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": down}}]); time.sleep(0.15)

def key(chord):
    qmp("send-key", keys=[{"type": "qcode", "data": k} for k in chord.split("+")]); time.sleep(0.15)

def type_text(text):
    names = {" ": "spc", "-": "minus", "=": "equal", ".": "dot", ",": "comma", "/": "slash", ";": "semicolon", "'": "apostrophe", "\\": "backslash", "\n": "ret"}
    shifted = {"_": "minus", "+": "equal", ":": "semicolon", '"': "apostrophe", "?": "slash", ">": "dot", "<": "comma", "|": "backslash", "!": "1", "@": "2", "*": "8", "(": "9", ")": "0", "&": "7", "~": "grave_accent"}
    for ch in text:
        if ch.isupper(): key("shift+" + ch.lower())
        elif ch in shifted: key("shift+" + shifted[ch])
        else: key(names.get(ch, ch))

cmd, a = sys.argv[1], sys.argv[2:]
if cmd == "show":
    w, h, lines = screen(); print("screen %dx%d" % (w, h))
    for t, x, y in sorted(lines, key=lambda l: (l[2], l[1])): print("%4d,%4d  %s" % (x, y, t))
elif cmd == "click":
    w, h, lines = screen()
    # "=TEXT": the whole line, so that a button is not taken for a sentence
    want = a[0].lower()
    hit = [l for l in lines if (l[0].lower() == want[1:] if want.startswith("=") else want in l[0].lower())]
    n = int(a[1]) if len(a) > 1 else 1
    if len(hit) < n: sys.exit("not on screen: " + a[0])
    at(hit[n - 1][1], hit[n - 1][2], w, h); print("clicked", hit[n - 1])
elif cmd == "at":
    w, h, _ = screen(); at(int(a[0]), int(a[1]), w, h)
elif cmd == "scroll":   # scroll X Y N: turn the wheel N notches down with the pointer at X Y
    w, h, _ = screen(); x, y = int(a[0]), int(a[1])
    qmp("input-send-event", events=[{"type": "abs", "data": {"axis": "x", "value": x * 32767 // w}}, {"type": "abs", "data": {"axis": "y", "value": y * 32767 // h}}])
    time.sleep(0.3)
    for _ in range(int(a[2])):
        for down in (True, False):
            qmp("input-send-event", events=[{"type": "btn", "data": {"button": "wheel-down", "down": down}}]); time.sleep(0.05)
elif cmd == "key":
    for k in a: key(k)
elif cmd == "type":
    type_text(a[0])
elif cmd == "typefile":
    with open(a[0]) as f: type_text(f.readline().rstrip("\n"))
elif cmd == "wait":
    end = time.time() + int(a[1])
    while time.time() < end:
        if any(a[0].lower() in l[0].lower() for l in screen()[2]): sys.exit(0)
        time.sleep(10)
    sys.exit("timed out waiting for " + a[0])
