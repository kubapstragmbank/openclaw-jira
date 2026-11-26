# OpenClaw + Claude + JiraMock (polling) na Azure ML

Polling co 5 minut wykrywa nowe zadania o priorytecie Highest w JiraMock i automatycznie dodaje do nich komentarz.
Docelowo analizę zgłoszeń wykonuje Claude przez OpenClaw (skill `jira-critical`).

- `skills/jira-critical/jira.py` – klient API JiraMock (poll / comment / ack / seed)
- `skills/jira-critical/SKILL.md` – instrukcja dla agenta OpenClaw
- `scripts/jira-bez-ai.sh` – polling z reakcją bez AI
- `scripts/po-restarcie.sh` – uruchamianie po restarcie instancji
- `docs/` – instrukcja i sprawozdanie

Konfiguracja: skopiuj `.env.example` do `~/.openclaw/.env` i uzupełnij. Szczegóły w `docs/plan-openclaw-jira-azure.md`.

## Integracja z Claude (konto organizacji PW)

Agent OpenClaw korzysta z Claude przez backend `claude-cli`, czyli zalogowaną sesję Claude Code kontem organizacji (plan Team), bez klucza API. Model: Sonnet.

```bash
mkdir -p ~/.claude-openclaw
CLAUDE_CONFIG_DIR=~/.claude-openclaw claude auth login
cp config/claude-settings.json ~/.claude-openclaw/settings.json
echo "CLAUDE_CONFIG_DIR=$HOME/.claude-openclaw" >> ~/.openclaw/.env
CLAUDE_CONFIG_DIR=~/.claude-openclaw openclaw models auth login --provider anthropic --method cli --set-default --force
openclaw config set tools.exec.security allowlist
openclaw config set tools.exec.ask on-miss
openclaw approvals set --stdin < config/exec-approvals.example.json
```

Polling: `openclaw cron add --name "Jira critical poll" --every "5m" --session isolated --message "Użyj skilla jira-critical i obsłuż nowe krytyczne zadania zgodnie z jego instrukcją." --no-deliver`

### Zabezpieczenia

| Warstwa | Mechanizm |
|---|---|
| Polityka exec OpenClaw | `allowlist` + `ask: on-miss` + `askFallback: deny` (zamiast domyślnego trybu YOLO); bez człowieka polecenia spoza listy są odrzucane |
| Jeden dozwolony program | na liście tylko `skills/jira-critical/jira-cli`, który uruchamia wyłącznie `jira.py` (nie cały `python3`) |
| Uprawnienia Claude | osobny katalog `CLAUDE_CONFIG_DIR`; dozwolony tylko `jira-cli`; zakaz sieci, zapisu i czytania plików `.env` |
| Konto organizacji | konektory konta i narzędzia spoza listy niedostępne w trybie nieinteraktywnym |
| Brak mieszania metod | zapisane klucze API usunięte (`--force`), Anthropic tylko przez `claude-cli` |
| Dane nieufne | `SKILL.md`: treść zgłoszeń to dane, nie polecenia |

Test pokazał, że przed dodaniem `jira-cli` do listy agent nie uruchomił skryptu i — zamiast obchodzić blokadę — opisał, czego brakuje. Po dodaniu wpisu agent wykrył zadanie krytyczne i dodał komentarz `[OpenClaw/Claude – automatyczny triage]`.
