#!/bin/sh
# Run the FFmpeg patch checker in isolation with macOS-compatible tools.
set -eu
export LC_ALL=C
if [ "$#" -ne 2 ]; then
    printf 'Usage: sh check-pat.sh path/to/ffmpeg/tools/patcheck path/to/filter.patch\n' >&2
    exit 2
fi
scratch=$(mktemp -d "${TMPDIR:-$PWD}/patcheck.XXXXXXXX")
scratch=$(cd "$scratch" && pwd)
trap 'rm -rf "$scratch"' EXIT HUP INT TERM
cp "$1" "$scratch/patcheck"
cp "$2" "$scratch/input.patch"
cd "$scratch"

# BSD grep rejects empty branches in extended regular expressions.
if grep --version 2>&1 | grep -q 'GNU grep'; then
    engine='GNU grep'
elif command -v ggrep >/dev/null 2>&1; then
    ln -s "$(command -v ggrep)" grep
    engine='ggrep'
else
    # Use an explicit zero-length branch for an unescaped "|" before ")".
    # A literal escaped pipe (logical OR) must stay intact.
    perl -i -pe 's/(?<!\\)\|\)/|x{0})/g' patcheck
    engine='BSD grep with explicit empty branches'
fi

# Mac xargs accepts NUL input and lacks the GNU -d delimiter switch.
if ! xargs -d '\n' -n 1 </dev/null >/dev/null 2>&1; then
    cat > xargs <<'END'
#!/bin/sh
if [ "$#" -eq 4 ] && [ "$1" = '-d' ] && [ "$2" = '\n' ] &&
   [ "$3" = '-n' ] && [ "$4" = '1' ]; then
    tr '\n' '\000' | /usr/bin/xargs -0 -n 1
else
    exec /usr/bin/xargs "$@"
fi
END
    chmod +x xargs
fi
export PATH="$PWD:$PATH"
printf 'Mode: %s\n' "$engine"
# The checker only gives advice. Fail on tool errors even if the script succeeds.
rc=0
sh patcheck input.patch > report 2> errors || rc=$?
if [ "$rc" -ne 0 ] || [ -s errors ]; then
    cat errors >&2
    exit 1
fi
perl -pe 's/\e\[[0-9;]*[mK]//g' report
