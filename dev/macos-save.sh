#!/bin/sh
# macos-save.sh NAME: keep the running dev-images macOS guest NAME as a new
# image.  Flattens its disk, boots that to delete the paths listed in
# mirror/dev/work/vm-NAME/delete.list, turn off update downloads and zero the
# free space, and leaves it compressed as new.qcow2 in mirror/dev/work/vm-NAME.
# Boot it (DEV_DISK=/vm/new.qcow2) and check it before "macos-save.sh NAME
# install", which puts it and oc.qcow2 in mirror/vm and keeps the old files
# beside them as *.orig.
set -eu
n=$1
cd "$(dirname "$0")"
root=$(cd .. && pwd)
v=$root/mirror/vm w=$root/mirror/dev/work/vm-$n c=dev-vm-$n

if [ "${2:-}" = install ]; then
    for f in "$n.qcow2:new.qcow2" "$n.opencore.qcow2:oc.qcow2"; do
        to=$v/${f%:*} from=$w/${f#*:}
        [ -f "$from" ] || { echo "$from is missing" >&2; exit 1; }
        [ -e "$to.orig" ] || cp -p "$to" "$to.orig"
        cp "$from" "$to.part"
        chmod 444 "$to.part"
        mv -f "$to.part" "$to"
    done
    cd "$v"
    { grep -v -e "  $n\.qcow2\$" -e "  $n\.opencore\.qcow2\$" SHA256SUMS
      sha256sum "$n.qcow2" "$n.opencore.qcow2"; } | sort -k2 >SHA256SUMS.new
    mv SHA256SUMS.new SHA256SUMS
    echo "$n: installed"
    exit 0
fi

flat() {    # flat OUT: work.qcow2 and what it stands on, as one disk
    docker run --rm -v "$w:/vm" -v "$root/mirror:/mirror:ro" alpine:edge sh -c \
        'apk add -q qemu-img >/dev/null && qemu-img convert -c -O qcow2 -o compression_type=zstd /vm/work.qcow2 "/vm/$1"' sh "$1"
}
./dev-images ssh "$n" 'rm -rf /var/tmp/fs /var/tmp/mnt /var/tmp/v7.img /var/tmp/head.tar /var/tmp/try.sh /var/tmp/install-macos.sh /var/tmp/install.log /var/tmp/macfuse-5.5.0.dmg /var/tmp/pkgconf-3.0.11.tar.xz; sync' </dev/null
./dev-images stop "$n" || docker rm -f "$c" >/dev/null
echo "$(date +%T) flattening"
flat flat.qcow2
echo "$(date +%T) cleaning and zeroing"
export DEV_DISK=/vm/flat.qcow2 DEV_OC=/vm/oc.qcow2
./dev-images ssh "$n" true </dev/null
# $w/delete.list: literal guest paths the owner has approved, one to a line
if [ -f "$w/delete.list" ]; then
    docker exec -i "$c" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR \
        -o BatchMode=yes -i /vm/key -p 2222 root@127.0.0.1 \
        'while IFS= read -r p; do rm -rf -- "$p" 2>/dev/null || echo "kept (refused): $p"; done' <"$w/delete.list"
fi
./dev-images ssh "$n" 'softwareupdate --schedule off >/dev/null 2>&1
    defaults write /Library/Preferences/com.apple.SoftwareUpdate AutomaticDownload -bool false
    pmset -a hibernatemode 0 standby 0 autopoweroff 0 2>/dev/null
    free=$(df -g /System/Volumes/Data | awk "NR==2{print \$4}")
    dd if=/dev/zero of=/var/root/zero bs=1m count=$(( (free - 1) * 1024 )) 2>&1 | tail -1
    sync; rm -f /var/root/zero; sync; sleep 30' </dev/null
# Tahoe can hang while shutting down; everything above is on disk, so end QEMU
./dev-images stop "$n" || docker rm -f "$c" >/dev/null
echo "$(date +%T) compressing"
flat new.qcow2
docker run --rm -v "$w:/vm" alpine:edge rm -f /vm/flat.qcow2
ls -l "$w/new.qcow2"
echo "$(date +%T) done"
