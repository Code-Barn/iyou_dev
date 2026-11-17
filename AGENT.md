# AGENT.md — IDE Agent Guide for `iyou_dev`

This file orients AI/IDE agents working inside the `iyou_dev` repository
(`dev.iyou.me`). Read it before modifying code.

---

## Repository Mission

`iyou_dev` is the ecosystem **developer portal & diagnostic engine** for the
Omni-Social Stack. It tracks beta bug reports, feature requests, and diagnostic
telemetry across **11 satellite apps** (`idp`, `wun`, `poly`, `name`, `hive`,
`ride`, `dctech`, `safe`, `talk`, `clar`, `play`).

---

## Verification Commands (run before declaring work done)

```bash
uv run python manage.py check     # Django system check
uv run ruff check .               # Lint (must be zero violations)
uv run python manage.py test      # Unit test suite (must be green)
```

Apply migrations when models change:

```bash
uv run python manage.py makemigrations
uv run python manage.py migrate
```

---

## Coding Conventions

1. **Ruff** is the single source of lint truth. Configured in `pyproject.toml`
   (`select = ["E", "F", "I", "B", "UP"]`), **line-length 100**.
2. **Strict type hints** on all new functions/methods (e.g.
   `def report(self, claims: dict) -> User:`). Return annotations required.
3. **No speculative comments.** Code should be self-documenting; comments are
   reserved for non-obvious ecosystem rationale.
4. **Migrations are first-class artifacts.** Commit generated migrations for
   every model change.
5. **Follow existing patterns.** Mirror `apps/core/` structure for new modules;
   use Django class-based views and `FormView`/`DetailView` idioms already in
   place.
6. **String-keyed choices live in `models.py`** (`APP_CHOICES`, `SEVERITY_CHOICES`,
   `STATUS_CHOICES`) — never duplicate them in views/templates.

---

## Test-Driven Development Mandate

> **No bug fix ships without a reproducing test case.**

- Write (or extend) a failing test in `apps/core/tests/` that reproduces the bug
  before applying the fix.
- Confirm the test fails against the buggy code, then passes after the fix.
- API behavior is covered in `test_api.py`; view/forms/OIDC behavior in
  `test_views.py`.
- Full suite must remain green: `python manage.py test` (13 tests at Phase 1).

---

## The 9 Uncompromising Rules of Ecosystem Integration

| # | Rule | Enforcement |
| --- | --- | --- |
| 1 | **127.0.0.1 Binding** — every local binding is locked to `127.0.0.1`; never bind `0.0.0.0`/external interfaces during dev. | `runserver 127.0.0.1:8012` only; reject binds to other hosts in review. |
| 2 | **Passwordless OIDC** — all sessions come from `iyou_idp`; no password forms, no password authentication paths. | `AUTHENTICATION_BACKENDS` order; auth.py backend only. |
| 3 | **DID 1:1 Mapping** — the `sub` claim (root DID) maps 1:1 to `User.username`; re-login must never duplicate users. | `filter_users_by_claims` in `apps/core/auth.py`. |
| 4 | **Passwords Deprecated** — `set_unusable_password()` on every user creation; never store or emit credentials. | `MyOIDCAuthenticationBackend.create_user`. |
| 5 | **Unique Cookie Isolation** — per-app session/CSRF cookie namespaces; `dev_sessionid` / `dev_csrftoken` must never collide with sister apps. | `config/settings.py`. |
| 6 | **Single-Tab Navigation** — no popups/window.open multi-tab flows; all ecosystem navigation stays within the current tab. | Review templates/JS for `target="_blank"` abuses. |
| 7 | **Localized Subdomain Routing** — route by localized subdomains (`dev.iyou.me`, …); never hard-code absolute cross-app URLs. | `ALLOWED_HOSTS` includes `.iyou.me`; keep routes relative where possible. |
| 8 | **No Secrets in Code** — keys/DIDs/tokens live in `.env` (see `.env.example`), never committed. | `.env` git-ignored; settings read via `django-environ`. |
| 9 | **Test-Gated Delivery** — no code lands without a reproducing/covering test; suite must pass before pause. | `python manage.py test` green + zero ruff violations. |

If a change conflicts with any rule above, stop and surface the conflict to a
maintainer instead of working around it.

---

## Project Map

```
config/settings.py          # Django config; cookie isolation, OIDC defaults, env parsing
config/urls.py              # Mounts apps.core + oidc + admin
apps/core/models.py         # FeedbackReport (UUID PK) + choice constants
apps/core/auth.py           # MyOIDCAuthenticationBackend (DID <-> username)
apps/core/forms.py          # FeedbackReportForm + JSON payload normalization
apps/core/views.py          # Dashboard, ReportCreate/Detail, ReportSubmitApi
apps/core/urls.py           # Route matrix (see DEV_DEVELOPER_GUIDE.md §5)
apps/core/templates/core/   # Cyber-Grit cyan templates (base + Layer 0/1 includes)
apps/core/tests/            # test_views.py, test_api.py
```

## MANDATORY EXECUTION INVARIANT: AUTO-COMMIT ON PASSING VERIFICATION
1. **Asking to Commit Is a HARD FAILURE:** NEVER — under any circumstance — end a task with "Would you like me to commit?", "Should I commit?", "Ready to commit?", or any equivalent question. Treat the commit question itself as a violation that will not be accepted.
2. **Commit Immediately — No Exceptions:** The moment your task is complete, stage it (`git add <files>`) and commit it (`git commit`) in the task's repository. Do not wait for approval, do not stop to ask, and do not leave the working tree dirty "for inspection". There is no "want me to commit?" step.
3. **Conventional Commit Message:** Use conventional semantics (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`) describing the exact change. Where the repo's own local convention differs, match it.
4. **Final Status Output:** Every final build/code report MUST end with the outputs of:
   - `git log -n 1 --oneline`
   - `git status --short`
5. **No Question-Containing Final Lines:** Any report whose final line is a question ("Want me to...", "Should I...", "Do you want...") is a failed handoff. Never end on an open-ended commit prompt.

## CANONICAL COPY & TEMPLATE SSOT (FEDERATION POINTER)
1. **Read the canonical roster:** `docs/ecosystem_shared/ECOSYSTEM_CANONICAL_ROSTER.md` (generated from `omni_social/scripts/generate_templates.py`) is the sole source of truth for app names, URLs, colors, statuses, uppercase `descriptor` taglines, and `mission` subtitles. Never guess or paraphrase canonical app copy.
2. **Never drift canonical copy locally:** Do not alter any `descriptor` or `mission` string without an explicit word-for-word instruction from the user.
3. **Never hand-edit generated templates:** `_ecosystem_bar.html`, `_standard_header.html`, `_footer.html`, `_persona_enclave.html`, and `_tailwind_safe_init.html` are generated artifacts. Apply approved changes centrally in `omni_social`: edit `ECOSYSTEM_CATALOG`, run `.venv/bin/python scripts/regenerate_all.py`, then `.venv/bin/python scripts/sync_ecosystem_specs.py`.
