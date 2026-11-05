# Typed into the shell of the NetBSD i386 install image (nbinstall.py): installs NetBSD from the sets of the image onto ld0 (the empty virtio disk).
# No network is used; sysinst is not used (its menus cannot be answered reliably over a serial line).
fdisk -f -i -a -u -0 -s 169/63/41942977 -c /usr/mdec/mbr ld0
disklabel ld0 | sed -e "/^ e:/d" -e "s/^5 partitions/8 partitions/" > /tmp/dl
echo " a: 37748736 63 4.2BSD 0 0 0" >> /tmp/dl
echo " b: 4194241 37748799 swap" >> /tmp/dl
disklabel -R -r ld0 /tmp/dl
newfs -O 2 /dev/rld0a > /dev/null
mount /dev/ld0a /mnt
for s in base etc comp man modules text misc rescue kern-GENERIC; do tar -xzpf /i386/binary/sets/$s.tgz -C /mnt || echo FAIL $s; done
( cd /mnt/dev && ./MAKEDEV all )
printf "/dev/ld0a / ffs rw 1 1\n/dev/ld0b none swap sw 0 0\nkernfs /kern kernfs rw\nptyfs /dev/pts ptyfs rw\nprocfs /proc procfs rw\ntmpfs /tmp tmpfs rw,-s=256M\n" > /mnt/etc/fstab
printf "rc_configured=YES\nhostname=netbsd32\ndhcpcd=YES\nsshd=YES\nntpd=NO\nmakemandb=NO\n" >> /mnt/etc/rc.conf
printf "menu=Boot NetBSD:boot netbsd\nconsdev=com0\ntimeout=1\n" > /mnt/boot.cfg
printf "PermitRootLogin yes\nUseDNS no\nPasswordAuthentication yes\n" >> /mnt/etc/ssh/sshd_config
H=$(pwhash runner)
chroot /mnt /usr/sbin/useradd -m -G wheel -s /bin/sh -p "$H" runner
chroot /mnt /usr/sbin/usermod -p "$H" root
cp /mnt/usr/mdec/boot /mnt/boot
installboot -v -o timeout=1 /dev/rld0a /usr/mdec/bootxx_ffsv2
sync
umount /mnt
halt -p
