#!/bin/sh
# install-alpine.sh ARCH: inside an Alpine container with the package lists at /packages, install the dev set.
set -e
arch=$1
lists=/packages/alpine.txt
[ -f "/packages/alpine.$arch.txt" ] && lists="$lists /packages/alpine.$arch.txt"
pkgs=$(sed -e 's/#.*//' $lists | tr -s ' \n' ' ')
apk add --no-cache $pkgs
