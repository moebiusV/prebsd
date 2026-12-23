#!/usr/bin/python3 -I
"""answers.py PAIRS: type answers on the guest's serial console (/vm/ser.sock) as it asks.
PAIRS is REGEX=>TEXT pairs separated by ;; ; each REGEX is waited for in the console stream, in order, then TEXT and Enter are typed one
character at a time (the emulated serial port of the big-endian machines drops input that comes fast).  Run in the QEMU container; it ends
after the last pair or when the console closes."""
import re, socket, sys, time
pairs = [p.split("=>", 1) for p in sys.argv[1].split(";;")]
s = socket.socket(socket.AF_UNIX)
for _ in range(120):
    try: s.connect("/vm/ser.sock"); break
    except OSError: time.sleep(2)
s.settimeout(5)
buf = ""
for rx, text in pairs:
    pat = re.compile(rx)
    while not pat.search(buf):
        try: d = s.recv(4096)
        except socket.timeout: continue
        if not d: sys.exit(0)
        buf = (buf + d.decode("latin-1"))[-4000:]
    time.sleep(2)
    for ch in text: s.sendall(ch.encode()); time.sleep(0.4)
    s.sendall(b"\r"); buf = ""
