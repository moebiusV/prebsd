#!/bin/sh
# install-macos.sh MACFUSE.dmg PKGCONF.tar.xz: as root in a macOS guest, put
# in what mounting a FUSE file system needs: macFUSE, and pkg-config for the
# configure scripts that look for it.
set -eu
dmg=$1 src=$2
mnt=$(mktemp -d)
trap 'hdiutil detach -quiet "$mnt" 2>/dev/null || :' EXIT
hdiutil attach -nobrowse -mountpoint "$mnt" "$dmg"
installer -pkg "$(ls "$mnt"/*.pkg "$mnt"/Extras/*.pkg 2>/dev/null | head -1)" -target /
hdiutil detach -quiet "$mnt"
trap - EXIT
rmdir "$mnt"
b=$(mktemp -d)
tar -xf "$src" -C "$b"
cd "$b"/pkgconf-*
./configure --prefix=/usr/local >/dev/null
make -j2 >/dev/null
make install >/dev/null
ln -sf pkgconf /usr/local/bin/pkg-config
cd /
rm -rf "$b"
/usr/local/bin/pkg-config --modversion fuse3 fuse
