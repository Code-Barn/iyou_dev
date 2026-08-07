# iyou.dev

Ecosystem Developer Portal & Diagnostic Engine — official bug/feature tracking
and diagnostics across the **11 satellite apps** of the Omni-Social Stack.

- **Slug:** `dev` · **Accent:** Cyan `#22D3EE`
- **Auth:** passwordless OIDC via `iyou_idp` (DID `sub` → `User.username`)

## Quickstart

```bash
uv sync                                    # install dependencies
cp .env.example .env                       # configure environment
uv run python manage.py migrate           # create schema
uv run python manage.py runserver 127.0.0.1:8012   # dev server (127.0.0.1 only)
```

## Verify

```bash
uv run python manage.py check   # system check
uv run ruff check .             # lint (zero violations)
uv run python manage.py test    # 13 tests, green
```

## Key Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Public HUD dashboard |
| `GET/POST` | `/report/new/` | Submit a report (OIDC session) |
| `GET` | `/report/<uuid:pk>/` | Report detail + diagnostics |
| `POST` | `/api/v1/reports/submit/` | REST ingestion for in-app diagnostic toasts |

## Docs

- [`DEV_DEVELOPER_GUIDE.md`](./DEV_DEVELOPER_GUIDE.md) — architecture, data layer, route matrix
- [`AGENT.md`](./AGENT.md) — coding conventions & 9 Uncompromising Rules
- [`TODO.md`](./TODO.md) — completed Phase 1 + future sprint backlog
