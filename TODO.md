# TODO — iyou_dev (dev.iyou.me)

Task coordination ledger for the Ecosystem Developer Portal & Diagnostic Engine.

---

## Completed (Phase 1)

- [x] Initial scaffolding via `uv init` and Django 6.0
- [x] OIDC PKCE Auth Backend and DID mapping
- [x] `FeedbackReport` model & JSONField form clean-up
- [x] Core Views & REST Ingestion API (`/api/v1/reports/submit/`)
- [x] Layer 0 (`_ecosystem_bar.html`) & Layer 1 (`_standard_header.html`) Cyber-Grit Cyan templates
- [x] 13 passing unit tests & zero ruff violations

---

## Future Sprints

- [ ] **Phase 2**: Create reusable vanilla JS snippet (`iyou_diagnostics.js`) for
      sister apps to inject pre-filled error payloads to `dev.iyou.me`.
- [ ] **Phase 3**: Add Nostr event listener for signed `#omni_beta` diagnostic
      notes (Kind 1 / Kind 30023).
- [ ] **Phase 4**: GitHub API webhook integration to auto-sync triaged reports to
      GitHub Issues.
