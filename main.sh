#!/usr/bin/env bash
# Главен скрипт за материалите.
#   ./main.sh            -> контролен панел в браузъра
#   ./main.sh check      -> всички проверки и преобразувания
#   ./main.sh publish    -> проверки + публикуване (commit + push)
cd "$(dirname "$0")" || exit 1
if [ ! -x .venv/bin/python ]; then
  echo "Първо стартиране: инсталирам зависимостите в .venv …"
  python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt || exit 1
fi
exec .venv/bin/python scripts/main.py "$@"
