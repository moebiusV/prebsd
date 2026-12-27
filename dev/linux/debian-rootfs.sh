#!/bin/sh
# debian-rootfs.sh: run in a Debian container of the guest's architecture: debootstrap into /target, pack /out/root.raw, leave /out/vmlinuz and /out/initrd.img.
set -e
T=/target
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq debootstrap e2fsprogs ca-certificates >/dev/null
inc=systemd-sysv,ifupdown,dhcpcd-base,iproute2,openssh-server,initramfs-tools,ca-certificates
if [ $ARCH = powerpc ]; then
    # not an official architecture: debian-ports, signed with its own keys, which the guest needs too
    apt-get install -y -qq curl >/dev/null
    curl -fsSL -o /ports-keyring.deb https://deb.debian.org/debian/pool/main/d/debian-ports-archive-keyring/debian-ports-archive-keyring_2026.02.04_all.deb
    dpkg -i /ports-keyring.deb >/dev/null
    debootstrap --arch=$ARCH --variant=minbase --keyring=/usr/share/keyrings/debian-ports-archive-keyring.gpg \
        --include=$inc,debian-ports-archive-keyring $REL $T http://deb.debian.org/debian-ports
else
    debootstrap --arch=$ARCH --variant=minbase --include=$inc $REL $T http://deb.debian.org/debian
fi
mount -t proc proc $T/proc 2>/dev/null || true
pkgs=$(sed -e 's/#.*//' /packages/debian-vm.txt | tr -s ' \n' ' ')
chroot $T apt-get update -qq
# mkinitramfs runs here under qemu-user with no hardware to look at: name the virtual drivers the guest boots from.
mkdir -p $T/etc/initramfs-tools
printf 'virtio_pci\nvirtio_blk\nvirtio_net\n' >> $T/etc/initramfs-tools/modules
chroot $T apt-get install -y -qq --no-install-recommends $KIMG $pkgs
echo "root:runner" | chroot $T chpasswd
printf 'PermitRootLogin yes\nUseDNS no\nPasswordAuthentication yes\n' > $T/etc/ssh/sshd_config.d/10-runner.conf
printf 'auto lo\niface lo inet loopback\nauto eth0\niface eth0 inet dhcp\n' > $T/etc/network/interfaces
echo "$NAME" > $T/etc/hostname
printf '/dev/vda / ext4 defaults 0 1\n' > $T/etc/fstab
chroot $T systemctl enable ssh serial-getty@$CON.service
cp $(ls $T/boot/vmlinu[xz]-* | head -1) /out/vmlinuz; cp $(ls $T/boot/initrd.img-* | head -1) /out/initrd.img
chroot $T apt-get clean; umount $T/proc 2>/dev/null || true
mke2fs -q -t ext4 -L root -d $T -F /out/root.raw 6G
