#!/usr/bin/env bash
# Визуален редактор на учебни програми.
#   ./edit-map.sh            -> първата програма
#   ./edit-map.sh applied    -> paths/applied.yml
cd "$(dirname "$0")" || exit 1
if [ ! -x .venv/bin/python ]; then
  echo "Първо стартиране: инсталирам зависимостите в .venv …"
  python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt || exit 1
fi
exec .venv/bin/python scripts/map_editor.py "$@"
