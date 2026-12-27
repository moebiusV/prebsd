# Guests that needed repair

What went wrong booting or installing a guest, and what fixed it.  Add to this when a guest is repaired; the fix itself belongs in `launch`,
`guests.table` or `dev/linux/`.

## OpenBSD 8.0 sparc64
- No console: without `-vga none` OpenBIOS stays on the VGA console and ignores the serial line.
- Installed kernel dies in "set-symbol-lookup": use the patched OpenBIOS (`-bios`, see mirror/dev/firmware/SOURCE) and put the unstripped
  release kernel from the install CD on the disk as /bsd (a stripped one gives "symtab unaligned").
- Firmware sometimes stops at its prompt: `launch wait` resets the machine.
- The emulated IDE controller loses interrupts ("wd0: timeout") and the guest hangs under heavy writes.  Keep build trees in memory
  (DEV_WORKFS).  Zero-filling the free space inside the guest hangs the same way (both of two tries); `zero` now fails instead of
  reporting success, and `save` then keeps the old disk.  Nothing is lost by it: zeroing a copy's free space from the host and
  compressing it again (2026-12-26) gave a file no smaller than the saved one.

## NetBSD 11.0 sparc64
- Stock firmware.  sysinst is bypassed: get the shell (Enter, Enter, x, Enter), write a Sun disklabel with a cylinder-aligned a at 0 and
  b swap, newfs -O 2, untar the sets, `installboot /dev/rwd0a bootblk` with the disk unmounted, copy /usr/mdec/ofwboot to /ofwboot.
- The serial socket takes one client: kill any typing script before typing by hand.

## NetBSD 11.0 macppc
- 256 MB only (260 MB and more panics early, NetBSD PR 59331); `-prom-env qemu_boot_hack=y` (else a trap inside Open Firmware);
  `mac99,via=pmu,graphics=off,usb=off`, `-vga none`, rtl8139.
- The CD does not autoboot: `boot cd:,\ofwboot.xcf netbsd`.
- Serial input is lost when typed fast: 0.4 s a character.
- A hand-made disklabel does not boot (OpenBIOS wants the Apple partition map): run sysinst.

## OpenBSD 8.0 macppc
- Installer: `mac99,via=pmu,graphics=off,usb=off` (via=cuda hangs at adb0), `-vga none`, patched OpenBIOS, rtl8139 (gem0 "cannot reset").
- Booting from the emulated IDE disk: ofwboot spins forever loading /bsd.  With the kernel from the CD and root on IDE the kernel panics,
  "bad dir ino ... mangled entry", on a filesystem fsck finds clean.
- Fix: ofwboot and the kernel from the install CD, the system on an LSI SCSI disk (disk type `scsi`), root `sd0a`:
  `boot cd:,ofwboot`, then `boot /8.0/macppc/bsd -a`.  `-a` cannot go on the first line: ofwboot reads it as part of the file name.
- `launch wait` reset this guest while it waited at the firmware prompt for that command; it now leaves a guest alone when its answers
  start at that prompt.
- "re0: watchdog timeout" appears during boot; the network works.

## FreeBSD 14.5 powerpc, 15.0 powerpc64
- powerpc64 (pseries): `-vga none` for a serial console.  The live system is read-only and has no DNS: install from a local disk.
- powerpc (mac99): `via=pmu`, G4 CPU; console is the framebuffer only; the ATA driver times out, so the system is on a virtio disk and
  OpenBIOS (which boots from IDE only) reads a read-only snapshot of it on IDE; loader.conf disables ata0 and ata1.

## Linux
- Debian: boot with `net.ifnames=0`, or eth0 is renamed and gets no address.
- Debian armhf: `virt,highmem=off` (the 32-bit kernel cannot reach the PCI window above 4 GB).
- Debian under qemu-user: mkinitramfs leaves out the virtio drivers; name them in /etc/initramfs-tools/modules.
- Alpine loongarch64: boot through the EDK2 firmware (`-bios`), which supplies the ACPI tables; without them no PCI bus and a panic.
- Debian sid powerpc: from debian-ports; the build needs a qemu-ppc binfmt handler; `-append ... console=ttyPZ0`.
