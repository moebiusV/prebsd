#!/bin/sh
# smoke.sh: inside a dev image, compile and run a C program and print the tool versions; exit status 0 when the compile and run work.
d=$(mktemp -d) || exit 1
cd "$d" || exit 1
printf '#include <stdio.h>\nint main(void){long long a=-7,b=3;printf("hello %%lld %%lld %%d\\n",a%%b,a/b,(int)sizeof(long));return 0;}\n' > t.c
cc -o t t.c && ./t || { echo "FAIL cc"; exit 1; }
for t in "make --version" "gmake --version" "cmake --version" "git --version" "python3 --version" "clang --version" "llvm-config --version" "ld.lld --version" "ccache --version"; do
    set -- $t
    if command -v "$1" >/dev/null 2>&1; then echo "$1: $("$@" 2>&1 | head -n 1)"; else echo "$1: absent"; fi
done
cd /; rm -rf "$d"
