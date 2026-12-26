# uso: bash dl.sh IDX URL [IDX URL...]
while [ $# -gt 1 ]; do f=$(printf "voz/l%03d.wav" $1); [ -s $f ] || curl -s -o $f "$2"; shift 2; done; ls voz | wc -l
