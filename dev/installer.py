#!/usr/bin/python3 -I
"""installer.py OS [SOCKET]: answer the prompts of an OS installer on a QEMU serial socket (run inside the QEMU container).
Each rule is (regex, answer); when the regex matches the text received since the last answer, the answer and CR are sent.
The transcript is written to stdout. Exit 0 at the DONE pattern, 1 on a pause longer than IDLE seconds."""
import re, socket, sys, time

IDLE = 900
# OpenBSD 8.0 install80.iso: sets from the CD, no X sets, root and runner with the password runner, sshd on, root ssh login allowed
OPENBSD = [
    (r"CDBOOT [\d.]+\s+boot> $", "boot"),
    (r"\(I\)nstall, \(U\)pgrade, \(A\)utoinstall or \(S\)hell\? ", "i"),
    (r"Terminal type\? \[\w+\]\s*$", ""),
    (r"System hostname\? \(short form, e\.g\. 'foo'\) ", "openbsd32"),
    (r"(Which n|N)etwork interface (do you wish )?to configure\?.*\]\s*$", ""),
    (r"IPv4 address for \w+\? .*\]\s*$", ""),
    (r"IPv6 address for \w+\? .*\]\s*$", ""),
    (r"DNS domain name\? .*\]\s*$", ""),
    (r"DNS nameservers\? .*\]\s*$", ""),
    (r"Password for root account\? \(will not echo\)\s*$", "runner"),
    (r"Password for root account\? \(again\)\s*$", "runner"),
    (r"Start sshd\(8\) by default\? \[\w+\]\s*$", "yes"),
    (r"expect to run the X Window System\? \[\w+\]\s*$", "no"),
    (r"Change the default console to (?:com0|zstty0)\? \[\w+\]\s*$", "yes"),
    (r"Which speed should com0 use\? .*\]\s*$", ""),
    (r"Which speed should zstty0 use\? .*\]\s*$", "done"),     # macppc: the default [1] is not a valid choice
    (r"Setup a user\? .*\]\s*$", "runner"),
    (r"Full name for user runner\? \[.*\]\s*$", ""),
    (r"Password for user runner\? \(will not echo\)\s*$", "runner"),
    (r"Password for user runner\? \(again\)\s*$", "runner"),
    (r"Allow root ssh login\? .*\]\s*$", "yes"),
    (r"What timezone are you in\? .*\]\s*$", "UTC"),
    (r"Which disk is the root disk\? .*\]\s*$", ""),
    (r"Encrypt the root disk with .*\? \[\w+\]\s*$", "no"),
    (r"Use \(W\)hole disk.*\]\s*$", "w"),
    (r"Use \(A\)uto layout.*\]\s*$", "a"),
    (r"Which disk do you wish to initialize\? .*\]\s*$", "done"),
    (r"Location of sets\? .*\]\s*$", ["cd0", ""]),
    (r"Is the disk partition already mounted\? .*\]\s*$", "no"),
    (r"Which disk contains the install media\? .*\]\s*$", "sd1"),
    (r"Which sd1 partition has the install sets\? .*\]\s*$", "i"),
    (r"Pathname to the sets\? .*\]\s*$", ""),
    (r"Set name\(s\)\? .*\]\s*$", ["-game* -x*", ""]),
    (r"Time appears wrong\. Set to .*\? \[\w+\]\s*$", ""),
    (r"Continue without verification\? \[\w+\]\s*$", "yes"),
    (r"Exit to \(S\)hell, \(H\)alt or \(R\)eboot\? \[\w+\]\s*$", "h"),
]
# OpenBSD 5.4 (the last release before the time_t change of 5.5: UFS0 still mounts): the same installer, with these prompts different
OPENBSD54 = [
    (r"successfully completed!.*# $", "halt"),                                    # 5.4 ends at a shell prompt, with no Exit to (S)hell, (H)alt or (R)eboot question
    (r"Which one contains the install media\? .*\]\s*$", ""),                 # 5.4 wording; [cd0]
    (r"Password for runner account\? \(will not echo\)\s*$", "runner"),         # 5.4 wording: "account", not "user runner"
    (r"Password for runner account\? \(again\)\s*$", "runner"),
    (r"disable sshd\(8\) logins to root\? .*\]\s*$", "no"),                  # 5.4: asked once a user is set up; no = root may log in over ssh
    (r"Which one should com0 use\? .*\]\s*$", ""),                          # 5.4 wording of the speed prompt
    (r"Which one do you wish to configure\? .*\]\s*$", ""),                 # 5.4 wording: the interface, then [done]
    (r"\(I\)nstall, \(U\)pgrade or \(S\)hell\? ", "i"),                  # no (A)utoinstall in 5.4
    (r"Start ntpd\(8\) by default\? .*\]\s*$", ""),
    (r"Use DUIDs rather than device names in fstab\? .*\]\s*$", ""),
    (r"Choose your keyboard layout .*\]\s*$", ""),
    (r"Which CD-ROM contains the install media\? .*\]\s*$", ""),
    (r"Location of sets\? .*\]\s*$", ""),                      # [cd]: "cd0" is not a choice here
    (r"DNS nameservers?\? .*\]\s*$", ""),
    (r"Full (?:user )?name for (?:user )?runner\? \[.*\]\s*$", ""),
] + [r for r in OPENBSD if not r[0].startswith(("Location of sets", "DNS nameservers", "Full name for user"))]
RULES = {"openbsd": (OPENBSD, r"has halted|Please press any key to reboot|halted\."),
         "openbsd54": (OPENBSD54, r"has halted|Please press any key to reboot|halted\.")}

def main():
    rules, done = RULES[sys.argv[1]]
    rules = [(re.compile(r, re.S), a) for r, a in rules]
    done = re.compile(done)
    s = socket.socket(socket.AF_UNIX)
    s.connect(sys.argv[2] if len(sys.argv) > 2 else "/vm/ser.sock")
    s.settimeout(5)
    if len(sys.argv) > 3: s.sendall((sys.argv[3] + "\r").encode())      # an answer to a prompt that was already shown (resuming)
    buf, last = "", time.time()
    while True:
        try:
            d = s.recv(4096)
        except socket.timeout:
            d = None
        if d == b"":
            print("\ninstaller.py: the machine closed the line"); return 1
        if d:
            t = d.decode("latin-1")
            sys.stdout.write(t); sys.stdout.flush()
            buf += t; last = time.time()
            buf = buf[-6000:]
            if done.search(buf):
                return 0
            for rx, ans in rules:
                if rx.search(buf):
                    time.sleep(0.3)
                    if isinstance(ans, list):         # a list is used in turn, the last one for good
                        ans = ans.pop(0) if len(ans) > 1 else ans[0]
                    s.sendall((ans + "\r").encode()); buf = ""
                    break
        elif time.time() - last > IDLE:
            print("\ninstaller.py: idle for %d seconds" % IDLE); return 1
sys.exit(main())
