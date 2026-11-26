# OpenClaw + Claude + JiraMock (polling) na Azure ML

Polling co 5 minut wykrywa nowe zadania o priorytecie Highest w JiraMock i automatycznie dodaje do nich komentarz.
Docelowo analizę zgłoszeń wykonuje Claude przez OpenClaw (skill `jira-critical`).

- `skills/jira-critical/jira.py` – klient API JiraMock (poll / comment / ack / seed)
- `skills/jira-critical/SKILL.md` – instrukcja dla agenta OpenClaw
- `scripts/jira-bez-ai.sh` – polling z reakcją bez AI
- `scripts/po-restarcie.sh` – uruchamianie po restarcie instancji
- `docs/` – instrukcja i sprawozdanie

Konfiguracja: skopiuj `.env.example` do `~/.openclaw/.env` i uzupełnij. Szczegóły w `docs/plan-openclaw-jira-azure.md`.
