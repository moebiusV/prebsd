#!/usr/bin/env python3
"""build-simh's hook for sergev/qemu, the PIC32 fork of QEMU 2.3 (2015).

Its code generators are Python 2 and its configure refuses Python 3; this makes
them Python 3, and adds a GNUmakefile so that "make qemu-pic32" leaves
BIN/qemu-pic32, as build-simh expects.  Run in the extracted source tree.
"""
import glob
import re


def rewrite(path, subs, required=()):
    with open(path, encoding="utf-8") as f:
        old = f.read()
    new = old
    for i, (pat, repl) in enumerate(subs):
        new, n = re.subn(pat, repl, new, flags=re.M)
        if not n and i in required:
            raise SystemExit("patch-qemu-pic32: %s: %r not found" % (path, pat))
    if new != old:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)


# The second: glibc's fortified longjmp takes this QEMU's coroutine switches for a
# smashed stack, and aborts it as it stops.
rewrite("configure", [(r"or sys\.version_info >= \(3,\)", ""),
                      (r"-D_FORTIFY_SOURCE=2", "-D_FORTIFY_SOURCE=0")], required=(0, 1))
generators = glob.glob("scripts/qapi*.py") + ["scripts/tracetool.py"]
generators += glob.glob("scripts/tracetool/**/*.py", recursive=True)
for path in generators:
    rewrite(path, [
        (r"\.has_key\(", ".__contains__("),
        (r"print >> *sys\.stderr, (.*)$", r"sys.stderr.write('%s\\n' % (\1,))"),
        (r"except (\([^()]*\)|[\w.]+), (\w+):", r"except \1 as \2:"),
        (r"from ordereddict import", "from collections import"),
        (r"string\.maketrans", "str.maketrans"),
        (r"^([ \t]*)import StringIO$", r"\1import io"),
        (r"StringIO\.StringIO\(", "io.StringIO("),
        (r"= values \+ \[", "= list(values) + ["),
        (r"= filter\((lambda .*?), (\w+)\)$", r"= list(filter(\1, \2))"),
        (r"return map\((lambda .*?), (\w+)\)$", r"return list(map(\1, \2))"),
        (r"= map\((lambda .*?), (\w+)\)$", r"= list(map(\1, \2))"),
    ])

with open("GNUmakefile", "w", encoding="utf-8") as f:
    f.write("""# written by prebsd's simh/patch-qemu-pic32.py
qemu-pic32:
\t./configure --cc="$(CC) -std=gnu17" --host-cc="$(CC) -std=gnu17" --python=python3 \\
\t    --target-list=mipsel-softmmu --disable-werror --disable-docs --disable-sdl \\
\t    --disable-gtk --disable-vnc --disable-virtfs --disable-tools \\
\t    --extra-cflags="-include sys/sysmacros.h -w"
\t$(MAKE) -f Makefile
\tmkdir -p BIN
\tcp mipsel-softmmu/qemu-system-mipsel BIN/qemu-pic32
.PHONY: qemu-pic32
""")
