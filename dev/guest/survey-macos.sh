#!/bin/sh
# survey-macos.sh: as root in a macOS guest, print "KiB<tab>path" for what a
# frozen image could do without, one literal path to a line.  Deletes nothing.
for d in /Library/Updates /Library/Caches /System/Volumes/Preboot/Cryptexes/Incoming; do
    find "$d" -mindepth 1 -maxdepth 1 -exec du -sk {} \; 2>/dev/null
done
find /Applications -maxdepth 1 -name 'Install macOS*' -exec du -sk {} \; 2>/dev/null
for p in "/System/Volumes/Data/macOS Install Data" "/System/Volumes/Data/Previous Content" /private/var/vm/sleepimage; do
    [ ! -e "$p" ] || du -sk "$p" 2>/dev/null
done
sdks=/Library/Developer/CommandLineTools/SDKs
keep=$(cd $sdks/MacOSX.sdk && pwd -P)
for s in "$sdks"/*.sdk; do
    if [ ! -L "$s" ] && [ "$(cd "$s" && pwd -P)" != "$keep" ]; then du -sk "$s"; fi
done
echo "# sdk in use: $keep"
du -sk /Library/Developer/CommandLineTools | sed 's/^/# /'
df -k /System/Volumes/Data | tail -1 | sed 's/^/# /'
