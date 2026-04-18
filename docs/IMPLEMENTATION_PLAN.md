# Modern Accounting Kit — Implementation Plan

**Scope:** v1.0 — 3 modules (`modern_accounting_base`, `modern_reports`, `modern_dashboard`)
**Reference:** [DESIGN.md](./DESIGN.md)
**Quality bar:** Level 2 — Portfolio-grade Showpiece
**Status:** Plan locked (2026-04-18)

---

## Philosophy

This plan is **quality-driven, not time-driven**. Each phase has an acceptance gate that must pass before the next phase starts. No phase ships until its gate is green, and no gate is skipped.

The phases are ordered by **dependency**, not by what looks fastest. The foundation is built first and built properly, because every downstream piece consumes it. Cutting corners on Phase 1 would propagate defects into Phases 2-4.

Each phase concludes with an explicit **verification checklist**. If any checklist item fails, the phase does not close — it loops back to remediation.

---

## Phase Map

```
Phase 0 — Preparation & Scaffolding
        ↓
Phase 1 — Foundation (modern_accounting_base)
        ↓
Phase 2 — Reports (modern_reports)
        ↓
Phase 3 — Dashboard (modern_dashboard)
        ↓
Phase 4 — Hardening, Documentation, Release
```

Phases 2 and 3 **can partially parallelize** once Phase 1's OWL component library and backend abstract base are stable. However, both consume Phase 1 output, so Phase 1 must close first.

---

## Phase 0 — Preparation & Scaffolding

**Goal:** establish the repository, tooling, and CI so that every subsequent line of code is linted, tested, and measured from day one.

### Epics

**E0.1 Repository bootstrap**
- Initialize Git repository and push to GitHub (public, LGPL-3).
- Create branch protection rules: PR required, CI must pass, linear history.
- Write root `README.md` with one-paragraph summary, install steps (placeholder), and "under development" notice.
- Add `LICENSE` (LGPL-3), `CHANGELOG.md`, `.gitignore` (Python + Odoo + Node conventions).

**E0.2 Repository layout**
- Create the directory tree described in [DESIGN.md §9](./DESIGN.md#9-repository-layout).
- Each module gets a stub `__manifest__.py` and `__init__.py`, marked `'installable': False` until content exists.
- Each module gets an empty `tests/` directory with a `.gitkeep`.

**E0.3 Tooling configuration**
- Configure `pyproject.toml` with `black`, `isort`, `ruff` settings.
- Configure `eslint` and `prettier` for OWL JS/XML assets.
- Add pre-commit hooks (`pre-commit` Python package) that run formatters on staged files.
- Document tool versions in `docs/getting-started.md` contributor section.

**E0.4 CI pipeline skeleton**
- Create `.github/workflows/ci.yml` that runs on push and PR.
- Job 1: lint and format check.
- Job 2: Python unit tests (empty at this stage, but the runner is wired).
- Job 3: OWL unit tests (empty at this stage).
- Job 4: E2E tests (empty at this stage).
- Job 5: coverage report upload.
- All jobs must succeed on an empty repository — this proves the pipeline is green-baseline.

**E0.5 Seed data script skeleton**
- Create `scripts/seed_demo_data.py` that can be invoked later to generate a 10k-journal-item fixture for performance testing.
- At this stage: script only creates the company, fiscal year, and chart of accounts. Journal item seeding is deferred to Phase 4.

### Phase 0 Verification Gate

- [ ] Repository pushed to GitHub and branch protection enforced.
- [ ] All three module stubs present, each with a valid but empty manifest.
- [ ] `pre-commit install` passes locally; formatters auto-correct a deliberately ugly file.
- [ ] CI green on an empty repository (all five jobs pass).
- [ ] Contributor workflow documented well enough that a new developer can clone, set up, and run tests without help.

---

## Phase 1 — Foundation (`modern_accounting_base`)

**Goal:** deliver a complete, tested foundation that downstream modules can depend on with confidence.

### Epics

**E1.1 Semantic design tokens**
- Write `static/src/scss/tokens/_semantic.scss` with the full token catalog (surface, text, accent, border, spacing, radius, shadow, motion).
- Implement the D4-Hybrid cascade fallback per [DESIGN.md §5](./DESIGN.md#5-theme-strategy-d4-hybrid).
- Write `static/src/scss/tokens/_dark.scss` with dark-mode token overrides.
- Write token catalog documentation at `docs/design-tokens.md` listing every token, its cascade chain, and its semantic meaning.
- Verify at least two host themes resolve the cascade correctly (default Odoo + one third-party theme of choice).

**E1.2 Backend shared primitives**
- Implement `modern.period.resolver` — converts period tokens to `(date_from, date_to)`, handles non-calendar fiscal years, handles comparison periods.
- Implement abstract `modern.accounting.report` base class with `_compute_values()` and `_column_schema()` hooks.
- Implement `modern.dashboard.widget` mixin for widget data providers.
- Extend `res.users` with `ma_accent_color`, `ma_dark_mode`, `ma_shortcuts_enabled`, `ma_dashboard_layout` fields.
- Unit-test every primitive with edge cases: fiscal year starting April, comparison across year boundary, empty period, invalid natural-language input.

**E1.3 Shared services (frontend)**
- Implement `ma_period` service: period resolution, natural-language parser ("last 30 days", "Q1 2026", "YTD").
- Implement `ma_preference` service: CRUD on user prefs, local cache, backend sync.
- Implement `ma_export` service: RPC orchestration for PDF and Excel (stub at this phase — real endpoints land in Phase 2).
- Implement `ma_drill` service: routes drill-down payloads to the drawer component.
- Write OWL unit tests for each service, including error paths.

**E1.4 OWL component library**

Build the 8 components listed in [DESIGN.md §6](./DESIGN.md#6-owl-component-library). Order is chosen so that later components can reuse earlier primitives:

1. `MaEmptyState` — simplest, no dependencies.
2. `MaKPICard` — consumes tokens only.
3. `MaChartWrapper` — wraps Chart.js, reads tokens for color palette.
4. `MaPeriodPicker` — consumes `ma_period` service.
5. `MaFilterBar` — includes `MaPeriodPicker` slot, manages saved-view dropdown.
6. `MaDataTable` — includes column management + `ma_preference` integration.
7. `MaDrillDrawer` — adaptive (desktop drawer / tablet drawer / mobile modal), consumes `ma_drill` service.
8. `MaWizardStepper` — orchestrates multi-step flows, used immediately by the setup wizard.

Each component ships with:
- JSDoc props contract + runtime validation.
- OWL unit tests covering render, interaction, keyboard navigation.
- Accessibility scan (axe-core) passing.
- Entry in `docs/component-api.md` with props, events, slots, and a code example.
- Entry in `static/demo/components.html` showing every variant.

**E1.5 Setup wizard**
- Implement 6-step wizard using `MaWizardStepper`: Welcome → Company → Fiscal Year → Chart of Accounts → Tax → Bank.
- Each step is skippable (except Welcome); progress is persisted across navigation.
- Provide starter Chart of Accounts templates: Generic, IFRS baseline, SAK EMKM (Indonesia), SAK ETAP (Indonesia).
- Post-install hook triggers the wizard when `res.company.fiscalyear_last_day` is null.
- E2E test: install module → wizard appears → complete all 6 steps → land on empty dashboard placeholder.

**E1.6 Security groups**
- Define `group_accounting_viewer`, `group_accounting_user`, `group_accounting_manager` in `security/groups.xml`.
- Add corresponding `ir.model.access.csv` entries for all models introduced in this phase.
- Record rules for multi-company isolation.
- Unit-test group membership and record-rule enforcement.

### Phase 1 Verification Gate

- [ ] All 8 OWL components render correctly in the demo page across the default Odoo theme and at least one third-party theme.
- [ ] Token cascade verified: changing the host theme's surface color propagates into components without code change.
- [ ] Setup wizard completes end-to-end for a fresh company with no prior configuration.
- [ ] All backend primitives have unit tests covering documented edge cases.
- [ ] Python coverage ≥ 80% for this module's code.
- [ ] OWL coverage ≥ 80% for this module's code.
- [ ] Accessibility scan (axe-core) reports zero WCAG 2.1 AA violations on the demo page and the setup wizard.
- [ ] Security model verified: a `group_accounting_viewer` user cannot create records; a `group_accounting_manager` user can complete the wizard.
- [ ] CI green on PR merge.

---

## Phase 2 — Reports (`modern_reports`)

**Goal:** deliver six interactive financial reports, each with three output modes, consuming the Phase 1 foundation.

### Epics

**E2.1 Report infrastructure**
- Subclass `modern.accounting.report` to build the shared report view shell.
- Implement the generic interactive HTML view using `MaDataTable` + `MaFilterBar` + `MaDrillDrawer`.
- Implement the generic PDF template (QWeb) with header/footer partials (company info, period, generator stamp).
- Implement the generic Excel export pipeline (`xlsxwriter`) with the three-sheet convention (Summary / Detail / Parameters).
- Integrate with `ma_export` service so every report exposes "Export PDF" and "Export Excel" actions via the same pattern.

**E2.2 Profit & Loss report**
- Model: aggregate revenue and expense accounts grouped by section (Revenue / COGS / OpEx / Other).
- Interactive view: section grouping, compare mode (period or budget), variance % with color coding.
- PDF: styled section grouping, signature line placeholder.
- Excel: three sheets per convention.
- Drill-down: click any line → `MaDrillDrawer` with journal items filtered by account + period.
- Unit tests against a fixture with hand-calculated expected totals.

**E2.3 Balance Sheet report**
- Model: aggregate asset, liability, equity accounts at a specific date.
- Interactive view: Asset / Liability / Equity grouping, dual-date compare.
- Automatic Net Income computation rolled into equity section.
- Standard three-mode output.
- Drill-down integrated.

**E2.4 Trial Balance report**
- Model: all accounts with debit and credit balances over a period.
- Interactive view: filter by journal or account type, zero-balance toggle.
- Standard three-mode output.
- Drill-down integrated.

**E2.5 General Ledger report**
- Model: per-account transaction detail.
- Interactive view: running balance column, filter by date / partner / journal, expandable per-account rows.
- Standard three-mode output.
- Drill-down integrated (drill into individual journal entry form).

**E2.6 Partner Ledger report**
- Model: per-partner transactions, outstanding per invoice.
- Interactive view: aging summary row per partner.
- Standard three-mode output.
- Drill-down into partner form or individual journal entry.

**E2.7 Aged Payable / Receivable report**
- Model: aging buckets, configurable thresholds (default 0-30 / 31-60 / 61-90 / >90).
- Interactive view: per-partner grouping, "Send Reminder" CTA per row (hook for future email/WA module).
- Standard three-mode output.
- Drill-down into invoice form.

**E2.8 Save view feature**
- User-facing: save current period + compare mode + filter + column preferences as a named view.
- Backend: store in `res.users.ma_saved_views` JSON field.
- UI: `MaFilterBar` dropdown shows personal saved views + "Save current as..." action.

**E2.9 Multi-currency and multi-company**
- Multi-currency: auto-convert to company currency via `res.currency.rate`; optional toggle to show original-currency column.
- Multi-company: respect active company from Odoo company switcher; all queries filter by active company IDs.

### Phase 2 Verification Gate

- [ ] All six reports produce correct totals against the seeded fixture, verified against a hand-calculated reference sheet.
- [ ] All six reports export PDF and Excel without error, and the exported files open correctly in Adobe Reader and Microsoft Excel / LibreOffice.
- [ ] Drill-down drawer opens in < 300ms; returning to the report preserves scroll position and filter state.
- [ ] Compare mode (period and budget) produces correct variance percentages.
- [ ] Save view round-trips: save → reload page → restore view → identical state.
- [ ] Multi-currency: an invoice in EUR on a USD-company renders correctly in USD with the corresponding rate.
- [ ] Multi-company: switching company switcher re-queries and re-renders all data.
- [ ] Performance: P&L over 10k journal items renders interactive view in < 3s; PDF export completes in < 5s.
- [ ] Python coverage ≥ 80% for this module.
- [ ] E2E tests pass: generate each report → export PDF → drill-down → close drawer → change period → verify re-render.
- [ ] CI green.

---

## Phase 3 — Dashboard (`modern_dashboard`)

**Goal:** deliver the interactive landing dashboard that pulls Phase 1 components and Phase 2 report actions together.

### Epics

**E3.1 Dashboard aggregator backend**
- Implement `dashboard_aggregator.py` with a single bundled RPC endpoint that returns **all** widget data in one round-trip.
- Aggregation queries use SQL `read_group` and raw `cr.execute` where needed for performance.
- Per-user cache keyed on `(company_ids, period, user_id)`; invalidate on journal entry post via `model.invalidate_recordset` signal.
- Unit tests cover: each widget's aggregation correctness, cache hit/miss behavior, multi-company isolation.

**E3.2 Dashboard shell**
- OWL component orchestrating the fixed grid layout.
- Top bar: `MaPeriodPicker` (from Phase 1) + company switcher + refresh button.
- Period change propagates to all widgets via shared state.
- Auto-refresh every 5 minutes (configurable in user preferences).
- Skeleton-shimmer loading state per widget.
- Empty state per widget using `MaEmptyState`.

**E3.3 KPI widgets (4 cards)**
- Revenue card: current period value, delta vs previous period, sparkline (30 days).
- Expense card: same structure, inverted color semantics (lower = green).
- Net Profit card: value + margin % second line + delta.
- Cash Balance card: value + delta vs 30 days ago.
- Click any card → navigate to corresponding report (Revenue → P&L, Cash → GL on cash account).

**E3.4 Chart widgets (3 charts)**
- Revenue Trend 12mo: line chart, two series (actual vs prior year), hover tooltips.
- Top 5 Customers: horizontal bar, click → Partner Ledger filtered to that partner.
- Expense Categories: donut chart, click slice → General Ledger filtered to that account group.
- All charts use `MaChartWrapper`, consume `--ma-*` tokens for colors.

**E3.5 List widgets (3 lists)**
- Overdue Invoices: top 5 by days-overdue descending, "Send Reminder" CTA per row.
- Upcoming Bills: top 5 by due-date ascending, "Pay Now" CTA per row.
- Recent Transactions: last 10 journal entries, click → open journal entry form.
- All lists use `MaDataTable` in compact mode.

**E3.6 Accessibility and responsive**
- Mobile breakpoint (<600px): grid collapses to single column, cards stack.
- Tablet breakpoint (600-900px): 2-column grid for KPI cards, charts stack full-width.
- Keyboard navigation: tab order follows visual reading order; focus indicators visible.
- Screen reader: each widget has a descriptive aria-label; chart widgets expose a textual summary alternative.

### Phase 3 Verification Gate

- [ ] Dashboard loads under 2 seconds on the seeded 10k-item fixture.
- [ ] Single bundled RPC call observed in browser network tab (not multiple parallel calls).
- [ ] Changing the period selector refreshes every widget without full page reload.
- [ ] KPI click-through navigates to the correct report with the correct period pre-applied.
- [ ] Chart click-through navigates to the correct report with the correct filter pre-applied.
- [ ] All CTAs ("Send Reminder", "Pay Now") route to correct actions (stub endpoints acceptable; full implementation lives in later modules).
- [ ] Mobile layout usable at 375px width.
- [ ] Accessibility scan reports zero WCAG 2.1 AA violations on the dashboard.
- [ ] Python + OWL coverage ≥ 80% for this module.
- [ ] CI green.

---

## Phase 4 — Hardening, Documentation, Release

**Goal:** take three modules that work individually to a state where they are ready for public release on apps.odoo.com.

### Epics

**E4.1 Full integration testing**
- End-to-end scenario test: install fresh Odoo → install `modern_accounting` umbrella → complete setup wizard → generate each report → export each → drill-down on each → navigate to dashboard → verify all widgets reflect seeded data → change period → verify re-render.
- Run the scenario on the default Odoo theme and on at least two third-party backend themes.
- Run the scenario on Chromium, Firefox, and WebKit.
- Run the scenario on viewport sizes: 375px, 768px, 1024px, 1440px.

**E4.2 Performance hardening**
- Full seed script: 10k journal items, 500 partners, 50 accounts, 3 fiscal years.
- Benchmark each report and the dashboard against the full seed.
- Identify and fix any target regression (dashboard < 2s, reports < 3s).
- Profile SQL queries; add indexes on hot columns if any query shows sequential scans.

**E4.3 Visual regression baseline**
- Capture baseline screenshots across target themes and viewport sizes.
- Integrate baseline into CI; any visual diff requires explicit reviewer approval.

**E4.4 Accessibility audit**
- Manual screen-reader test (VoiceOver or NVDA) on setup wizard, one representative report, and the dashboard.
- Fix any issue surfaced that axe-core missed.
- Document accessibility statement at `docs/accessibility.md`.

**E4.5 Documentation finalization**
- `README.md` — polished marketing copy, feature matrix, install instructions, 6-10 screenshots.
- `docs/getting-started.md` — 5-minute user walkthrough.
- `docs/architecture.md` — deep-dive for reviewers.
- `docs/design-tokens.md` — complete token catalog.
- `docs/component-api.md` — per-component API reference with examples.
- Record three short video walkthroughs (Install+Wizard, First Report, Dashboard Tour) and embed links in `README.md`.

**E4.6 apps.odoo.com listing preparation**
- Screenshot gallery: hero + 10-15 supporting screenshots across features.
- Banner image.
- Description copy emphasizing the four key differentiators (dashboard / drawer drill-down / setup wizard / theme-agnostic).
- Category + tags selected for discoverability.

**E4.7 Release**
- Tag `v18.0.1.0.0` on `main` (synchronized across all three modules).
- CI release workflow builds zip artifacts and publishes GitHub Release.
- Submit to apps.odoo.com via the manual step in the release workflow.
- Announce on LutfiDev channels (Threads, LinkedIn, etc.) per marketing playbook (out of scope for this document).

### Phase 4 Verification Gate

- [ ] Integration scenario passes on all three themes × three browsers × four viewport sizes.
- [ ] Performance targets met against the full 10k seed.
- [ ] Visual regression baseline captured and committed.
- [ ] Accessibility statement published.
- [ ] All documentation files complete and proofread.
- [ ] Screenshot gallery prepared.
- [ ] Release tag applied; GitHub Release published.
- [ ] apps.odoo.com listing submitted.

---

## Success Definition

v1.0 ship is complete when:

- All four phase gates closed.
- All three modules pass CI on `main`.
- Tag `v18.0.1.0.0` is present on `main`.
- apps.odoo.com listing is live (or at least submitted and pending review).

Anything less is not v1.0 — it is an earlier phase that hasn't closed yet.

---

## Out of Scope for v1.0

The following are intentionally deferred. They live in the [DESIGN.md roadmap](./DESIGN.md#16-roadmap-after-v10):

- Keyboard shortcuts, drag-drop dashboard customization, Cash Flow Statement, `MaPriceInput`, `MaAccountPicker`, multi-language beyond EN+ID, recurring entries, fiscal year closing wizard, asset module, budget module, consolidation, AI anomaly detection, custom report builder.

Any pull request introducing these before v1.0 ships will be closed as out-of-scope.
