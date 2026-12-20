#!/usr/bin/python3 -I
"""nbinstall.py SCRIPT: drive the NetBSD i386 install image on the QEMU serial socket /vm/ser.sock and the monitor /vm/mon.sock (run inside the QEMU container).
The boot menu is on the VGA console: key 2 (boot prompt), "consdev com0" moves the loader to the serial line; then "boot", the terminal type, the language and
the menu item "x: Exit Install System" give a shell, into which the lines of SCRIPT are typed one by one (each waits for the prompt). Exit 0 when the machine has powered off."""
import re, socket, sys, time

def mon(cmds):
    m = socket.socket(socket.AF_UNIX); m.connect("/vm/mon.sock"); m.settimeout(2)
    time.sleep(0.2)
    for c in cmds:
        m.sendall((c + "\r\n").encode()); time.sleep(0.05)
    m.close()

KEYS = {" ": "spc", "-": "minus", ".": "dot", "/": "slash", "=": "equal"}
def typeline(text):
    mon(["sendkey " + (KEYS.get(c) or c) for c in text] + ["sendkey ret"])

s = socket.socket(socket.AF_UNIX); s.connect("/vm/ser.sock"); s.settimeout(3)
buf = ""
def expect(rx, t):
    global buf
    end = time.time() + t
    while time.time() < end:
        if re.search(rx, buf): return
        try: d = s.recv(4096)
        except socket.timeout: continue
        if not d: break
        sys.stdout.write(d.decode("latin-1")); sys.stdout.flush(); buf += d.decode("latin-1"); buf = buf[-4000:]
    sys.exit("nbinstall: timeout waiting for " + rx)
def send(x): s.sendall((x + "\r").encode())

time.sleep(8); mon(["sendkey 2"]); time.sleep(2)           # the boot menu: "Drop to boot prompt"
typeline("consdev com0"); time.sleep(2)
expect(r"> $", 60); buf = ""; send("boot")
expect(r"Terminal type[^:]*:\s*$", 120); buf = ""; send("")
expect(r"Install NetBSD to hard disk|Installation messages in English", 60); time.sleep(1); buf = ""; send("")
expect(r"Exit Install System", 60); time.sleep(1); buf = ""; s.sendall(b"x"); time.sleep(0.5); send("")
expect(r"\n# $", 60)
for line in open(sys.argv[1]):
    line = line.rstrip("\n")
    if not line.strip() or line.startswith("#"): continue
    buf = ""; send(line)
    if line.startswith("halt"): break
    expect(r"\n# $", 900)
end = time.time() + 120
while time.time() < end:
    try:
        if not s.recv(4096): break
    except socket.timeout: pass
sys.exit(0)
