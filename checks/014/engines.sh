#!/bin/zsh
# For each context, does the pattern \bU0ABCDEFGHI\b find the ID? 1 = found, 0 = missed.
emulate -L zsh
ID=U0ABCDEFGHI
typeset -a names texts
names=(space chinese japanese korean thai cyrillic e-acute underscore)
texts=("$ID done" "${ID}的訊息" "${ID}のメッセージ" "${ID}의 메시지" "${ID}ของ" "${ID}д" "${ID}é" "${ID}_export")
row() { printf '%-22s' "$1"; shift; for v in "$@"; do printf '%-11s' "$v"; done; print; }
row engine $names
py() { local out=(); for t in $texts; do out+=$(python3 -c 'import re,sys; print(1 if re.search(sys.argv[1], sys.argv[2], int(sys.argv[3])) else 0)' "\\b$ID\\b" "$t" "$1"); done; row "$2" $out; }
py 0 "python re"
py 256 "python re.ASCII"
js() { local out=(); for t in $texts; do out+=$(node -e 'const r=new RegExp(process.argv[1], process.argv[2]); console.log(r.test(process.argv[3])?1:0)' "\\b$ID\\b" "$1" "$t"); done; row "$2" $out; }
js "" "node /\\b/"
js "u" "node /\\b/u"
pl() { local out=(); for t in $texts; do out+=$(perl $1 -e '$r=shift; $t=shift; print(($t =~ /\b$r\b/) ? 1 : 0)' "$ID" "$t"); done; row "$2" $out; }
pl "" "perl (bytes)"
pl "-CA -Mutf8" "perl -CA (chars)"
gr() { local out=(); for t in $texts; do if print -r -- "$t" | env LC_ALL=$1 /usr/bin/grep -E -q "\\b$ID\\b"; then out+=1; else out+=0; fi; done; row "$2" $out; }
gr en_US.UTF-8 "/usr/bin/grep -E en_US"
gr C "/usr/bin/grep -E C"
gw() { local out=(); for t in $texts; do if print -r -- "$t" | env LC_ALL=$1 /usr/bin/grep -w -q "$ID"; then out+=1; else out+=0; fi; done; row "$2" $out; }
gw en_US.UTF-8 "/usr/bin/grep -w en_US"
