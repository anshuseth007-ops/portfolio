#!/bin/bash
# Convenience launcher for Viral Reel Studio

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="/Users/shona/Library/Python/3.9/bin:$PATH"

python3 "$SCRIPT_DIR/reel_engine.py" "$@"
