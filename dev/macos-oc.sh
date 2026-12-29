#!/bin/sh
# macos-oc.sh IN.qcow2 OUT.qcow2: a macOS guest's OpenCore disk, set to boot
# by itself.  ScanPolicy 257 lists only macOS volumes, so the picker has
# nothing to choose.  Runs inside an Alpine container.
set -eu
apk add -q qemu-img mtools sfdisk >/dev/null
cd /tmp
qemu-img convert -O raw "$1" o.raw
at=$(($(sfdisk -d o.raw | grep -m1 start= | sed 's/.*start= *\([0-9]*\).*/\1/') * 512))
mcopy -i o.raw@@$at ::EFI/OC/config.plist config.plist
sed '/<key>ScanPolicy<\/key>/{n;s/<integer>[0-9]*</<integer>257</;}' config.plist >new.plist
grep -A1 '<key>ScanPolicy</key>' new.plist | grep -q '>257<'
mcopy -o -i o.raw@@$at new.plist ::EFI/OC/config.plist
qemu-img convert -c -O qcow2 o.raw "$2"
