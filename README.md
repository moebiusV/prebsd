# prebsd - fetch and run Research Unix V4-V7, 32V and TOPS-10 on SIMH

Parent: [All Projects](https://moebiusv.github.io/) | Git Repo: [github.com/moebiusV/prebsd](https://github.com/moebiusV/prebsd) | `git clone https://github.com/moebiusV/prebsd`

Fetches and runs Research Unix V4, V5, V6, V7 and 32V on SIMH (the `pdp11` and `vax780` simulators), and DEC's TOPS-10 6.03 (the `pdp10-ka` and `pdp10-ki` simulators: TOPS-10 is not Unix, but it is older than BSD, and the PDP-10 is where C's floating point and 36 bit words came from), driving the console over telnet and
dropping you at (or running a command in) the single-user shell.  Started as
part of the pdp11-toolchain project, to run the *real* V7 compiler/assembler/
linker against the ported ones.

```
./build-simh                      # once: fetch and build the simulators (simh/bin/)
./prebsd v7-pcollinson 'ls /'     # fetch what is missing, boot the image, run a command
./prebsd -i v7-pcollinson         # boot and give you the root shell; Ctrl-] syncs and stops
./prebsd tops10-603-ka            # TOPS-10 on the KA10: up when the console shows (CP)
./prebsd -k tops10-603-ki         # leave it running (its DC lines stay up); -S stops it
./prebsd -l                       # list the images
./prebsd ini/v7-pcollinson.ini    # by simh config, or by a single-image JSON manifest
./fetch v7-pcollinson             # download + unpack one, no boot (the script; prebsd -f too)
```

`./build-simh` fetches the simulator sources pinned in `simh.json` (open-simh for the PDP-11, VAX and KA10,
Richard Cornwell's tree for the KI10), builds the four simulators and installs them in `simh/bin/`, where `prebsd`
looks first.

`./prebsd -i retrobsd` boots RetroBSD on an emulated PIC32 board.  Its emulator,
a QEMU fork, is built on first use (`./build-simh qemu-pic32`; glib, pixman and
zlib development files).  RetroBSD publishes no binary images, so `dist/` holds
a kernel and SD card built from its commit e7a6580.

## Layout

  * `prebsd`           C driver: fetch (libcurl) + boot (telnet console)
  * `fetch`            download/unpack a disk image (see `images.json`)
  * `images.json`      the manifest: image -> files, ini, boot, mount commands
  * `ini/*.ini`        one simh config per image (device / CPU / memory / boot)
  * `build-simh`       fetch and build the simulators named in `simh.json` into `simh/bin/`
  * `dist/`            the images, gzipped, `v4-`/`v5-`/`v6-`/`v7-`/`32v-` names
  * `pdp11/`           V7 (PDP-11) tape -> disk install scripts, plus the
                       `hpuboot`/`rpuboot` boot blocks and their `.s` sources
  * `vax/`             32V (VAX) tape -> disk install scripts
  * `run3b1`           the AT&T UNIX PC (3B1) runner prebsd calls (FreeBee or MAME)
  * `imd2raw`          ImageDisk (`.IMD`) floppy -> raw sectors, for filsys

## The images

Most bootable disks carry the source tree on their `/usr` partition - V4, V5,
V6 (pcollinson), V7 (pcollinson and the SIMH RL02 kit), and 32V all have it;
only narukeh's V7 image is a source-less pure install.  The canonical source
distribution is the Keith Bostic V7 tape.  For every edition at once, the whole
TUHS Unix Tree is one bzipped tarball - <http://www.tuhs.org/unixtree.tar.bz2> -
rather than crawling the tree file-by-file.

| name             | system           | cc  | src | boot sequence                   |
|------------------|------------------|-----|-----|---------------------------------|
| `v4-aap`         | V4, RK05, 11/45  | yes | yes | `k` -> `unix`, `root` at `login:` |
| `v5-tuhs`        | V5, RK05, 11/45  | yes | yes | `unix` at `@`, `root` at `login:` |
| `v6-pcollinson`  | V6, RK05, 11/40  | yes | yes | `unix` at the `@` prompt        |
| `v7-pcollinson`  | V7, RP06, 11/70  | yes | yes | `boot` -> `hp(0,0)unix`          |
| `v7-rl`          | V7, RL02, 11/45  | yes | yes | `rl(0,0)rl2unix`                |
| `v7-narukeh`     | V7, RP06         | yes | no  | `boot` -> `hp(0,0)unix`          |
| `v7-keithbostic` | V7 tape, install | yes | yes | prebsd runs `pdp11/installv7.py` when the disk is missing |
| `v7-bostic`      | V7, RP06, 11/70  | yes | yes | `boot` -> `hp(0,0)hptmunix`      |
| `v7-bostic-original` | V7, RP06, as built | yes | yes | not booted: the disk before repair, for fsck |
| `32v`            | 32V tape, install| yes | yes | prebsd runs `vax/tdcopy.py`, `vax/install32v.py` when the disk is missing |
| `32v-disk`       | 32V, RP06, VAX   | yes | yes | `unix` at `file :`               |
| `32v-disk-original` | 32V, RP06, as built | yes | yes | not booted: the disk before repair, for fsck |
| `41bsd`          | 4.1BSD, RP06, VAX-11/780 | yes | yes | `hp(0,0)vmunix` at `:`, then `hp0` at `boot device?` |
| `v8-disk`        | V8, RP06, VAX-11/780 | yes | yes | boots by itself, `root` at `login:` |
| `tops10-603-ka`  | TOPS-10 6.03, 4 RP03, KA10 | — | no | `SYSTEM` -> `SCHED` -> date (see `pdp10/README.md`); MTA0 an input tape, MTA1 the DECUS 10-03 tape: imp72's oracle |
| `tops10-603-ki`  | TOPS-10 6.03, 4 RP03, KI10 | — | no | same, with the same tapes; disks made by `pdp10/install-ki.sh`, or taken from `dist/` |

## AT&T UNIX PC (3B1)

The UNIX PC (AT&T 3B1 and 7300, 1985) ran AT&T's System V on a 68010.  Its
disks are run in an emulator, not simh: FreeBee
(<https://github.com/philpem/freebee>, the default) or MAME's `3b1` driver.

```
./prebsd 3b1-robbins             # fetch it and the ROMs; FreeBee on a working copy in work/
./prebsd 3b1-robbins -2 3b1-robbins-empty     # with a second disk
./prebsd 3b1-vcf -e mame         # MAME instead (needs chdman, from mame-tools)
./prebsd -f 3b1-install-3.51     # the install floppies, then:
./prebsd 3b1-robbins -f 3b1-351-01.IMD        # with a floppy; F11 in FreeBee swaps it
```

prebsd hands a 3B1 image to `run3b1` (SIMH does not emulate the machine), with
the options that follow the image name.  It copies the disk to `work/<name>/` on the first run and uses that copy
from then on, so the fetched image stays as it was (`-n` starts again from it).
FreeBee's serial port is the pty `work/<name>/serial-pty`.

| name                | system                                  | contents |
|---------------------|-----------------------------------------|----------|
| `3b1-robbins`       | UNIX PC 3.51, 1400/16/17 (175 MB)       | Foundation, FIXDISK 2.0, development, documentation, curses, encryption |
| `3b1-robbins-full`  | the same                                | the above and many programs added |
| `3b1-robbins-empty` | the same                                | an empty filesystem, for a second disk |
| `3b1-vcf`           | UNIX PC 3.51, 1024/8/17 (67 MB)         | the VCF museum's UNIX PC: demonstrations, accounts tutor, install, demo, games, root |
| `3b1-install-3.51`  | 12 install floppies, 40/2/10, ImageDisk | diagnostics, boot, Foundation Set 1-12; disk 08 also without `phinit` |
| `3b1-roms`          | boot ROMs 14C and 15C                   | needed by both emulators |

Every disk carries a UNIX PC volume home block; filsys reads the filesystem
in its slice with no options (`fsck.filsys -n images/3b1-robbins-allsw-hd.img`,
`mount.filsys images/3b1-vcf-hd.img mnt`).  The floppies are ImageDisk files,
which the emulators read; `./imd2raw` makes a raw copy for filsys.  Disks 01-04
are filesystems; 05-12 are one `cpio` archive across the set.  The Foundation
disk 08 from Bitsavers stops the emulated machine short of a full boot; use
`3b1-351-08-no-phinit.IMD` (FreeBee's README).

Two other files on the VCF page are not taken: the image for Gesswein's MFM
disk emulator (`3b1-emufile_a.gz`, the same disk in another form) and a tar
of its files (`3b1.tgz`).

`dist/3b1-s4load.silent.gz` is the UNIX PC 3.51 boot loader, the program the
boot ROM reads from a disk's loader area and runs.  The 3.51 source tree has
only empty placeholders for it (`/usr/lib/iv/s4load.silent`, `s4load.verbose`),
so it was taken from the disks: the loader area of every hard disk above
(Robbins's three and the VCF museum's, logical blocks 2 to 24) and of install
floppies 01 to 04 (blocks 1 to 23) holds the same 23 blocks, SHA-256 in
`dist/SHA256SUMS`.  That the floppies were made with an `sl` description,
which names `s4load.silent`, and that `/usr/lib/iv/loader` is a link to it,
say it is the silent loader; no copy of the verbose one has been found.  With
it, filsys writes a bootable UNIX PC label:
`disklabel.filsys -d seagate4051 -b s4load.silent disk.img` (or `-d FD10sl` for
a boot floppy), as `iv -i` does.

### Boot tests of filsys's UNIX PC labels

Both were run in FreeBee (2026-12-03) and read off the screen by OCR.

**A hard disk.**  Robbins's disk with its root moved from track 516 to
track 300 (a track is 17 sectors, 8704 bytes), everything before it zeroed,
and the label and loader written again by filsys:

```
cp images/3b1-robbins-allsw-hd.img images/3b1-labelb-test.img
dd if=images/3b1-robbins-allsw-hd.img of=images/3b1-labelb-test.img \
   bs=8704 skip=516 seek=300 count=21884 conv=notrunc
dd if=/dev/zero of=images/3b1-labelb-test.img bs=8704 count=300 conv=notrunc
zcat dist/3b1-s4load.silent.gz > s4load.silent
disklabel.filsys -t unixpc -g 1400/16/17 -s 1:16t -s 2:300t -b s4load.silent \
   images/3b1-labelb-test.img
fsck.filsys -n images/3b1-labelb-test.img
./prebsd 3b1-labelb-test.json -n
```

`3b1-labelb-test.json` is a single-image manifest: `"emulator": "3b1"`, one
file whose `to` is `3b1-labelb-test.img` and whose `sha256` is the disk's
(`sha256sum`), so that nothing is fetched.  The loader printed its banner and
searched the floppy, then the hard disk.  The kernel found its root at
track 300, the boot checked the files, loaded the drivers and stopped at
`Please login:`.  Without the move (root at 516, swap from track 16), the
rewritten disk is Robbins's download byte for byte, SHA-256 and all.

**A boot floppy.**  A floppy made by filsys alone, with the kernel of the
3.51 Floppy Boot Disk (install floppy 02) copied in:

```
./imd2raw images/3b1-351-02.IMD f02.raw
disklabel.filsys -d FD10sl -b s4load.silent boot-fd.img
mkfs.filsys -v sysvr2 -a 3b1 -B 1024 -S 1 boot-fd.img
mkdir m02 mfd
mount.filsys -r f02.raw m02
mount.filsys boot-fd.img mfd
cp m02/unix mfd/unix && ln mfd/unix mfd/UNIX3.51
fusermount -u mfd; fusermount -u m02
./prebsd 3b1-robbins -f "$PWD/boot-fd.img"
```

`fsck.filsys` gives it the counts of AT&T's floppy (167 blocks used, 191
free, 80 inodes), and `disklabel.filsys` reads both as `-d FD10sl`; their
label and loader areas differ only in `cpio`'s volume fields at byte 780.
The ROM booted the floppy before the hard disk: the kernel printed
`Floppy Unix` and asked for the Floppy File System disk, 3 of 12, as AT&T's
boot floppy does.

### Boot test of filsys's 2.11BSD label

`./prebsd bsd211` boots 2.11BSD (`ini/211bsd.ini`) to its single-user shell.
The disk is TUHS's 2.11BSD `root.dsk`.  It is named `211bsd-rp06.disk` here,
but its label says it is an RD54 on the MSCP controller (1220/15/17).  Its
boot block is the RA one, so the ini attaches it to `rq0` on a PDP-11/93;
attached as an RP06 it prints nothing.

Relabelled by filsys (2026-12-03), with the swap partition shrunk and a
partition c added over the whole image:

```
cp images/211bsd-rp06.disk lbl.disk
disklabel.filsys -t bsd211 -g 1220/15/17 -s 0:0:306000:5 -s 1:306000:4000:1 \
   -s 2:0:310908:5 lbl.disk
```

Only 11 bytes of sector 1 change.  The disk booted (the ini pointed at
`lbl.disk`), and 2.11BSD's own `disklabel ra0` printed the three partitions
as written: a 306000 at 0 (2.11BSD), b 4000 at 306000 (swap), c 310908 at 0,
with the drive's type, name, rpm and interleave kept.  The command
`disklabel.filsys` prints for the original disk gives it back byte for
byte.  Partition c stops at the image's 310908 sectors, not the geometry's
311100, because `disklabel.filsys` refuses a slice past the end of the file.

In single user, the guest's `fsck -n /dev/ra0a` asks for a scratch file and,
given one on the root it is checking, reports that file as unreferenced, with
a bad free list.  It says the same of the untouched disk; `fsck.filsys -n`
finds both clean.

## Development environments (dev/)

`dev/dev-images` starts Linux and BSD/illumos systems to build and test
software on (and macOS).  It needs only Docker and, for the virtual machines, `/dev/kvm`.
`dev/dev-images list` shows what is there and what is missing;
`dev/images.conf` is the table.

| name                 | system               | kind      | made by |
|----------------------|----------------------|-----------|---------|
| `debian-sid-amd64`   | Debian sid           | container | `build` |
| `debian-sid-i386`    | Debian sid, i386     | container | `build` |
| `debian-sid-s390x`   | Debian sid, s390x (big-endian) | container | `build` |
| `alpine-edge-amd64`  | Alpine edge (musl)   | container | `build` |
| `alpine-edge-i386`   | Alpine edge, i386    | container | `build` |
| `freebsd-15.0-amd64` | FreeBSD 15.0         | VM        | `build` |
| `openbsd-8.0-amd64`  | OpenBSD 8.0          | VM        | `build` |
| `openbsd-8.0-i386`   | OpenBSD 8.0, i386    | VM        | `build` |
| `netbsd-11.0-amd64`  | NetBSD 11.0          | VM        | `build` |
| `netbsd-11.0-i386`   | NetBSD 11.0, i386    | VM        | `build` |
| `dragonflybsd-6.4.2` | DragonFly BSD 6.4.2  | base      | downloaded |
| `openindiana-202610` | OpenIndiana (illumos)| base      | downloaded |
| `ghostbsd-26.2`      | GhostBSD 26.2        | base      | downloaded |
| `hardenedbsd-15`     | HardenedBSD 15       | base      | downloaded |
| `midnightbsd-4.1.0`  | MidnightBSD 4.1.0    | base      | downloaded |
| `macos-14.8`         | macOS Sonoma 14.8    | base      | installed by hand |
| `macos-15.8`         | macOS Sequoia 15.8   | base      | upgraded from 14.8 |
| `macos-26.7`         | macOS Tahoe 26.7     | base      | upgraded from 15.8 |
| `freebsd-14.5-i386`  | FreeBSD 14.5, i386   | emu       | `dev/launch/launch install` |
| `freebsd-14.5-powerpc` | FreeBSD 14.5, 32-bit PowerPC (big-endian) | emu | `launch install` |
| `freebsd-15.0-powerpc64` | FreeBSD 15.0, 64-bit PowerPC (big-endian) | emu | `launch install` |
| `netbsd-11.0-macppc` | NetBSD 11.0, macppc (32-bit big-endian) | emu | `launch install` |
| `netbsd-11.0-sparc64` | NetBSD 11.0, sparc64 (64-bit big-endian) | emu | `launch install` |
| `openbsd-8.0-sparc64` | OpenBSD 8.0, sparc64 (64-bit big-endian) | emu | `launch install` |
| `openbsd-8.0-macppc` | OpenBSD 8.0, macppc (32-bit big-endian) | emu | `launch install` |

**The macOS images** are installed by hand and then set up so that they boot
with nobody at the screen (OpenCore `ScanPolicy` 257, `dev/macos-oc.sh`) and can
mount FUSE file systems (macFUSE and pkg-config, `dev/guest/install-macos.sh`).
macFUSE needs three things done at the guest's screen, which `dev/macos-gui.py
NAME` reads and drives: full disk access for remote users (System Settings,
Sharing, Remote Login), Allow for the blocked system software (Privacy &
Security), and a restart.  Boot a candidate OpenCore or system disk with
`DEV_OC=` or `DEV_DISK=` (paths under `/vm` in the container), and keep a running
guest as the new image with `dev/macos-save.sh NAME`, then, once a fresh boot of
it has passed, `dev/macos-save.sh NAME install`.

To bring an image up to date, take the labels from `softwareupdate -l` to
`dev/macos-update.sh NAME VERSION LABEL...`, then save from its result with
`DEV_DISK=/vm/up.qcow2`.  `dev/guest/survey-macos.sh` (run as root in the guest)
lists what a frozen image could do without, and deletes nothing: the paths to go
are written to `delete.list` by hand.  `dev/guest/check-macos.sh` shows that a
guest can build C programs and load macFUSE.

**Containers and built VMs** are made once, then run:

```
dev/dev-images build NAME          # install the packages of dev/packages/ on the base
dev/dev-images save NAME           # smoke test it and keep it under mirror/dev/
dev/dev-images run NAME make check # in the current directory (DEV_SYNC=1 for a VM)
```

The i386 OpenBSD and NetBSD machines are installed from their install media
(`dev/prep/fetch-inputs iso`).  The other three VMs start from the images of
<https://github.com/cross-platform-actions>, put in `mirror/vm/`:
`freebsd-15.0-x86-64.qcow2` (freebsd-builder v0.17.0),
`openbsd-8.0-x86-64.qcow2` (openbsd-builder v0.15.0) and
`netbsd-11.0-x86-64.tar.zst` (netbsd-builder v1.2.0).

**Base images** are the ready-made guests of <https://github.com/anyvm-org>,
used as they are: `run`, `ssh` and `stop`, as root, with 6 GB of memory
(`DEV_VM_MEM` changes it) and a fresh disk at every boot.  Put these files of
the release in `mirror/vm/`: `NAME.qcow2.zst` (with its `.zst.1`, ... parts if
it has them), `NAME-host.id_rsa` and `NAME.profile.json`; then

```
cd mirror/vm && cat NAME.qcow2.zst* | zstd -d -o NAME.qcow2 && cd ../..
dev/dev-images run NAME uname -a
```

| name | release |
|------|---------|
| `dragonflybsd-6.4.2` | dragonflybsd-builder v2.0.8 |
| `openindiana-202610` | openindiana-builder v2.1.6 |
| `ghostbsd-26.2`      | ghostbsd-builder v2.0.9 |
| `hardenedbsd-15`     | hardenedbsd-builder v2.0.1 |
| `midnightbsd-4.1.0`  | midnightbsd-builder v2.1.0 |

**Emulated machines** (`emu`) are the BSDs on hardware this machine is not: the
big-endian 32- and 64-bit PowerPC and SPARC machines, and FreeBSD 14.5 on i386
(the last FreeBSD with 32-bit x86 and PowerPC).  They exist to test whether
each system's own `newfs` and `fsck_ffs` make and accept a different filesystem
on a little- and a big-endian machine, on 32 and 64 bits.  There is no KVM for
them: QEMU emulates the processor in software, so an install takes an hour or
more and a boot minutes.  `dev/launch/launch` installs and runs them from the
table `dev/launch/guests.table` (`launch list`, `launch matrix`); each guest
has the QEMU machine, memory limit, network card, firmware and console
settings that made it boot, and the answers the guest's kernel asks for at
boot (NetBSD macppc asks for its root device).  A guest is installed once,

Guests that needed repair, and how, are listed in `dev/launch/REPAIRS.md`.

```
dev/launch/launch fetch NAME       # the installer image, into mirror/dev/iso
dev/launch/launch install NAME     # blank disk, console on a socket; the install is driven by dev/installer.py or by hand
dev/dev-images save NAME           # boots the installed disk, checks ssh, keeps a compressed copy in mirror/dev/
```

and used like the other VMs: `dev/dev-images run NAME CMD` (`DEV_SYNC=1` copies
the working directory in and back), `ssh`, `stop`, and `load` to put a saved
copy back where `launch` finds it.  Root logs in with the password `runner`;
every boot is a fresh overlay.  The firmware images patched for OpenBSD
(OpenBIOS for sparc64 and macppc) are in `mirror/dev/firmware/`, with where
they came from in `SOURCE`.  The saved disks are several gigabytes, so they
live in `mirror/dev/`, not in `dist/`.

**Overlays and frozen disks.** A base disk and a kept disk are never written to by a guest: a run writes into its overlay
(`launch run NAME [OVERLAY]`, "work" by default; it persists, `launch reset NAME` starts it over).  An overlay worth having is
frozen with `launch keep NAME OVERLAY`, which makes it a read-only disk to build on (`launch run NAME NEW --from KEPT`), and
the ones that belong in the image itself (networking, the dev packages) are baked into the saved disk with
`DEV_FROM=KEPT dev-images save NAME`.  **Policy: every frozen disk is compacted**: the free space of the guest is filled
with zeros (`launch zero`), the guest stopped, and the disk rewritten with `qemu-img convert -c`, so only data that matters is
stored (kept overlays keep just their clusters that differ from the disk below).  `keep` and `save` do this by themselves;
a disk frozen earlier is made an overlay again with `launch thaw` and kept again.  The drives use `discard=unmap,detect-zeroes=unmap`,
so the zero-fill does not grow the overlay.  FreeBSD publishes no ports packages for powerpc, so FreeBSD 14.5 powerpc and 15.0
powerpc64 keep only the tools of the base system.

**macOS** (`macos-14.8`) is used the same way, `dev/dev-images ssh macos-14.8`
for a root shell with no window, but it cannot be downloaded ready made and
must not be passed on: Apple's licence allows macOS in a virtual machine only
on Apple hardware.  It was installed from Apple's recovery image with
<https://github.com/kholia/OSX-KVM> (commit 4c378a4), has the Command Line
Tools (clang, make), and root logs in with a key.  Its files in `mirror/vm/`:
`macos-14.8.qcow2`, `.opencore.qcow2`, `.ovmf-code.fd` and `.ovmf-vars.fd`
(from OSX-KVM), `-host.id_rsa` (the key), and `.profile.json`, which also
holds the `osk` string that OSX-KVM's `OpenCore-Boot.sh` gives to QEMU.
Sonoma's support ended in September 2026; macOS 26 is the image to add next.

## AT&T 3B2

The 3B2 (WE32100, big-endian) was AT&T's own porting base for System V
Release 3.  Its install floppies are here for filsys, which reads them; prebsd
does not boot them (SIMH's `3b2-400` can).

| name         | floppies, 80/2/9, 720K raw | release |
|--------------|----------------------------|---------|
| `3b2-svr205` | 10 | System V 2.0.5 |
| `3b2-svr30`  | 27 | System V 3.0 |
| `3b2-svr31`  | 30 | System V 3.1 |
| `3b2-svr32`  | 34 | System V 3.2 |

```
./prebsd -f 3b2-svr32
mount.filsys images/3b2-svr32-essential-utilities-2.img mnt
mount.filsys -o offset=9216 images/3b2-svr32-essential-utilities-1.img mnt
extract.filsys images/3b2-svr32-editing-utilities.img editing
```

Each floppy is one big-endian System V filesystem.  The first Essential
Utilities floppy of each release is the boot floppy, and its filesystem starts
at block 18.  `fsck.filsys` passes 98 of the 101.  The other three are as the
floppies are: the 2.0.5 boot floppy has `/dev` names on a cleared inode, the
3.2 boot floppy a free-inode count that is wrong and unreferenced inodes, and
3.0's second Essential Utilities floppy a wrong free-block count.

Four hard disks with the system installed, as SIMH's 3B2 takes them (raw):

| name            | machine, disk size | filesystems start at block |
|-----------------|--------------------|----------------------------|
| `3b2-400-base`  | 3B2/400, 135 MB    | 10530, 28890 |
| `3b2-400-full`  | 3B2/400, 135 MB    | 10530, 28890 |
| `3b2-400-devel` | 3B2/400, 135 MB    | 10530, 28890 |
| `3b2-700`       | 3B2/700, 633 MB    | 87872, 197440, 1163840 |

All nine filesystems pass `fsck.filsys`.  filsys reads the 3B2's disk label,
so a slice can be named (`-S 0` root, `-S 2` /usr), or the block:

```
./prebsd -f 3b2-400-full
mount.filsys -o offset=5391360 images/3b2-400-full-hd.img mnt     # root
extract.filsys -S 2 images/3b2-400-full-hd.img usr                # /usr
```

## Disk-label test disks

`disk-labels` is not booted: it fetches eight BSD install disks on which
filsys's `disklabel.filsys` and its tests check their labels.

| file | from | label |
|------|------|-------|
| `label-openbsd77-amd64.img` | OpenBSD 7.7 amd64 `miniroot77.img` | MBR 0xA6 + OpenBSD disklabel |
| `label-openbsd77-i386.img` | OpenBSD 7.7 i386 `floppy77.img` | bare 4.4BSD disklabel |
| `label-openbsd77-sparc64.img` | OpenBSD 7.7 sparc64 `miniroot77.img` | Sun SMI |
| `label-netbsd111-amd64.img` | NetBSD 11.1 `amd64-bios-install.img.gz` | MBR 0xA9 + NetBSD disklabel |
| `label-netbsd111-sparc.img` | NetBSD 11.1 sparc `boot.fs.gz` | Sun SMI |
| `label-netbsd111-i386.img` | NetBSD 11.1 i386 `boot1.fs` | none (a magic in its boot code only) |
| `label-freebsd145-i386.img` | FreeBSD 14.5 i386 `mini-memstick.img.xz` | MBR 0xA5 + FreeBSD disklabel |
| `label-dragonfly642.img` | DragonFly 6.4.2 `x86_64 .img.bz2` | MBR 0x6C + disklabel64 |

```
./prebsd -f disk-labels
disklabel.filsys images/label-openbsd77-amd64.img
disklabel.filsys -L mbr images/label-openbsd77-amd64.img   # the kind named, not found
FILSYS_LABEL_IMAGES=$PWD/images ./test_matrix               # in filsys
```

The OpenBSD three match OpenBSD's published SHA256 files.  The five small
ones are in `dist/`; the NetBSD amd64, FreeBSD and DragonFly disks are not
(1.1 GB, 122 MB and 276 MB compressed, past GitHub's 100 MB a file): for
those the release mirrors, and a copy kept in `mirror/`, are the only
sources.

## Notes

* simh must not run while the disk is mounted by `filsys`.  Stage files with
  FUSE, unmount, then boot.
* V7's KL11 console driver hard-codes `LCASE` (`usr/sys/dev/kl.c`), assuming a
  Model 33 Teletype - it uppercases output and lowercases typed input, so `cc
  -S` arrives as `cc -s` (strip) and produces no `.s`.  `prebsd` sends
  `stty -lcase` after boot by default, restoring mixed case (2.11BSD's stty
  answers `unknown mode: -lcase`, which is harmless).  The permanent fix
  would be a kernel rebuild without `LCASE` in `kl.c`.
* The `.ini` files enable `SET CONSOLE TELNET=10023`; `prebsd` answers the
  telnet IAC negotiation so option bytes don't leak into the output.

* The images with `"os": "tops10"` in `images.json` are not Unix: `prebsd` runs the
  simulator named in `"simh"` (`pdp10-ka`, `pdp10-ki`; `$SIMH` overrides), takes the
  console port from the `.ini`, does not send `stty`, and counts the boot as done when
  the console shows the image's `"ready"` text.  See `pdp10/README.md`.

## Sources

Where each image came from, who made it, and the page it was fetched from:

| image | originator | download link | original page |
|-------|-----------|---------------|---------------|
| V4 (RK05 + tape) | Angelo Papenhoff (from the CHM-recovered 1973 Utah tape) | <http://squoze.net/UNIX/v4/> (`disk.rk`, `unix_v4.tap`) | <http://squoze.net/UNIX/v4/README> |
| V5 (RK05) | Dennis Ritchie / TUHS | <https://www.tuhs.org/Archive/Distributions/Research/Dennis_v5/v5root.gz> | <https://www.tuhs.org/Archive/Distributions/Research/Dennis_v5/> |
| V6 (RK05) | Peter Collinson | <https://github.com/pcollinson/unixv6-extras> (`simh/rk0.gz`, `rk1.gz`, `rk2.gz`) | <https://github.com/pcollinson/unixv6-extras> |
| V7 (RP06) | Peter Collinson | <https://github.com/pcollinson/unixv7-extras> (`bootstrap/rp06-0.disk.gz`) | <https://github.com/pcollinson/unixv7-extras> |
| V7 (RL02) | Bob Supnik | <http://simh.trailing-edge.com/kits/uv7swre.zip> | <http://simh.trailing-edge.com/> |
| V7 (pure install) | narukeh | <https://github.com/narukeh/research_unix_v7> (`rp06-0.disk.xz`) | <https://github.com/narukeh/research_unix_v7> |
| V7 (tape) | Keith Bostic / gunkies | gunkies install guide | <https://gunkies.org/wiki/Installing_v7_on_SIMH> |
| 32V (tape) | TUHS / Caldera | 32V distribution tape | <https://www.tuhs.org/Archive/> |
| 4.1BSD (`41bsd`) | UCB; the 1 September 1981 tape as reconstructed by Mike Haertel, from TUHS | installed by this project with the tape's own `mkfs` and `restor` | <https://www.tuhs.org/Archive/Distributions/UCB/4BSD/4.1BSD-19810901-reconstructed/> |
| V8 (`v8-disk`) | TUHS, from Dan Cross's copy of the V8 distribution | installed by <https://github.com/timnewsham/myv8> | <https://www.tuhs.org/Archive/Distributions/Research/Dan_Cross_v8/> |
| TOPS-10 6.03 KA10 (4 RP03) | PiDP-10 project, from Richard Cornwell's tapes | <https://obsolescence.dev/pidp10-sw/tops603ka.zip> | <https://obsolescence.dev/pdp10.html> |
| TOPS-10 6.03 KI10 (system tape) | Richard Cornwell | <https://sky-visions.com/dec/tops603/tapes/kidp_system.tap.bz2> | <https://sky-visions.com/dec/tops10.shtml> |
| DECUS 10 library tape 3 (IMP72 and others) | DECUS; imaged by Trailing Edge | <https://pdp-10.trailing-edge.com/tapes/decuslib10-03.tap.bz2> | <https://pdp-10.trailing-edge.com/> |
| UNIX PC 3.51 disks (`3b1-robbins`, `-full`, `-empty`) | Arnold Robbins | <https://www.skeeve.com/3b1/all-sw+fixdisk-hd.img.gz>, <https://www.skeeve.com/3b1/full+lots-sw.img.gz>, <https://www.skeeve.com/3b1/big-empty.img.gz> | <https://www.skeeve.com/3b1/> |
| UNIX PC 3.51 disk (`3b1-vcf`) | David Gesswein, for the Vintage Computer Federation museum | <http://www.pdp8online.com/3b1/3b1-hd.zip> | <http://www.pdp8online.com/3b1/demos.shtml> |
| UNIX PC 3.51 install floppies | AT&T; imaged for Bitsavers | <http://bitsavers.org/bits/ATT/unixPC/system_software_3.51/> (`01_` to `12_*.IMD`) | <http://bitsavers.org/bits/ATT/unixPC/system_software_3.51/> |
| UNIX PC 3.51 Foundation disk 08 without `phinit` | Arnold Robbins | <https://www.skeeve.com/3b1/os-install/08_Foundation_Set_Ver_3.51_no_phinit.IMD.gz> | <https://www.skeeve.com/3b1/os-install/index.html> |
| 3B2 System V install floppies (2.0.5, 3.0, 3.1, 3.2) | AT&T; collected by Seth Morabito | <https://archives.loomcom.com/3b2/software/> | <https://loomcom.com/3b2/> |
| 3B2 installed hard disks (`3b2-400-*`, `3b2-700`) | Seth Morabito | <https://archives.loomcom.com/3b2/emulator/> | <https://loomcom.com/3b2/emulator.html> |
| UNIX PC boot ROMs | AT&T; imaged by Philip Pemberton | <http://bitsavers.org/pdf/att/3b1/firmware/3b1_roms.zip> | <http://bitsavers.org/pdf/att/3b1/firmware/> |

The 32V disk images (`32v-rp06.disk`, `32v-root.disk`) and the V7 disk image
(`v7-bostic.disk`, built by `pdp11/installv7.py` from the Keith Bostic tape)
were built by this project and are distributed directly from `dist/`.  A disk
restored from a dump tape comes up with its free list wrong (`restor` does not
write it), so each was repaired by its own system: booted under simh by
prebsd, `icheck -s` on the raw root, and stopped without `sync`.  The disks as
built are kept as `v7-bostic-original` and `32v-disk-original`.  The same
repairs made on the host by `fsck.filsys -s` give the same free lists; the
disks differ only where `icheck -s` writes `s_tfree` one too high and
`s_tinode` as 0 (filsys's docs/original-bugs.md, OB-14 and OB-15) and in the
access times of the programs the boot ran.  The TOPS-10 KI10 packs that
`pdp10/install-ki.sh` restores from Cornwell's tape are in `dist/` too
(`dist/SHA256SUMS`), so `mirror-built` brings them back without the
twenty-minute restore.  Both are
also listed in `images.json` — `v7-bostic` and `32v-disk` (`./fetch` grabs the
gzip straight from `dist/`) — so they boot without running the install.
The 4.1BSD disk and its boot program (`41bsd-rp06.disk`, `41bsd-boot`) were
installed from that tape under simh and are served from `dist/`.
The V8 disk and its boot program (`v8-rp06.disk`, `v8-boot`) were likewise
built by this project and are served from `dist/`.  Nokia Bell Labs stated in
2017 that it will not assert its copyright in V8, V9 and V10 against
non-commercial use; that permission covers no other use.  The statement is in
`dist/nokia-v8-v9-v10-statement.pdf` and in the comments of `ini/v8.ini`; keep it
with any copy.
Every other file of `images.json` has a copy in `dist/` too (as fetched, or
gzipped), so that it survives if its site goes: the UNIX PC disks, floppies
and ROMs, the TOPS-10 packs and tape, Xenix, Coherent, System III and V, and
the small disk-label disks (the three large ones are too big for GitHub; see
above).
`prebsd` and `./fetch` always ask the source first, so that it gets its
visit, and use a stashed copy only when the download fails: the one kept in
`mirror/` from an earlier download, then the one in `dist/`.  Either is
checked against the manifest's SHA-256 like a fresh download.

Nothing is booted from `dist/`.  The simulators attach the unpacked copy in
`images/`; when a boot has changed it, the next run sets it aside as
`NAME.modified` and unpacks a fresh one.  A 3B1 disk is booted from a further
copy in `work/`.

## Mounting (mount.filsys)

Mounting is done by [filsys](https://github.com/moebiusV/filsys), a FUSE driver
for V4-V7 and 32V filesystem images.  The RP06 images (V7 `v7-rp06.disk`, 32V
`32v-rp06.disk`) share one partition layout: root at block 0, swap at 5000,
`/usr` at 18392 (byte offset 9416704).

    # V7 (v7-rp06.disk)
    mount.filsys -v 7  v7-rp06.disk mnt
    mount.filsys -v 7  -o offset=9416704 v7-rp06.disk mnt/usr

    # 32V (32v-rp06.disk)
    mount.filsys -v 32 32v-rp06.disk mnt
    mount.filsys -v 32 -o offset=9416704 32v-rp06.disk mnt/usr

    # single-filesystem images
    mount.filsys -v 4  v4-rk05.disk mnt        # V4 root
    mount.filsys -v 5  v5-root.disk mnt        # V5 root
    mount.filsys -v 6  v6-rk0 mnt              # V6 root
    mount.filsys -v 32 32v-root.disk mnt       # 32V root only

Mount the root first, then nest the `/usr` mount on top.
