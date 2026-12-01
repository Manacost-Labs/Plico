#!/usr/bin/env bash
# Encode every image of a corpus with each variant using the installed cwebp/avifenc, then
# decode to PNG for scoring.   Usage: bench/encode.sh <corpus-dir> [out-dir]
# Edit WEBP/AVIF below to compare settings; existing outputs are reused.
set -euo pipefail
corpus=${1:?corpus directory with .jpg/.png files}
out=${2:-$(dirname "$0")/out}
mkdir -p "$out"
declare -A WEBP=(
	[webp_q88_photo]="-q 88"
	[webp_q90_graphic]="-q 90"
)
declare -A AVIF=(
	[avif_q24_photo]="--min 24 --max 24"
	[avif_q18_graphic]="--min 18 --max 18 -y 444"
)
for src in "$corpus"/*.jpg "$corpus"/*.jpeg "$corpus"/*.png; do
	[[ -f $src ]] || continue
	base=$(basename "${src%.*}")
	for v in "${!WEBP[@]}"; do
		dst=$out/$base.$v.webp
		[[ -s $dst ]] && continue
		# shellcheck disable=SC2086 # variant flags are word lists
		nice -n 15 cwebp -quiet -mt -m 6 ${WEBP[$v]} -sharp_yuv -metadata icc "$src" -o "$dst" && dwebp "$dst" -o "$dst.png" >/dev/null 2>&1
	done
	for v in "${!AVIF[@]}"; do
		dst=$out/$base.$v.avif
		[[ -s $dst ]] && continue
		# shellcheck disable=SC2086
		nice -n 15 avifenc --jobs 2 --speed 4 ${AVIF[$v]} --ignore-exif --ignore-xmp -- "$src" "$dst" >/dev/null 2>&1 && avifdec "$dst" "$dst.png" >/dev/null 2>&1
	done
done
echo "encoded into $out"
