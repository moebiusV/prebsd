#!/bin/sh
# macos-update.sh NAME VERSION LABEL...: boot the dev-images macOS guest NAME,
# install the updates named by "softwareupdate -l", wait until it runs VERSION,
# and leave the result as up.qcow2 in mirror/dev/work/vm-NAME.  Then
# "DEV_DISK=/vm/up.qcow2 macos-save.sh NAME" goes on from it.
set -eu
n=$1 want=$2
shift 2
cd "$(dirname "$0")"
root=$(cd .. && pwd)
w=$root/mirror/dev/work/vm-$n c=dev-vm-$n
g() {
    docker exec -i "$c" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
        -o LogLevel=ERROR -o ConnectTimeout=20 -o BatchMode=yes -i /vm/key -p 2222 root@127.0.0.1 "$@"
}

args=
for l; do args="$args '$l'"; done
./dev-images ssh "$n" "nohup sh -c \"softwareupdate -i $args --restart --agree-to-license\" >/var/tmp/su.log 2>&1 </dev/null &" </dev/null
i=0
until [ "$(g sw_vers -productVersion </dev/null 2>/dev/null)" = "$want" ]; do
    i=$((i + 1))
    [ $i -le 180 ] || { echo "$n: still not $want" >&2; g 'tail -5 /var/tmp/su.log' </dev/null || :; exit 1; }
    [ $((i % 10)) != 0 ] || echo "$(date +%T) $n: $(g 'tail -c 200 /var/tmp/su.log' </dev/null 2>/dev/null | tr '\r' '\n' | tail -1)"
    sleep 30
done
echo "$(date +%T) $n: runs $want"
sleep 180   # the first boot after an update goes on working
g 'softwareupdate -l 2>&1 | grep Title; tail -3 /var/tmp/su.log; rm -f /var/tmp/su.log' </dev/null || :
./dev-images stop "$n" || docker rm -f "$c" >/dev/null
docker run --rm -v "$w:/vm" -v "$root/mirror:/mirror:ro" alpine:edge sh -c \
    'apk add -q qemu-img >/dev/null && qemu-img convert -c -O qcow2 -o compression_type=zstd /vm/work.qcow2 /vm/up.qcow2'
echo "$(date +%T) $n: $w/up.qcow2"
