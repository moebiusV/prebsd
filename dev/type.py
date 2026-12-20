#!/usr/bin/python3 -I
"""type.py LINE...: write QEMU monitor commands (sendkey) that type each LINE and Enter on the VGA console.
Pipe the output to the monitor socket: type.py root runner | socat - UNIX-CONNECT:/vm/mon.sock"""
import sys, time
SHIFT = dict(zip('~!@#$%^&*()_+{}|:"<>?', ['grave_accent', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', 'minus', 'equal',
             'bracket_left', 'bracket_right', 'backslash', 'semicolon', 'apostrophe', 'comma', 'dot', 'slash']))
PLAIN = {' ': 'spc', '-': 'minus', '=': 'equal', '[': 'bracket_left', ']': 'bracket_right', '\\': 'backslash', ';': 'semicolon',
         "'": 'apostrophe', ',': 'comma', '.': 'dot', '/': 'slash', '`': 'grave_accent', '\t': 'tab'}

def key(c):
    if c in SHIFT: return 'shift-' + SHIFT[c]
    if c in PLAIN: return PLAIN[c]
    return 'shift-' + c.lower() if c.isupper() else c

def mon(cmd, pause):
    sys.stdout.write(cmd + '\r\n'); sys.stdout.flush(); time.sleep(pause)

mon('', 0.04)
for line in sys.argv[1:]:
    for c in line: mon('sendkey ' + key(c), 0.04)
    mon('sendkey ret', 0.5)
