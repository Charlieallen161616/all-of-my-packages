#!/usr/bin/env bash

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "press ctrl + C to exit"
sleep 1

exec python3 "$SCRIPT_DIR/fallfetch.py" "$@"
