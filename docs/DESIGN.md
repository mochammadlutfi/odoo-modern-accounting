# Modern Accounting Kit — Design Document

**Repo:** `modern_accounting/`
**Target:** Odoo 18.0 Community Edition
**License:** LGPL-3
**Author:** LutfiDev
**Status:** Design locked (2026-04-18)
**Supersedes sections of:** PRD-21-Modern-Accounting-Kit.md (scope + architecture)

---

## 1. Purpose & Scope

Modern Accounting Kit is a **modular suite of free, open-source modules** that modernize accounting capability in Odoo 18 Community Edition. It targets the gap left between the default Community `account` module and the Enterprise-only features (Financial Reports, Dashboard, Asset Management, etc.), while differentiating from incumbent free alternatives (Cybrosys Full Accounting Kit, Odoo Mates Accounting Community) on **UX depth, not feature quantity**.

**Strategic role within LutfiDev portfolio:**

1. Portfolio anchor — demonstrate architecture, design-system, and testing discipline across 20+ planned modules.
2. Audience builder — FREE + high-quality experience drives downloads and apps.odoo.com listing visibility.
3. Upsell funnel — footer banners route satisfied users toward paid Indonesia-localization modules (PPh 21 TER, Coretax H2H, Branch Accounting, etc.).
4. Foundation reuse — the shared component library and services are designed to be reused by future paid modules, giving a permanent infrastructure payoff from the one-time investment.

**Non-goals:**

- Feature-parity with Odoo Enterprise Accounting (we are complementary, not replacement).
- Industry-specific verticals (retail, healthcare, manufacturing) — those live in separate localization modules.
- Multi-language beyond English + Bahasa Indonesia in v1.0.

---

## 2. Quality Bar

Design delivers **Level 2 — Portfolio-grade Showpiece**:

- Feature-equivalent with Cybrosys / Odoo Mates on core reports and primitives.
- UX layer beyond incumbents: interactive drill-down, setup wizard onboarding, theme-aware styling, responsive mobile, accessibility (WCAG 2.1 AA).
- Engineering discipline: 80%+ test coverage across 6 test layers (unit, OWL unit, integration, E2E, visual regression, accessibility, performance).
- Reusable foundation: the component library and services are engineered to be lifted into every future LutfiDev module, guaranteeing a consistent brand signature across the portfolio.

Explicitly NOT Level 3 (industry-defining): Level 3 features (custom report builder, AI anomaly detection, white-label theming) are deferred to v2.0+ after real-world feedback from v1.0.

---

## 3. Differentiation Strategy

| Dimension | Cybrosys / Odoo Mates | Modern Accounting Kit |
|---|---|---|
| Dashboard | None (reports only) | Interactive dashboard with KPI + charts + drill-through |
| Drill-down | Page navigation (full reload) | Adaptive slide-in drawer (desktop) / bottom drawer (tablet) / full-screen modal (mobile) |
| Onboarding | None | 6-step setup wizard (welcome → company → fiscal year → CoA → tax → bank) |
| Theme adaptation | Hardcoded colors, visual clash with custom themes | D4-Hybrid theme-agnostic: semantic tokens inherit from active theme |
| Dark mode | None | Automatic, respects host theme + OS preference |
| Responsive design | Poor mobile usability | Mobile-first with explicit breakpoints |
| Accessibility | Minimal | WCAG 2.1 AA automated scan in CI |
| Component architecture | Inline SCSS + ad-hoc JS | Reusable OWL component library with documented API |
| Testing | Minimal | 6-layer test matrix with coverage enforcement |

**Moat is structural, not cosmetic**: the component library and design-token system create an expanding UX advantage as it gets reused across more modules, rather than a point-in-time visual preference that ages with trends.

---

## 4. Suite Composition — v1.0

The repository ships three installable modules. The umbrella module depends on the two feature modules, so installing the umbrella brings both.

```
modern_accounting (repo root)
├── modern_accounting_base    — Foundation (no user-facing feature standalone)
├── modern_reports             — 6 interactive financial reports
└── modern_dashboard           — Landing overview dashboard
```

### 4.1 `modern_accounting_base`

**Role:** Foundation layer. Provides shared design tokens, OWL component library, services, setup wizard, and user preference model. Depended on by every other module in the suite and by future paid LutfiDev modules.

**Responsibilities:**

- Declare semantic design tokens (`--ma-*` CSS custom properties) with D4-Hybrid cascade.
- Publish the OWL component library (8 components) consumed by sibling modules.
- Expose shared services (`ma_period`, `ma_preference`, `ma_export`, `ma_drill`).
- Deliver the 6-step first-run setup wizard.
- Extend `res.users` with user preference fields.
- Provide the abstract base class `modern.accounting.report` that feature modules subclass.

**Out of scope for this module:**

- Any end-user report, dashboard widget, or form — those live in sibling modules.
- External dependencies (e.g. `xlsxwriter`) — declared only by modules that need them.

### 4.2 `modern_reports`

**Role:** Interactive financial reports with multi-mode output.

**Reports delivered (v1.0):**

| Report | Distinct v1.0 feature |
|---|---|
| Profit & Loss | Period compare (prev period / budget / none), variance % with color coding, section grouping (Revenue / COGS / OpEx / Other) |
| Balance Sheet | Dual-date compare, Asset / Liability / Equity grouping, automatic Net Income roll into equity |
| Trial Balance | All accounts with debit/credit balance, journal/type filter, zero-balance toggle |
| General Ledger | Per-account transaction detail, running balance column, filter date/partner/journal, expandable per-account |
| Partner Ledger | Per-partner transactions, outstanding balance per invoice, aging summary row |
| Aged Payable / Receivable | Configurable aging buckets (default 0-30/31-60/61-90/>90), per-partner grouping, "Send Reminder" CTA per row |

**Output modes:** Interactive HTML (primary), PDF (via QWeb), Excel (via `xlsxwriter`).

**Cross-cutting features:** period picker, compare mode (period or budget), save view, drill-down via `MaDrillDrawer`, multi-currency aware, multi-company aware.

**Out of scope (deferred to v1.1+):** Tax Report (goes into a locale-specific module), Cash Flow Statement, Journal Audit Report, multi-company consolidation.

### 4.3 `modern_dashboard`

**Role:** Landing overview. Default route when user opens the Accounting menu.

**Layout (fixed grid in v1.0):**

- Top: period + company switcher + refresh control.
- Row 1: 4 KPI cards (Revenue, Expense, Profit, Cash) with delta vs previous period and sparkline.
- Row 2: 2 charts side-by-side (Revenue Trend 12mo, Top Customers) + 1 chart full-width (Expense Categories).
- Row 3: 3 lists (Overdue Invoices, Upcoming Bills, Recent Transactions).

**Performance target:** Initial load < 2s for 10k journal items, widget refresh < 500ms.

**Out of scope (deferred to v1.1+):** drag-drop widget arrangement, user-pickable widget library, budget vs actual widget, cash flow forecast widget.

### 4.4 Public API Surface

The suite is engineered as a platform. `modern_accounting_base` exposes a stable contract consumed by `modern_reports`, `modern_dashboard`, and future downstream modules (including paid LutfiDev modules). This section defines what is considered **public** (subject to semantic-versioning guarantees) versus **internal** (may change without notice).

#### Public API — Stability guaranteed under SemVer

**Python models (importable and extendable):**

- `modern.accounting.report` — abstract base class; subclass to create new reports.
- `modern.dashboard.widget` — mixin; inherit to provide widget data.
- `modern.period.resolver` — utility; callable via `env['modern.period.resolver'].resolve(token, ref_date=None)`.
- `res.users` extension fields: `ma_accent_color`, `ma_dark_mode`, `ma_shortcuts_enabled`, `ma_dashboard_layout`, `ma_saved_view_ids`.

**Frontend services (via `useService()`):**

- `ma_period` — period resolution and natural-language parsing.
- `ma_preference` — user preference CRUD with cache.
- `ma_export` — PDF and Excel export orchestration.
- `ma_drill` — drill-down routing and drawer orchestration.

**OWL components (via `<MaComponent ... />`):**

- All 8 components listed in §6: `MaPeriodPicker`, `MaFilterBar`, `MaKPICard`, `MaChartWrapper`, `MaDataTable`, `MaDrillDrawer`, `MaWizardStepper`, `MaEmptyState`.

**Design tokens (CSS custom properties):**

- All `--ma-*` tokens catalogued in `docs/design-tokens.md`.

**QWeb templates (extendable via `t-call`):**

- `modern_accounting_base.report_header` — standard report header (company, period, user).
- `modern_accounting_base.report_footer` — standard report footer (generated stamp, page number).
- `modern_accounting_base.report_layout` — wraps a report body with header + footer.

**Security groups:**

- `group_accounting_viewer`, `group_accounting_user`, `group_accounting_manager`.

#### Internal API — No stability guarantee

The following are implementation details. Downstream modules MUST NOT rely on them:

- Any Python method, field, or helper prefixed with `_ma_` or `_private_`.
- SCSS mixins and functions in `static/src/scss/_mixins.scss`.
- Component internal state (OWL `state`, `useRef` values).
- Internal utility modules under `static/src/utils/` unless documented in `docs/component-api.md`.
- Raw SQL strings used by the dashboard aggregator.
- Undocumented QWeb templates (anything not listed above).

#### Stability Contract (SemVer mapping to Odoo versioning `18.0.MAJOR.MINOR.PATCH`)

| Bump | Versioning example | What is allowed |
|---|---|---|
| **PATCH** | `18.0.1.0.0` → `18.0.1.0.1` | Bug fixes only. No API change. No new fields, methods, components, or tokens. |
| **MINOR** | `18.0.1.0.5` → `18.0.1.1.0` | Additive changes only. New fields, new methods, new components, new tokens. Existing public API unchanged. |
| **MAJOR** | `18.0.1.5.2` → `18.0.2.0.0` | Breaking changes permitted (field removals, method signature changes, renamed components). Migration guide required in `CHANGELOG.md`. |

**Deprecation policy:** any public API marked for removal must be deprecated in one MINOR release (with runtime warning + log) before being removed in the next MAJOR. No silent breaks.

**Consumer obligations:** downstream modules that depend on this module MUST pin at least the MAJOR version (`modern_accounting_base >= 18.0.1.0.0, < 18.0.2.0.0`) in their `__manifest__.py` dependencies.

---

## 5. Theme Strategy — D4-Hybrid

The suite is **theme-agnostic by design**. It defines semantic tokens whose values cascade through three fallback layers:

```scss
--ma-surface:   var(--theme-surface-override,
                var(--o-view-background-color,
                #ffffff));

--ma-text:      var(--theme-text-override,
                var(--o-main-text-color,
                #374151));

--ma-accent:    var(--ma-user-accent,
                var(--o-brand-primary,
                #3b82f6));
```

**Cascade order:**

1. Active host theme variable (whatever theme the user has installed — any custom backend theme, Muk Backend, or similar).
2. Odoo native CSS variable (Odoo 18 exposes a subset).
3. Hardcoded sensible default.

**Token categories:** surface, text, accent, border, spacing, radius, shadow, motion.

**Dark mode:** activated by `prefers-color-scheme: dark` OR `html[data-theme="dark"]` on the root element. When the host theme provides its own dark mode, Modern Accounting Kit blends automatically. When it does not, built-in dark tokens activate.

**User-facing configuration:** a single "Accent color" setting in user preferences. All other theming is inherited.

**Namespace:** every custom token uses the `--ma-*` prefix to prevent collision with any host-theme variable namespace.

**Marketing consequence:** the apps.odoo.com listing can truthfully advertise **"Works with any Odoo 18 backend theme"** as a concrete, testable selling point — verified in CI across the default Odoo theme and at least two popular third-party themes.

---

## 6. OWL Component Library

All components live in `modern_accounting_base/static/src/components/` and are consumed by sibling modules.

| Component | Purpose |
|---|---|
| `MaPeriodPicker` | Preset chips (Today / This Week / This Month / QTD / YTD / Custom) + custom range + natural-language parser ("last 30 days", "Q1 2026") |
| `MaFilterBar` | Search input + filter chips + saved-view dropdown |
| `MaKPICard` | Headline value + delta indicator + optional sparkline slot |
| `MaChartWrapper` | Chart.js wrapper with theme-aware colors, responsive container, empty-state handling |
| `MaDataTable` | List view with pin/hide/reorder columns, per-user preference persistence, compact-mode variant |
| `MaDrillDrawer` | Adaptive drill-down container: side drawer on desktop, bottom drawer on tablet, full-screen modal on mobile. Keyboard trap, Esc to close. |
| `MaWizardStepper` | Multi-step wizard shell with progress indicator, per-step validation, resumable state |
| `MaEmptyState` | Empty-data placeholder with illustration slot and CTA slot |

**Conventions:**

- Each component: one folder containing `.js`, `.xml`, `.scss`, `.test.js`.
- Naming: PascalCase `Ma{Name}`. CSS class `.ma-{name}` prefix.
- Props contract documented in JSDoc + validated at runtime via `@odoo/owl` props schema.
- Zero hardcoded colors; always consume `--ma-*` tokens.
- ARIA roles required; keyboard navigation must work without mouse.
- A demo page (`modern_accounting_base/static/demo/components.html`) renders every component with its variants for visual QA.

### 6.1 Component API Reference

Each component declares props via `@odoo/owl` props schema and is validated at runtime. Events are dispatched via standard OWL `env.bus.trigger` and `props.on*` callbacks. Slots use OWL's `<t t-slot>` convention.

> **Note:** the examples below use XML template syntax as consumed in Odoo views / OWL templates. Full rendered examples live in the component demo page at `static/demo/components.html`.

#### `MaEmptyState`

Placeholder shown when a widget or report has no data.

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| `title` | string | ✓ | — | Primary message (e.g. "No journal entries yet") |
| `description` | string |  | `""` | Secondary explanation |
| `icon` | string |  | `"fa-inbox"` | FontAwesome icon class |

**Slots:** `illustration`, `cta`.

**Events:** none.

```xml
<MaEmptyState title="No overdue invoices" description="All invoices paid on time">
    <t t-set-slot="cta">
        <button class="btn btn-primary">Create invoice</button>
    </t>
</MaEmptyState>
```

#### `MaKPICard`

Displays a single headline metric with optional delta indicator and sparkline.

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| `label` | string | ✓ | — | Metric name (e.g. "Revenue") |
| `value` | string \| number | ✓ | — | Formatted value for display |
| `delta` | number |  | `null` | Percentage change vs comparison period |
| `deltaDirection` | `"up" \| "down" \| "neutral"` |  | auto | Visual direction; auto-computed from `delta` when omitted |
| `deltaInverted` | boolean |  | `false` | When `true`, a lower value is "good" (green). Use for expense cards. |
| `sparkline` | number[] |  | `[]` | Array of values for the mini trend chart |
| `onClick` | function |  | `null` | Click handler (makes card interactive) |

**Slots:** `icon`, `secondary-line` (e.g. margin % below profit value).

**Events:** `click` — emitted when card is clicked and `onClick` is set.

#### `MaChartWrapper`

Thin wrapper around Chart.js that reads `--ma-*` tokens for palette and handles responsiveness.

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| `type` | `"line" \| "bar" \| "horizontalBar" \| "doughnut" \| "pie"` | ✓ | — | Chart type |
| `data` | Chart.js data object | ✓ | — | Series and labels (Chart.js convention) |
| `options` | Chart.js options object |  | `{}` | Overrides for default options; tokens already wired |
| `height` | number (px) |  | `240` | Fixed height; `null` = responsive to container |
| `ariaLabel` | string | ✓ | — | Required for accessibility; describes the chart content |

**Slots:** `legend` (custom legend instead of Chart.js default).

**Events:** `segment-click` — payload `{ label, value, datasetIndex, index }`.

#### `MaPeriodPicker`

Period selector with presets, custom range, and natural-language parser.

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| `value` | `{ token: string, from: Date, to: Date }` | ✓ | — | Current period |
| `presets` | string[] |  | `["today", "this_week", "this_month", "qtd", "ytd", "custom"]` | Preset chips shown |
| `fiscalYearAware` | boolean |  | `true` | When true, "QTD" / "YTD" follow company fiscal year |
| `disabled` | boolean |  | `false` | — |

**Slots:** none.

**Events:** `change` — payload `{ token, from, to }`.

**Service dependency:** `ma_period`.

#### `MaFilterBar`

Search + filter chips + saved-view dropdown container for list-style views.

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| `searchPlaceholder` | string |  | `"Search..."` | Input placeholder |
| `filters` | `{ key, label, options }[]` |  | `[]` | Chip definitions |
| `savedViews` | `{ id, name, payload }[]` |  | `[]` | User's saved views (from `ma_preference`) |
| `activeSavedViewId` | number |  | `null` | Currently selected saved view |
| `disabled` | boolean |  | `false` | — |

**Slots:** `extra-actions` (buttons right of the search input).

**Events:**
- `search-change` — payload `{ query }`.
- `filter-change` — payload `{ filters }`.
- `saved-view-select` — payload `{ savedViewId }`.
- `saved-view-save` — payload `{ name, payload }`.

**Service dependency:** `ma_preference`.

#### `MaDataTable`

List view with column management and preference persistence.

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| `columns` | `{ key, label, type, width?, pinned?, hidden? }[]` | ✓ | — | Column definitions |
| `rows` | object[] | ✓ | — | Row data keyed by column `key` |
| `loading` | boolean |  | `false` | Shows skeleton-shimmer |
| `compact` | boolean |  | `false` | Dense-mode for dashboard lists |
| `preferenceKey` | string |  | `null` | When set, column customization persists via `ma_preference` |
| `onRowClick` | function |  | `null` | Row click handler |

**Slots:** `empty-state` (rendered when `rows.length === 0`; defaults to `MaEmptyState`).

**Events:**
- `row-click` — payload `{ row, index }`.
- `column-change` — payload `{ columns }` (user reordered / hid / pinned).

**Service dependency:** `ma_preference` (when `preferenceKey` is set).

#### `MaDrillDrawer`

Adaptive drill-down container. Implementation branches by viewport:

- Desktop (≥ 900px): side drawer, slides in from the right, 400px width.
- Tablet (600–900px): bottom drawer, slides up from the bottom, 60vh height.
- Mobile (< 600px): full-screen modal.

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| `open` | boolean | ✓ | — | Controls open state |
| `title` | string | ✓ | — | Header title |
| `subtitle` | string |  | `""` | Secondary header line |
| `onClose` | function | ✓ | — | Called when Esc, close button, or outside click |

**Slots:** default slot = drawer body; `footer-actions` = button strip at bottom.

**Events:** `close` — emitted on any dismissal.

**Accessibility:** focus trapped inside drawer while open; restores focus to trigger element on close; `role="dialog"`, `aria-modal="true"`.

**Service dependency:** `ma_drill` (consumes it; not required if the consumer wires `open`/`onClose` manually).

#### `MaWizardStepper`

Multi-step wizard container with progress indicator and resumable state.

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| `steps` | `{ key, label, description?, optional? }[]` | ✓ | — | Step definitions |
| `activeStepKey` | string | ✓ | — | Current step key |
| `canProceed` | boolean |  | `true` | Whether Next button is enabled |
| `canGoBack` | boolean |  | `true` | Whether Back button is enabled |

**Slots:** one named slot per step key (e.g. `<t t-set-slot="welcome">…</t>`); `summary` (optional final step).

**Events:**
- `next` — emitted when user clicks Next; parent validates and calls `activeStepKey = nextKey`.
- `back` — emitted when user clicks Back.
- `complete` — emitted when user clicks Finish on the last step.
- `skip` — emitted when user skips an `optional` step.

---

## 7. Shared Services

Registered via `@web/core/registry` and injected into components via `useService()`.

| Service | Responsibility |
|---|---|
| `ma_period` | Resolve period strings and ranges; parse natural language; fiscal-year-aware calculations |
| `ma_preference` | CRUD on user preferences (accent color, dark mode choice, dashboard layout JSON, saved views) with cache and backend sync |
| `ma_export` | Orchestrate PDF (QWeb) and Excel (`xlsxwriter`) export via backend RPC; return a downloadable artifact |
| `ma_drill` | Route drill-down requests: look up target model, build domain, open `MaDrillDrawer` with the correct payload |

### 7.1 Service Contracts

All services are registered in `modern_accounting_base/static/src/services/` and follow the Odoo service convention (registered via `registry.category('services').add(...)` and consumed via `useService(name)`).

Type notation below uses TypeScript-like pseudo-syntax for clarity. Runtime is plain JavaScript with JSDoc annotations.

#### `ma_period`

Resolves period tokens and parses natural-language period strings.

```typescript
interface PeriodRange {
    token: string;           // canonical form, e.g. "this_month"
    from: Date;              // inclusive
    to: Date;                // inclusive
    fiscalYearAware: boolean;
}

interface MaPeriodService {
    // Resolve a token to a concrete range, anchored to refDate (default: today).
    resolve(token: string, refDate?: Date): PeriodRange;

    // Parse a natural-language string into a token or a direct range.
    // Returns null when parsing fails (consumer shows error to user).
    parseNaturalLanguage(input: string): PeriodRange | null;

    // Compute the comparison range for "previous period".
    previousOf(range: PeriodRange): PeriodRange;

    // Compute the fiscal-year-to-date for a reference date.
    fiscalYearToDate(refDate?: Date): PeriodRange;

    // List supported preset tokens (for UI rendering).
    presets(): { token: string; label: string }[];
}
```

**Supported tokens (v1.0):** `today`, `yesterday`, `this_week`, `last_week`, `this_month`, `last_month`, `qtd`, `last_quarter`, `ytd`, `last_year`, `custom`.

**Supported natural-language phrases (v1.0):** `"last N days"`, `"last N months"`, `"Q1 2026"`, `"Q2 YYYY"`, `"FY2026"`. Advanced parser (e.g. `"last quarter where revenue > 1M"`) deferred to v1.2.

**Error behavior:** `resolve()` throws on invalid token; `parseNaturalLanguage()` returns `null` on failure.

**Caching:** resolver results cached per `(token, refDate.toDateString())` key within a session to avoid recomputation; cache busted on company fiscal-year config change.

#### `ma_preference`

User preference CRUD with optimistic local cache and backend sync.

```typescript
interface MaPreferenceService {
    // Read a preference value; returns default if not set.
    get<T>(key: string, defaultValue: T): Promise<T>;

    // Write a preference value; syncs to backend.
    set<T>(key: string, value: T): Promise<void>;

    // Saved-view specific helpers.
    listSavedViews(reportKey: string): Promise<SavedView[]>;
    saveView(reportKey: string, name: string, payload: object): Promise<SavedView>;
    deleteView(id: number): Promise<void>;

    // Dashboard layout helpers (reserved for v1.1 drag-drop).
    getDashboardLayout(): Promise<DashboardLayout>;
    setDashboardLayout(layout: DashboardLayout): Promise<void>;
}

interface SavedView {
    id: number;
    reportKey: string;   // e.g. "profit_loss"
    name: string;
    payload: object;     // period + filters + column prefs
}
```

**Supported preference keys (v1.0):** `ma.accent_color`, `ma.dark_mode`, `ma.shortcuts_enabled` (reserved), `ma.dashboard_layout` (reserved).

**Caching:** in-memory cache keyed by preference name; invalidated on `set()`. Cross-tab sync via Odoo's `bus.bus` channel `ma_preference_changed`.

**Error behavior:** network errors surface to caller as rejected promises; consumer is responsible for UI toast. Cache is not updated on failed writes.

**Backend sync:** `set()` calls `res.users.write({...})` RPC. Batching: consecutive `set()` calls within 250ms are coalesced into one RPC.

#### `ma_export`

Orchestrates PDF (QWeb) and Excel (`xlsxwriter`) export via backend RPC and triggers file download.

```typescript
interface MaExportService {
    // Export a report or dashboard snapshot to the given format.
    export(params: ExportParams): Promise<void>;
}

interface ExportParams {
    format: "pdf" | "xlsx";
    reportKey: string;           // e.g. "profit_loss"
    period: PeriodRange;
    compareMode?: "prev_period" | "budget" | "none";
    compareRange?: PeriodRange;
    filters?: object;            // report-specific filters
    columns?: { key: string; visible: boolean; pinned: boolean }[];
    filename?: string;           // default: "{reportKey}-{period.token}-{timestamp}.{format}"
}
```

**Backend endpoint:** `POST /modern_accounting/export` (auth required, same security groups as report access).

**Streaming:** for exports > 2MB, backend streams response; frontend uses `ReadableStream` for progress UI (progress bar in `MaExportService` shows percentage if `Content-Length` header present).

**Error behavior:** on HTTP error or backend exception, service rejects with error code + message. Consumer shows toast via Odoo notification service.

**Timeout:** 60 seconds for PDF, 120 seconds for Excel. Longer exports deferred to v1.1 async job queue.

#### `ma_drill`

Routes drill-down requests to the correct target and opens `MaDrillDrawer` with payload.

```typescript
interface MaDrillService {
    // Open drill-down for a cell click.
    drill(target: DrillTarget): void;

    // Close the currently open drawer.
    close(): void;

    // Subscribe to drill events (for drawer component).
    subscribe(handler: (target: DrillTarget) => void): UnsubscribeFn;
}

interface DrillTarget {
    type: "journal_items" | "partner_detail" | "invoice_detail" | "journal_entry";
    context: {
        accountIds?: number[];
        partnerId?: number;
        journalId?: number;
        moveId?: number;
        dateFrom?: Date;
        dateTo?: Date;
        currency?: string;
    };
    returnAction?: object;   // Odoo action descriptor for "open full view" link
}
```

**Coordination:** the dashboard's `MaDrillDrawer` subscribes once at mount. Components that want to trigger a drill call `drill(target)`; the drawer receives the event and opens.

**State:** at most one drawer open at a time. Calling `drill()` while a drawer is open replaces the content.

**History:** the drawer maintains a local history stack — user can navigate back within the drawer without losing context. Cleared on drawer close.

---

## 8. Backend Shared Layer

Python-side shared primitives live in `modern_accounting_base/models/`:

- `modern.accounting.report` — abstract base class. Subclasses (in `modern_reports`) implement `_compute_values()` and `_column_schema()`.
- `modern.dashboard.widget` — mixin for widget data providers used by `modern_dashboard`.
- `modern.period.resolver` — utility class: resolves a period token into `(date_from, date_to)`, handles non-calendar fiscal years, handles comparison periods.
- `res.users` extension — stores `ma_accent_color`, `ma_dark_mode`, `ma_shortcuts_enabled`, `ma_dashboard_layout`.

### 8.5 Model Catalog

Complete enumeration of all Python models delivered across the three v1.0 modules. Fields are listed with name, type, and a brief semantic note. Standard audit fields (`create_uid`, `create_date`, `write_uid`, `write_date`) are implicit on every `Model` and omitted from tables.

#### 8.5.1 Models in `modern_accounting_base`

---

**`modern.accounting.report`** — AbstractModel
File: `models/abstract/accounting_report.py`
Purpose: Base class for all reports. Defines the contract every report subclass must implement.

| Field | Type | Notes |
|---|---|---|
| _name | — | `"modern.accounting.report"` |
| _description | — | `"Modern Accounting Report Base"` |
| _abstract | — | `True` |

**Key methods (contract for subclasses):**

| Method | Signature | Responsibility |
|---|---|---|
| `_column_schema()` | `→ list[dict]` | Return ordered column definitions: `{ key, label, type, align, format, drillable }` |
| `_compute_values(period, compare_mode, compare_period, filters)` | `→ dict` | Return the complete row tree: `{ rows: [...], totals: {...}, metadata: {...} }` |
| `_export_pdf_template()` | `→ str` | Return QWeb template xmlid to render for PDF |
| `_export_xlsx_sheets(values)` | `→ list[SheetSpec]` | Return Excel sheet specifications |
| `_drill_target(row, column)` | `→ DrillTarget \| None` | Map a clicked cell to a drill-down payload |
| `_report_key()` | `→ str` | Canonical report identifier (e.g. `"profit_loss"`) |

**Concrete subclasses live in `modern_reports` — see §8.5.2.**

---

**`modern.dashboard.widget`** — AbstractModel (mixin)
File: `models/abstract/dashboard_widget.py`
Purpose: Mixin for models that provide widget data to `modern_dashboard`.

| Field | Type | Notes |
|---|---|---|
| _name | — | `"modern.dashboard.widget"` |
| _description | — | `"Modern Dashboard Widget Provider"` |
| _abstract | — | `True` |

**Key methods:**

| Method | Signature | Responsibility |
|---|---|---|
| `_widget_key()` | `→ str` | Canonical widget identifier (e.g. `"revenue_kpi"`) |
| `_widget_data(period, company_ids)` | `→ dict` | Return widget payload for the given period/companies |
| `_widget_cache_key(period, company_ids)` | `→ str` | Cache key for widget data; override if non-default invalidation needed |

---

**`modern.period.resolver`** — TransientModel
File: `models/utils/period_resolver.py`
Purpose: Resolves period tokens to concrete date ranges; handles fiscal years and natural-language parsing on the Python side (frontend counterpart is the `ma_period` service).

| Field | Type | Notes |
|---|---|---|
| _name | — | `"modern.period.resolver"` |
| _description | — | `"Period Resolver Utility"` |

**Key methods:**

| Method | Signature | Responsibility |
|---|---|---|
| `resolve(token, ref_date=None, company=None)` | `→ (date_from, date_to)` | Resolve a token to a range |
| `previous_of(date_from, date_to)` | `→ (date_from, date_to)` | Compute comparison range |
| `parse_natural_language(text, ref_date=None)` | `→ (date_from, date_to) \| None` | Parse NL phrase or return None |
| `fiscal_year_of(ref_date, company)` | `→ (date_from, date_to)` | Fiscal year range containing ref_date |

---

**`modern.setup.wizard`** — TransientModel
File: `wizards/setup_wizard.py`
Purpose: Orchestrates the 6-step first-run onboarding.

| Field | Type | Notes |
|---|---|---|
| `name` | Char | Wizard session identifier (auto-generated) |
| `state` | Selection | `"welcome"`, `"company"`, `"fiscal_year"`, `"coa"`, `"tax"`, `"bank"`, `"done"` |
| `company_id` | Many2one (`res.company`) | Target company; default = current |
| `company_logo` | Binary | Logo upload (writes to `company_id.logo` on finish) |
| `company_vat` | Char | Tax ID (writes to `company_id.vat`) |
| `currency_id` | Many2one (`res.currency`) | Base currency |
| `fiscalyear_start_month` | Selection | 1–12; determines fiscal year start |
| `coa_template` | Selection | `"generic"`, `"ifrs_baseline"`, `"sak_emkm"`, `"sak_etap"` |
| `tax_rate_default` | Float | Default tax rate % (creates one `account.tax` record) |
| `bank_account_number` | Char | Optional |
| `bank_id` | Many2one (`res.bank`) | Optional |
| `line_ids` | One2many (`modern.setup.wizard.line`) | Step progress metadata |

**Key methods:**

| Method | Signature | Responsibility |
|---|---|---|
| `action_next()` | `→ action` | Advance to next step after validation |
| `action_back()` | `→ action` | Return to previous step |
| `action_skip()` | `→ action` | Skip optional step |
| `action_finish()` | `→ action` | Apply all settings and close wizard |
| `_install_coa_template(template)` | `→ None` | Install selected Chart of Accounts |

---

**`modern.setup.wizard.line`** — TransientModel
File: `wizards/setup_wizard.py`
Purpose: Per-step progress metadata for the setup wizard.

| Field | Type | Notes |
|---|---|---|
| `wizard_id` | Many2one (`modern.setup.wizard`) | Parent wizard, `ondelete="cascade"` |
| `sequence` | Integer | Step ordering |
| `step_key` | Char | e.g. `"company"`, `"fiscal_year"` |
| `step_label` | Char | Display label |
| `is_optional` | Boolean | Whether step can be skipped |
| `is_completed` | Boolean | Set `True` on successful step validation |
| `skipped` | Boolean | Set `True` if user skipped |

---

**`res.users`** (extension)
File: `models/extensions/res_users.py`
Purpose: Adds user preference fields.

| Field | Type | Notes |
|---|---|---|
| `ma_accent_color` | Char | Hex color, default `"#3b82f6"` |
| `ma_dark_mode` | Selection | `"auto"`, `"light"`, `"dark"`; default `"auto"` |
| `ma_shortcuts_enabled` | Boolean | Reserved for v1.1; default `True` |
| `ma_dashboard_layout` | Json | Reserved for v1.1 drag-drop; default `{}` |
| `ma_saved_view_ids` | One2many (`modern.saved.view`) | User's saved report views |

**SELF_READABLE_FIELDS / SELF_WRITEABLE_FIELDS:** all `ma_*` fields added to the Odoo allow-lists so a user can read/write their own preferences without needing `group_system`.

---

#### 8.5.2 Models in `modern_reports`

---

**`modern.report.profit.loss`** — TransientModel, `_inherit = "modern.accounting.report"`
File: `models/reports/profit_loss.py`
Purpose: Profit & Loss report logic.

| Field | Type | Notes |
|---|---|---|
| `date_from` | Date | Period start (required) |
| `date_to` | Date | Period end (required) |
| `compare_mode` | Selection | `"none"`, `"prev_period"`, `"budget"` |
| `compare_date_from` | Date | Compare period start (when `compare_mode="prev_period"`) |
| `compare_date_to` | Date | Compare period end |
| `budget_id` | Many2one (`account.budget`) | When `compare_mode="budget"` and module available |
| `company_ids` | Many2many (`res.company`) | Multi-company scope; default = active companies |
| `show_zero_rows` | Boolean | Default `False` |
| `currency_id` | Many2one (`res.currency`) | Display currency; default = company currency |

**Key methods (overrides of abstract):**

- `_report_key()` → `"profit_loss"`
- `_column_schema()` → Revenue / Expense / Variance columns
- `_compute_values(...)` → Executes SQL aggregation, returns row tree
- `_drill_target(row, column)` → Returns journal-items drill target with account + period

**SQL strategy:** `read_group` on `account.move.line` filtered by `account.account.account_type in ('income', 'expense_direct_cost', 'expense')` and `move.state = 'posted'`, grouped by account section.

---

**`modern.report.balance.sheet`** — TransientModel, `_inherit = "modern.accounting.report"`
File: `models/reports/balance_sheet.py`
Purpose: Balance Sheet as-of-date with optional dual-date compare.

| Field | Type | Notes |
|---|---|---|
| `as_of_date` | Date | Snapshot date |
| `compare_date` | Date | Optional second snapshot date |
| `company_ids` | Many2many (`res.company`) | — |
| `show_zero_rows` | Boolean | Default `False` |
| `currency_id` | Many2one (`res.currency`) | — |

**Methods:** same pattern as P&L. `_compute_values` computes cumulative balance up to each date, auto-rolls Net Income into Retained Earnings subsection of equity.

---

**`modern.report.trial.balance`** — TransientModel, `_inherit = "modern.accounting.report"`
File: `models/reports/trial_balance.py`

| Field | Type | Notes |
|---|---|---|
| `date_from` | Date | — |
| `date_to` | Date | — |
| `journal_ids` | Many2many (`account.journal`) | Optional filter |
| `account_type_filter` | Selection | `"all"`, `"balance_sheet"`, `"pnl"` |
| `show_zero_balance` | Boolean | Default `False` |
| `company_ids` | Many2many | — |

---

**`modern.report.general.ledger`** — TransientModel, `_inherit = "modern.accounting.report"`
File: `models/reports/general_ledger.py`

| Field | Type | Notes |
|---|---|---|
| `date_from` | Date | — |
| `date_to` | Date | — |
| `account_ids` | Many2many (`account.account`) | Optional filter; empty = all |
| `partner_ids` | Many2many (`res.partner`) | Optional filter |
| `journal_ids` | Many2many (`account.journal`) | Optional filter |
| `include_initial_balance` | Boolean | Include opening balance row per account |
| `company_ids` | Many2many | — |

---

**`modern.report.partner.ledger`** — TransientModel, `_inherit = "modern.accounting.report"`
File: `models/reports/partner_ledger.py`

| Field | Type | Notes |
|---|---|---|
| `date_from` | Date | — |
| `date_to` | Date | — |
| `partner_ids` | Many2many (`res.partner`) | Optional filter |
| `account_type` | Selection | `"receivable"`, `"payable"`, `"both"`; default `"both"` |
| `include_reconciled` | Boolean | Default `False` |
| `company_ids` | Many2many | — |

---

**`modern.report.aged`** — TransientModel, `_inherit = "modern.accounting.report"`
File: `models/reports/aged.py`
Purpose: Parameterized aged payable / aged receivable.

| Field | Type | Notes |
|---|---|---|
| `as_of_date` | Date | — |
| `direction` | Selection | `"payable"`, `"receivable"` (required) |
| `bucket_config` | Char | Comma-separated thresholds; default `"30,60,90"` |
| `partner_ids` | Many2many (`res.partner`) | Optional filter |
| `company_ids` | Many2many | — |

---

**`modern.saved.view`** — Model
File: `models/saved_view.py`
Purpose: Persists a user's saved filter + compare combination per report.

| Field | Type | Notes |
|---|---|---|
| `user_id` | Many2one (`res.users`) | Owner, `ondelete="cascade"`, `required=True` |
| `report_key` | Char | E.g. `"profit_loss"`, `"balance_sheet"` |
| `name` | Char | User-chosen label |
| `payload` | Json | Opaque blob: period + filters + column prefs |
| `is_default` | Boolean | Set by user as the default view for that report |
| `sequence` | Integer | Ordering in UI dropdown |

**SQL constraint:** `unique(user_id, report_key, name)`.

**Record rule:** `user_id = user.id` (user only sees their own).

---

#### 8.5.3 Models in `modern_dashboard`

---

**`modern.dashboard.aggregator`** — TransientModel
File: `models/dashboard_aggregator.py`
Purpose: Single RPC endpoint that returns the full dashboard payload in one round-trip.

| Field | Type | Notes |
|---|---|---|
| `period_token` | Char | E.g. `"this_month"` |
| `date_from` | Date | Resolved from token |
| `date_to` | Date | Resolved from token |
| `company_ids` | Many2many (`res.company`) | — |
| `widget_keys` | Char | Comma-separated widget keys requested; empty = all |

**Key methods:**

| Method | Signature | Responsibility |
|---|---|---|
| `fetch_dashboard(period_token, company_ids, widget_keys=None)` | `→ dict` | Returns `{ widgets: { widget_key: data, ... } }`; RPC-exposed |
| `_collect_widget_providers()` | `→ list[Model]` | Discover all models inheriting `modern.dashboard.widget` |
| `_build_cache_key(...)` | `→ str` | Per-user-per-period cache key |

**Cache:** per-user in-memory cache with 5-minute TTL; invalidated via `bus.bus` message on `account.move.post`.

---

**`modern.dashboard.preference`** — Model
File: `models/dashboard_preference.py`
Purpose: Reserved for v1.1 drag-drop. In v1.0, this model exists but is not writable by the UI — it stores the fixed-layout baseline so v1.1 can migrate user preferences cleanly.

| Field | Type | Notes |
|---|---|---|
| `user_id` | Many2one (`res.users`) | Owner |
| `layout_json` | Json | Widget arrangement; empty dict in v1.0 |
| `auto_refresh_seconds` | Integer | Default `300`; `0` = disabled |
| `show_sparklines` | Boolean | Default `True` |

**Record rule:** `user_id = user.id`.

---

#### 8.5.4 Model Count Summary

| Module | Models | Field |
|---|---|---|
| `modern_accounting_base` | 6 (1 abstract, 1 mixin, 1 utility, 2 transient wizard, 1 res.users extension) | — |
| `modern_reports` | 7 (6 report subclasses + 1 saved view) | — |
| `modern_dashboard` | 2 (1 aggregator + 1 preference) | — |
| **Total** | **15 models** | — |

### 8.6 Entity Relationships

```
                        ┌───────────────────────────────────┐
                        │   modern.accounting.report        │
                        │   (AbstractModel — base class)    │
                        │                                   │
                        │   _column_schema()                │
                        │   _compute_values(...)            │
                        │   _export_pdf_template()          │
                        │   _export_xlsx_sheets(values)     │
                        │   _drill_target(row, column)      │
                        │   _report_key()                   │
                        └─────────────┬─────────────────────┘
                                      │ inherited by 6 subclasses
                                      ▼
          ┌──────────────────────────────────────────────────────┐
          │                                                      │
     ┌────┴────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌─────┴───┐
     │ P&L     │  │ BS   │  │ TB   │  │ GL   │  │ PL   │  │ Aged    │
     │ (PT)    │  │ (PT) │  │ (PT) │  │ (PT) │  │ (PT) │  │ (PT)    │
     └─────────┘  └──────┘  └──────┘  └──────┘  └──────┘  └─────────┘
     (PT = TransientModel subclass)


     ┌──────────────────────┐                  ┌──────────────────────┐
     │  res.users           │                  │  modern.saved.view   │
     │                      │ 1 ──────────── N │                      │
     │  ma_accent_color     │◄─── user_id ─────│  report_key          │
     │  ma_dark_mode        │                  │  name                │
     │  ma_shortcuts_enabled│                  │  payload (json)      │
     │  ma_dashboard_layout │                  │  is_default          │
     │  ma_saved_view_ids   │                  │  sequence            │
     └──────────┬───────────┘                  └──────────────────────┘
                │
                │ 1
                │
                │ N
                ▼
     ┌──────────────────────────────────┐
     │  modern.dashboard.preference     │
     │                                  │
     │  user_id (unique)                │
     │  layout_json                     │
     │  auto_refresh_seconds            │
     │  show_sparklines                 │
     └──────────────────────────────────┘


     ┌────────────────────────────┐
     │  modern.setup.wizard       │
     │  (TransientModel)          │
     │                            │          ┌─────────────────────────┐
     │  name                      │ 1 ─── N  │  modern.setup.wizard.line│
     │  state                     │◄────────►│  (TransientModel)       │
     │  company_id                │          │                         │
     │  company_logo, vat         │          │  wizard_id              │
     │  currency_id               │          │  sequence               │
     │  fiscalyear_start_month    │          │  step_key               │
     │  coa_template              │          │  step_label             │
     │  tax_rate_default          │          │  is_optional            │
     │  bank_account_number       │          │  is_completed           │
     │  bank_id                   │          │  skipped                │
     │  line_ids                  │          └─────────────────────────┘
     └────────────────────────────┘
                                  ondelete="cascade"


     ┌────────────────────────────────┐         ┌─────────────────────┐
     │  modern.dashboard.aggregator   │         │ modern.dashboard.   │
     │  (TransientModel)              │ uses    │ widget              │
     │                                │─ mixin─►│ (AbstractModel)     │
     │  period_token                  │         │                     │
     │  date_from, date_to            │         │ _widget_key()       │
     │  company_ids                   │         │ _widget_data(...)   │
     │  widget_keys                   │         │ _widget_cache_key() │
     │                                │         └─────────────────────┘
     │  fetch_dashboard(...) ─── RPC  │
     │  _collect_widget_providers()   │
     └────────────────────────────────┘


     ┌──────────────────────────────┐      ┌─────────────────────────┐
     │  modern.period.resolver      │      │  res.company (existing) │
     │  (TransientModel)            │ uses │                         │
     │                              │─────►│  fiscalyear_last_day    │
     │  resolve(token, ref_date)    │      │  fiscalyear_last_month  │
     │  previous_of(...)            │      │  currency_id            │
     │  parse_natural_language(...) │      └─────────────────────────┘
     │  fiscal_year_of(ref_date)    │
     └──────────────────────────────┘
```

#### Cross-module dependency edges

| Source → Target | Nature |
|---|---|
| `modern_reports` → `modern_accounting_base` | Hard dependency: all report models inherit `modern.accounting.report`; reports use `modern.period.resolver` + `ma_export` service |
| `modern_reports` → `modern_accounting_base` (OWL) | Consumes `MaDataTable`, `MaFilterBar`, `MaPeriodPicker`, `MaDrillDrawer`, `MaEmptyState` |
| `modern_dashboard` → `modern_accounting_base` | Hard dependency: `modern.dashboard.aggregator` collects providers that inherit `modern.dashboard.widget` mixin |
| `modern_dashboard` → `modern_accounting_base` (OWL) | Consumes `MaKPICard`, `MaChartWrapper`, `MaDataTable`, `MaPeriodPicker`, `MaEmptyState` |
| `modern_dashboard` → `modern_reports` | **Soft** dependency: click-through links from KPI cards to reports require report models to be installed. Gracefully degrade if missing. |
| `modern_accounting_base` → Odoo core | `account`, `web` modules (minimal) |
| `modern_reports` → Odoo core | `account` (journal items, accounts, partners) |
| `modern_dashboard` → Odoo core | `account` (journal items, invoices) |

#### Inheritance relationships

| Concrete model | Inherits | Via |
|---|---|---|
| 6 report models | `modern.accounting.report` | `_inherit = "modern.accounting.report"` (delegation not used — each is standalone TransientModel using the abstract as contract) |
| `res.users` ext | `res.users` | `_inherit = "res.users"` |
| Widget providers (future) | `modern.dashboard.widget` | `_inherit = ["modern.dashboard.widget", "<their_own_name>"]` |

#### Data lifecycle notes

- **Transient models (wizard, reports, aggregator):** Odoo vacuums these on schedule. No manual cleanup needed.
- **Persistent models (`modern.saved.view`, `modern.dashboard.preference`, `res.users` ext):** follow cascade from `res.users` — when a user is deactivated/deleted, their preferences go with them.
- **Cache invalidation:** `modern.dashboard.aggregator` cache invalidates on `account.move.post` via `self.env['bus.bus']._sendone(...)` broadcast. Frontend `ma_preference` cache invalidates on cross-tab `bus.bus` message.



## 9. Repository Layout

Single GitHub repository, multi-module layout. Each module is independently installable.

```
modern_accounting/
├── modern_accounting_base/
│   ├── __manifest__.py
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── modern_accounting_report.py   # abstract base
│   │   ├── modern_dashboard_widget.py    # mixin
│   │   ├── modern_period_resolver.py
│   │   └── res_users.py                  # preference fields
│   ├── wizards/
│   │   ├── __init__.py
│   │   └── setup_wizard.py
│   ├── views/
│   │   ├── res_users_views.xml
│   │   └── setup_wizard_views.xml
│   ├── security/
│   │   ├── groups.xml                    # 3 security groups
│   │   └── ir.model.access.csv
│   ├── data/
│   │   └── coa_templates/                # Generic / IFRS / SAK EMKM / SAK ETAP
│   ├── static/
│   │   ├── src/
│   │   │   ├── scss/
│   │   │   │   ├── tokens/
│   │   │   │   │   ├── _semantic.scss    # --ma-* tokens with cascade
│   │   │   │   │   ├── _dark.scss
│   │   │   │   │   └── _index.scss
│   │   │   │   ├── components/           # per-component styles
│   │   │   │   └── _index.scss
│   │   │   ├── components/               # 8 OWL components
│   │   │   ├── services/                 # 4 shared services
│   │   │   └── utils/
│   │   └── demo/
│   │       └── components.html           # visual QA page
│   └── tests/
│       ├── test_period_resolver.py
│       ├── test_setup_wizard.py
│       └── test_preference_model.py
├── modern_reports/
│   ├── __manifest__.py
│   ├── __init__.py
│   ├── models/
│   │   ├── report_profit_loss.py
│   │   ├── report_balance_sheet.py
│   │   ├── report_trial_balance.py
│   │   ├── report_general_ledger.py
│   │   ├── report_partner_ledger.py
│   │   └── report_aged.py
│   ├── report/                           # QWeb PDF templates
│   ├── views/
│   ├── security/
│   ├── static/src/
│   │   ├── components/                   # per-report OWL view
│   │   └── services/
│   │       └── report_export.js          # integrates ma_export
│   └── tests/
├── modern_dashboard/
│   ├── __manifest__.py
│   ├── __init__.py
│   ├── models/
│   │   └── dashboard_aggregator.py       # single bundled RPC endpoint
│   ├── views/
│   ├── security/
│   ├── static/src/
│   │   ├── components/
│   │   │   ├── dashboard/                # main dashboard component
│   │   │   └── widgets/                  # KPI / Chart / List widgets
│   │   └── services/
│   └── tests/
├── docs/
│   ├── DESIGN.md                         # this document
│   ├── IMPLEMENTATION_PLAN.md
│   ├── architecture.md                   # deep-dive architecture
│   ├── design-tokens.md                  # token catalog + cascade rules
│   ├── component-api.md                  # per-component props/events/slots
│   └── getting-started.md                # 5-minute setup walkthrough
├── scripts/
│   ├── seed_demo_data.py                 # 10k journal items for perf test
│   └── release.sh                        # synchronized version bump
├── .github/
│   └── workflows/
│       ├── ci.yml                        # lint + test + build
│       └── release.yml                   # tag-triggered release
├── CHANGELOG.md
├── LICENSE
└── README.md
```

---

## 10. External Dependencies

| Dependency | Required by | Purpose |
|---|---|---|
| `xlsxwriter` | `modern_reports` | Excel export |

Declared in `__manifest__.py` via `external_dependencies`. Odoo-bundled libraries (Chart.js, jQuery, etc.) are not listed.

---

## 11. Testing Strategy

Target coverage: **80% minimum** across all modules.

| Layer | Tool | Scope |
|---|---|---|
| Python unit | `pytest` + `odoo-test-helper` | Models, services, aggregation logic, period resolver edge cases |
| OWL unit | `@odoo/owl` test utils + Odoo 18 `hoot` | Component rendering, props validation, interaction, a11y |
| Integration | `odoo-bin test` | Cross-module flows (base → reports → dashboard) |
| E2E | Odoo `HttpCase` + Playwright via `hoot` tours | Setup wizard full flow, report generate → drill → verify, dashboard period change → widget update |
| Visual regression | Playwright screenshot diff | Snapshot each key screen across the default Odoo theme and at least two third-party themes |
| Accessibility | `@axe-core/playwright` | Automated WCAG 2.1 AA scan on reports and dashboard |
| Performance | Custom benchmark script (uses `scripts/seed_demo_data.py`) | Assert dashboard < 2s and reports < 3s with 10k journal items |

All layers run in CI. Coverage must meet threshold for PR merge.

---

## 12. CI/CD — GitHub Actions

Workflows in `.github/workflows/`:

- **ci.yml** — triggered on push and pull request.
  - Lint & format (`ruff`, `black`, `isort`, `eslint`).
  - Python unit + integration tests (matrix on Odoo 18.0).
  - OWL unit tests (headless browser).
  - E2E tests (containerized Odoo + Playwright).
  - Visual regression + accessibility scan.
  - Performance benchmark (fails build if targets regress).
  - Coverage gate (80% minimum).
- **release.yml** — triggered on tag `v*.*.*`.
  - Build installable zip per module.
  - Generate changelog from commit history.
  - Publish to GitHub Releases.
  - Manual-approval step → apps.odoo.com upload helper script.

---

## 13. Versioning & Release

- **Scheme:** `18.0.MAJOR.MINOR.PATCH` per module (Odoo convention).
- **Synchronized bump:** all three modules share the same `MAJOR.MINOR` in v1.0. `scripts/release.sh` enforces this.
- **Changelogs:** aggregated root `CHANGELOG.md` + per-module sections.
- **Cadence:**
  - v1.0 — initial launch (all three modules).
  - v1.1 — next feature batch (keyboard shortcuts, drag-drop widgets, Cash Flow report).
  - v1.2+ — further expansion per roadmap.
  - Patch releases for bug fixes on demand.

---

## 14. Security Model

Three security groups in `modern_accounting_base/security/groups.xml`:

| Group | Scope |
|---|---|
| `group_accounting_viewer` | Read-only access to reports and dashboard |
| `group_accounting_user` | Read + generate exports + save personal views |
| `group_accounting_manager` | All above + setup wizard + lock-date override (future) + administrative actions |

- Record rules enforce multi-company isolation using Odoo standard pattern.
- No external API calls in v1.0 — zero third-party data transmission.
- User preference data is per-user isolated and never shared across users.

---

## 15. Documentation Deliverables

| File | Audience | Content |
|---|---|---|
| `README.md` | First-time visitor | Install guide, feature matrix, screenshot gallery |
| `docs/DESIGN.md` | Reviewer / maintainer | This document |
| `docs/IMPLEMENTATION_PLAN.md` | Contributor | Build order, phases, deliverables per phase |
| `docs/architecture.md` | Technical reviewer | Module relationships, data flow, key decisions |
| `docs/design-tokens.md` | UI contributor | Full token catalog, cascade semantics, dark mode rules |
| `docs/component-api.md` | Consumer of the component library | Per-component props, events, slots, examples |
| `docs/getting-started.md` | End user | 5-minute walkthrough: install → setup wizard → first report |

**Video walkthroughs** (hosted on YouTube, embedded in README and the apps.odoo.com listing):

1. Install + Setup Wizard (~2 min).
2. Generate First Report + Drill-down (~3 min).
3. Dashboard Tour (~2 min).

---

## 16. Roadmap After v1.0

**v1.1** (first feature expansion):

- Global keyboard shortcut system (Gmail-style: `/` focus search, `j`/`k` list nav, `g r` go reports, `g d` go dashboard).
- Drag-drop dashboard widget arrangement + per-user layout persistence.
- Cash Flow Statement (Direct + Indirect method).
- `MaPriceInput` and `MaAccountPicker` components for form-heavy downstream modules.

**v1.2** (expanding breadth):

- Journal Audit Report.
- Advanced natural-language period parser ("last quarter where revenue > 1M").
- Multi-language beyond EN + ID (ES / FR / PT).
- Recurring entries module (`modern_recurring`).

**v1.3+:**

- Fiscal year closing wizard + lock date management (`modern_fiscal_year`).
- Asset management module (`modern_asset`).
- Budget module (`modern_budget`) with vs-actual dashboard widget.

**v2.0 (Odoo 20 migration + industry-defining features):**

- Custom report builder (user creates reports via drag-drop).
- AI-assisted anomaly detection on dashboard.
- Multi-company consolidation.
- Odoo 20.0 compatibility.

---

## 17. Success Criteria

**v1.0 is considered successful when:**

- All three modules install cleanly on a fresh Odoo 18 Community instance and on an instance with an unrelated third-party backend theme installed.
- Setup wizard completes end-to-end for a new company with no prior accounting configuration.
- All six reports generate correct totals for a seeded 10k-item fixture, matching a hand-calculated reference sheet.
- Dashboard loads under 2 seconds on the seeded fixture.
- Test coverage across Python + OWL is at or above 80%.
- Visual regression, accessibility, and performance checks pass in CI on every PR.
- The apps.odoo.com listing receives five genuine user reviews within the first month, averaging 4.0 stars or better.

**Out-of-scope success metrics (these are portfolio strategy, tracked separately):**

- Total downloads, upsell conversion rate to paid modules, inbound consultation leads — these are outcomes of marketing execution, not the technical deliverable.
