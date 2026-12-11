#!/usr/bin/env bash
# sbom_grype.sh — X8 (fase funcional, D-008): SBOM con syft y escaneo con grype
# sobre las imágenes REALES construidas por X5-<C>. Solo imágenes existentes:
# si una imagen no está, la celda se marca "no disponible" (nunca se estima).
#
# Uso: sudo bash sbom_grype.sh <imagen1> [imagen2 ...] <dir_salida>
set -uo pipefail
[[ $# -ge 2 ]] || { echo "uso: sbom_grype.sh <imagen...> <dir_salida>"; exit 2; }
OUT="${@: -1}"; IMAGES=("${@:1:$#-1}")
mkdir -p "$OUT"
GRYPE_DB_DATE=$(grype db status 2>/dev/null | grep -i built || echo "NO_DISPONIBLE")
printf 'grype_db,%s\n' "$GRYPE_DB_DATE" > "$OUT/grype_db_status.csv"
for img in "${IMAGES[@]}"; do
  name=$(echo "$img" | tr '/:@' '___')
  if docker image inspect "$img" >/dev/null 2>&1; then
    syft "$img" -o cyclonedx-json > "$OUT/sbom_${name}.cdx.json" 2> "$OUT/sbom_${name}.syft.err"
    echo "$img,ok,$(sha256sum "$OUT/sbom_${name}.cdx.json" | cut -d' ' -f1)" >> "$OUT/sbom_index.csv"
    grype "$img" -o json > "$OUT/grype_${name}.json" 2> "$OUT/grype_${name}.err" || true
    python3 - "$OUT/grype_${name}.json" "$OUT/grype_${name}_summary.csv" "$img" <<'PY'
import csv, json, sys
src, dst, img = sys.argv[1:4]
try:
    d = json.load(open(src))
    matches = d.get("matches", [])
    sev = {}
    for m in matches:
        s = (m.get("vulnerability") or {}).get("severity") or "Unknown"
        sev[s] = sev.get(s, 0) + 1
    with open(dst, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["image", "total", **{k: 0 for k in
            ["Critical","High","Medium","Low","Unknown"]}])
        w.writerow([img, len(matches), *[sev.get(k, 0) for k in
            ["Critical","High","Medium","Low","Unknown"]]])
except Exception as e:
    open(dst, "w").write(f"{img},ERROR,{e}\n")
PY
  else
    echo "$img,NO_EXISTE," >> "$OUT/sbom_index.csv"
  fi
done
echo "SBOM/grype en $OUT"
