#!/bin/bash
set -a; source ~/.openclaw/.env; set +a
J=~/.openclaw/workspace/skills/jira-critical/jira.py
OUT=$(/usr/bin/python3 $J poll)
[ "$OUT" = "NO_NEW_ISSUES" ] && { echo "$(date -Is) brak nowych"; exit 0; }
echo "$OUT" | /usr/bin/python3 -c 'import json,sys; [print(i["key"]) for i in json.load(sys.stdin)]' |
while read KEY; do
  /usr/bin/python3 $J comment "$KEY" "[Automat] Wykryto krytyczne zgłoszenie - przekazano do analizy." \
    && /usr/bin/python3 $J ack "$KEY" && echo "$(date -Is) obsłużono $KEY"
done
