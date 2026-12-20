#!/bin/sh
# install-bsd.sh FAMILY PACKAGE...: as root in a BSD guest, install the packages one at a time (a name the repository lacks is
# reported, not fatal), then drop the package caches. Prints "MISSING: names" for the ones that failed.
fam=$1; shift
# a NetBSD installed from the sets has no hashed certificate directory: https (pkg_add) fails without it
[ "$fam" != netbsd ] || /usr/sbin/certctl rehash >/dev/null 2>&1
missing=
for p in "$@"; do
    case $fam in
    freebsd) pkg install -y "$p" ;;
    openbsd) pkg_add -I "$p" ;;
    netbsd)  PKG_PATH=${PKG_PATH:?} /usr/sbin/pkg_add "$p" ;;
    esac </dev/null >/dev/null 2>&1 || missing="$missing $p"
done
case $fam in
freebsd) pkg clean -a -y >/dev/null 2>&1 ;;
openbsd) rm -rf /var/db/pkg/.cache /tmp/* 2>/dev/null ;;
netbsd)  rm -rf /var/db/pkgin 2>/dev/null
         # pkgsrc installs only python3.NN: give the project the plain name
         if [ ! -e /usr/pkg/bin/python3 ]; then py=$(ls /usr/pkg/bin/python3.[0-9]* 2>/dev/null | head -n 1); [ -z "$py" ] || ln -s "$py" /usr/pkg/bin/python3; fi ;;
esac
echo "MISSING:$missing"
