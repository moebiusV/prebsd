#!/bin/sh
# install-debian.sh ARCH: inside a Debian container with the package lists at /packages, install the dev set and drop the caches.
set -e
arch=$1
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
lists=/packages/debian.txt
[ -f "/packages/debian.$arch.txt" ] && lists="$lists /packages/debian.$arch.txt"
pkgs=$(sed -e 's/#.*//' $lists | tr -s ' \n' ' ')
apt-get -y -qq --no-install-recommends install $pkgs
apt-get clean
rm -rf /var/lib/apt/lists/*
