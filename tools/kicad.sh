#!/usr/bin/env bash
# Run a command in the official KiCad 9 container, from the repo root.
#   tools/kicad.sh kicad-cli version
# With KiCad 9 installed locally, set KICAD_LOCAL=1 to run the command directly.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
[[ -n "${KICAD_LOCAL:-}" ]] && exec "$@"
# The image starts without library tables, so ERC and DRC can't find KiCad's own libraries without this.
setup='mkdir -p "$HOME/.config/kicad/9.0" && cp /usr/share/kicad/template/{sym,fp}-lib-table "$HOME/.config/kicad/9.0/" && exec "$@"'
exec docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp/kicad-home -v "$root:$root" -w "$root" \
  "${KICAD_IMAGE:-kicad/kicad:9.0.9}" bash -c "$setup" bash "$@"
