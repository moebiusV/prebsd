#!/bin/sh
# alpine-rootfs.sh: run in an Alpine container of the guest's architecture: install into /target, pack /out/root.raw, leave /out/vmlinuz and /out/initrd.img.
set -e
T=/target
apk add --no-cache e2fsprogs >/dev/null
mkdir -p $T/etc/apk $T/dev $T/proc $T/sys $T/etc/mkinitfs
cp /etc/apk/repositories $T/etc/apk/
for d in "null c 1 3" "zero c 1 5" "random c 1 8" "urandom c 1 9" "tty c 5 0" "console c 5 1"; do set -- $d; mknod -m 666 $T/dev/$1 $2 $3 $4; done
echo 'features="base ext4 virtio"' > $T/etc/mkinitfs/mkinitfs.conf
fl=$FLAVOR; [ "$ARCH" != armhf ] || fl=virt
pkgs=$(sed -e 's/#.*//' /packages/alpine-vm.txt | tr -s ' \n' ' ')
apk --root $T --initdb --keys-dir /etc/apk/keys --update-cache add alpine-base linux-$fl linux-$fl-dev $pkgs
echo "root:runner" | chroot $T chpasswd
printf 'PermitRootLogin yes\nUseDNS no\nPasswordAuthentication yes\n' >> $T/etc/ssh/sshd_config
printf 'auto lo\niface lo inet loopback\nauto eth0\niface eth0 inet dhcp\n' > $T/etc/network/interfaces
echo "$NAME" > $T/etc/hostname
printf '/dev/vda / ext4 rw,relatime 0 1\n' > $T/etc/fstab
grep -v '^tty[0-9]' $T/etc/inittab > $T/etc/inittab.new; mv $T/etc/inittab.new $T/etc/inittab
echo "$CON::respawn:/sbin/getty -L 115200 $CON vt100" >> $T/etc/inittab
for s in devfs dmesg mdev hwdrivers; do chroot $T rc-update add $s sysinit; done
for s in modules sysctl hostname bootmisc syslog networking; do chroot $T rc-update add $s boot; done
chroot $T rc-update add sshd default
for s in mount-ro killprocs savecache; do chroot $T rc-update add $s shutdown; done
# the kernel and initramfs for QEMU's -kernel/-initrd (an arm64 or riscv64 Image comes gzipped from Alpine: QEMU wants it plain)
cp $T/boot/vmlinuz-$fl /out/vmlinuz.in; cp $T/boot/initramfs-$fl /out/initrd.img
if [ "$(head -c2 /out/vmlinuz.in | od -An -tx1 | tr -d ' ')" = 1f8b ]; then zcat /out/vmlinuz.in > /out/vmlinuz; rm /out/vmlinuz.in; else mv /out/vmlinuz.in /out/vmlinuz; fi
mke2fs -q -t ext4 -L root -d $T -F /out/root.raw 4G
