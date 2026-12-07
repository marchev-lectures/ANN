#!/usr/bin/env bash
# Локален преглед на сайта (адресът се отпечатва при стартиране)
#   ./preview.sh          -> както ще изглежда публично
#   ./preview.sh all      -> с всички (и още заключени) материали
cd "$(dirname "$0")" || exit 1
if [ ! -x .venv/bin/python ]; then
  echo "Първо стартиране: инсталирам зависимостите в .venv …"
  python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt || exit 1
fi
export JUPYTER_PLATFORM_DIRS=1
# нови .pptx -> редактируеми .md страници (съществуващите .md не се пипат)
.venv/bin/python scripts/pptx_to_md.py --all --quiet
[ "$1" = "all" ] && export SHOW_ALL=1
exec .venv/bin/mkdocs serve -a 127.0.0.1:8000
