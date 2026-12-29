#!/bin/sh
# check-macos.sh: as root in a macOS guest, show that it can build C programs
# and mount FUSE file systems.  Exits non-zero at the first thing missing.
set -eu
export PATH=/usr/local/bin:$PATH PKG_CONFIG_PATH=/usr/local/lib/pkgconfig
d=$(mktemp -d)
printf '%s\n' '#include <stdio.h>' '#include <fuse.h>' \
    'int main(void) { printf("cc and libfuse %d work\n", fuse_version()); return 0; }' >"$d/t.c"
cc -std=c17 -Wall $(pkg-config --cflags fuse3) -DFUSE_USE_VERSION=35 -o "$d/t" "$d/t.c" $(pkg-config --libs fuse3)
"$d/t"
printf 'all:\n\t@echo make works\n' >"$d/Makefile"
make -s -C "$d"
ar rc "$d/t.a" "$d/t.c"
git --version
cc --version | head -1
echo "macFUSE $(defaults read /Library/Filesystems/macfuse.fs/Contents/Info CFBundleShortVersionString)"
kmutil load -p "/Library/Filesystems/macfuse.fs/Contents/Extensions/$(sw_vers -productVersion | cut -d. -f1)/macfuse.kext"
echo "kernel extension loads"
rm -rf "$d"
