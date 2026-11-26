#!/bin/bash
# Uruchom po każdym starcie instancji (terminal w ml.azure.com): ~/po-restarcie.sh

# 1. Klucz SSH z Maca
if [ -s ~/mac_key.pub ]; then
  grep -qxF "$(cat ~/mac_key.pub)" ~/.ssh/authorized_keys || cat ~/mac_key.pub >> ~/.ssh/authorized_keys
  chmod 700 ~/.ssh; chmod 600 ~/.ssh/authorized_keys
  echo "[OK] Klucz z Maca jest w authorized_keys"
else
  echo "[!!] Brak ~/mac_key.pub - dopisz klucz ręcznie"
fi

# 2. Systemowy Node i OpenClaw w PATH (z pominięciem condy)
export PATH="$HOME/.npm-global/bin:$HOME/bin-node:$PATH"
echo "[OK] node: $(node -v)  openclaw: $(openclaw --version 2>/dev/null || echo BRAK)"

# 3. Gateway OpenClaw
if openclaw gateway status 2>/dev/null | grep -qi running; then
  echo "[OK] Gateway już działa"
else
  tmux kill-session -t gateway 2>/dev/null
  tmux new -d -s gateway "export PATH=$PATH; set -a; source ~/.openclaw/.env; set +a; openclaw gateway"
  sleep 8
  echo "[OK] Gateway uruchomiony w tmux (podgląd: tmux attach -t gateway, wyjście: Ctrl+B, D)"
fi

# 4. Zadania cron
openclaw cron list 2>/dev/null || echo "[!!] Nie udało się pobrać listy cron - sprawdź: tmux attach -t gateway"

echo
echo "Gotowe. Na Macu: ssh openclaw  (jeśli nie działa, sprawdź publiczne IP w ml.azure.com)"

# 5. Polling Jira bez AI (co 5 min)
if tmux has-session -t polling 2>/dev/null; then
  echo "[OK] Polling już działa"
else
  tmux new -d -s polling 'while true; do ~/jira-bez-ai.sh >> ~/jira-poll.log 2>&1; sleep 300; done'
  echo "[OK] Polling uruchomiony (log: tail -f ~/jira-poll.log)"
fi
