# iyou.dev — Developer Guide

> Ecosystem Developer Portal & Diagnostic Engine

---

## 1. Architectural Identity & System Overview

| Attribute | Value |
| --- | --- |
| **Slug** | `dev` |
| **Color Accent** | Cyan `#22D3EE` |
| **Primary Domain** | `dev.iyou.me` |
| **Repository** | `iyou_dev` |

`iyou.dev` is the **official developer portal** for the Omni-Social Stack. It is the
canonical destination for tracking beta bug reports, feature requests, system
diagnostics, and protocol specifications across the **11 satellite apps**:

`idp`, `wun`, `poly`, `name`, `hive`, `ride`, `dctech`, `safe`, `talk`, `clar`, `play`

It doubles as a **diagnostic engine**: sister apps can inject pre-filled,
JSON-encoded diagnostic toasts into `POST /api/v1/reports/submit/` for automated
bug capture, alongside a human-facing HUD for triage and known-issue tracking.

---

## 2. Tech Stack & Dependencies

| Layer | Technology |
| --- | --- |
| **Language** | Python 3.12+ |
| **Framework** | Django 6.0.x |
| **Environment Manager** | `uv` |
| **Package Dependencies** | `django`, `django-environ`, `mozilla-django-oidc`, `whitenoise` |
| **Dev Dependencies** | `ruff` |
| **Storage** | SQLite (dev) / PostgreSQL schema support (prod, via `DB_ENGINE`) |

Project layout:

```
config/                      # Django project config (settings, urls, wsgi, asgi)
apps/core/                   # Portal application
  ├── models.py              # FeedbackReport data model
  ├── views.py               # HUD, create/detail views, REST ingestion API
  ├── auth.py                # MyOIDCAuthenticationBackend
  ├── forms.py               # FeedbackReportForm (+ payload normalization)
  ├── urls.py                # Route matrix
  ├── templates/core/        # Cyber-Grit templates (base + includes)
  └── tests/                 # Unit tests (views, API, OIDC)
```

---

## 3. Authentication & Security Mandates

### 3.1 Passwordless OIDC Ingress

All sessions are allocated by `iyou_idp` via strict, passwordless OpenID Connect.
There is **no password login** in this application.

- Backend: `MyOIDCAuthenticationBackend` in `apps/core/auth.py`
- The incoming `sub` claim (a root DID string, e.g. `did:key:z6Mk...`) maps
  **1:1** down to `User.username`.
- `filter_users_by_claims()` guarantees the DID-to-user link is stable; a re-login
  never duplicates a user.
- On user creation, `set_unusable_password()` is always invoked. **Passwords are
  deprecated.**

### 3.2 Cookie Namespace Isolation

Each ecosystem app owns a unique cookie namespace to prevent cross-application
session collisions under shared root domains:

```python
SESSION_COOKIE_NAME = "dev_sessionid"
CSRF_COOKIE_NAME = "dev_csrftoken"
```

### 3.3 127.0.0.1 Binding Rule

All local development bindings are locked to `127.0.0.1`. The dev server must
always be launched as:

```bash
uv run python manage.py runserver 127.0.0.1:8012
```

Never bind to `0.0.0.0` or an external interface during development.

---

## 4. Data Layer (`apps/core/models.py`)

### `FeedbackReport`

| Field | Type | Notes |
| --- | --- | --- |
| `id` | `UUIDField` (PK) | `default=uuid.uuid4`, `editable=False` |
| `reporter_did` | `CharField(255)` | `db_index=True`, root DID of the reporter |
| `app_slug` | `CharField(32)` | One of the 11 satellite app slugs |
| `title` | `CharField(255)` | Short human-readable summary |
| `description` | `TextField` | Full detail / reproduction steps |
| `severity` | `CharField(32)` | `P0_BLOCKER`, `P1_HIGH`, `P2_COSMETIC`, `FEATURE` |
| `status` | `CharField(32)` | `OPEN` (default), `TRIAGED`, `IN_PROGRESS`, `RESOLVED`, `CLOSED` |
| `diagnostic_payload` | `JSONField` | `default=dict`, `blank=True` |
| `github_issue_url` | `URLField` | `blank=True, null=True` |
| `created_at` | `DateTimeField` | `auto_now_add=True` |
| `updated_at` | `DateTimeField` | `auto_now=True` |

### Form Normalization Fix

`FeedbackReportForm` overrides `clean_diagnostic_payload()` in
`apps/core/forms.py`:

> Empty inputs (`None`, `""`, `{}`) are coerced to `{}` so the JSONField never
> violates the NOT NULL constraint. Django's `forms.JSONField` treats `{}`/`""`
> as empty values and would otherwise persist `NULL`.

---

## 5. API & Route Matrix

| Method | Path | View | Description |
| --- | --- | --- | --- |
| `GET` | `/` | `DashboardView` | Public HUD: recent reports, breakdown by app, quick submit links |
| `GET` | `/report/new/` | `ReportCreateView` | Report form (OIDC-authenticated users only) |
| `POST` | `/report/new/` | `ReportCreateView` | Create a report as the session DID |
| `GET` | `/report/<uuid:pk>/` | `ReportDetailView` | Detail view incl. diagnostic telemetry |
| `POST` | `/api/v1/reports/submit/` | `ReportSubmitApiView` | REST ingestion endpoint for in-app diagnostic toasts |

### REST Ingestion Endpoint

```
POST /api/v1/reports/submit/
Content-Type: application/json
```

```json
{
  "reporter_did": "did:key:z6Mk...",
  "app_slug": "hive",
  "title": "Feed not refreshing",
  "description": "New posts missing until hard reload.",
  "severity": "P1_HIGH",
  "diagnostic_payload": {"screen": "feed", "net": "wifi"}
}
```

- `201` → report created; body echoes `id`, `app_slug`, `title`, `severity`,
  `status`, `reporter_did`, `created_at`, and the canonical `url`.
- `400` → invalid JSON, missing required fields, or failed model validation.
- `reporter_did` is optional when a valid OIDC session is present (the session
  DID is used); required otherwise.

---

## 6. Testing & Code Quality Ledger

| Command | Purpose |
| --- | --- |
| `python manage.py test` | Run the full unit test suite |
| `ruff check .` | Lint the entire repository (line length 100) |
| `python manage.py check` | Django system check |

### Current Status

- **13 unit tests passing** across:
  - View tests (`apps/core/tests/test_views.py`) — dashboard, create flow
    (auth + validation), detail view, and OIDC user mapping
    (`sub` → `User.username`, unusable password, no duplicate linking).
  - API tests (`apps/core/tests/test_api.py`) — valid ingestion, session-DID
    override, missing-field `400`s, and malformed-JSON `400`s.
- **Zero ruff violations.**
