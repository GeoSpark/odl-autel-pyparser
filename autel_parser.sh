#!/usr/bin/env bash

proj_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

source "$proj_dir/.venv/bin/activate"

python3 "$proj_dir/src/autel_parser.py" "$1" "$2"
