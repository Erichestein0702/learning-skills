#!/usr/bin/env bash
set -euo pipefail

# Install every skills/<name> into ~/.claude/skills/<name>.
# Usage: ./install.sh [--link] [--force]

MODE="copy"
FORCE=0
for arg in "$@"; do
  case "$arg" in
    --link) MODE="link" ;;
    --force) FORCE=1 ;;
    *) echo "unknown option: $arg"; exit 1 ;;
  esac
done

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${HOME}/.claude/skills"
mkdir -p "$DEST"

for src in "$ROOT"/skills/*/; do
  [ -d "$src" ] || continue
  name="$(basename "$src")"
  target="$DEST/$name"
  if [ -e "$target" ] || [ -L "$target" ]; then
    if [ "$FORCE" -ne 1 ]; then
      echo "skip $name (exists; use --force to replace)"
      continue
    fi
    rm -rf "$target"
  fi
  if [ "$MODE" = "link" ]; then
    ln -s "$src" "$target"
    echo "link $name -> $src"
  else
    cp -R "$src" "$target"
    echo "copy $name -> $target"
  fi
done

echo "done. skills installed in $DEST"
