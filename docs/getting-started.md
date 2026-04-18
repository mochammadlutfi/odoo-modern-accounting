# Getting Started

> 5-minute setup walkthrough. Split into two tracks: **end-user** (install and use) and **contributor** (clone, lint, test).

The end-user section is a placeholder and lands with v18.0.1.0.0. The contributor section is live from Phase 0 so new developers can onboard immediately.

---

## End-user Track

**Status:** 🚧 Placeholder. Final end-user walkthrough (install → setup wizard → first report) lands with v18.0.1.0.0. See [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) E4.5.

---

## Contributor Track

### Prerequisites

| Tool | Version | Purpose |
|---|---|---|
| Python | 3.10, 3.11, or 3.12 | Odoo 18 runtime + lint/test tooling |
| Node.js | ≥ 18.0 | ESLint + Prettier for OWL JS/XML assets |
| Git | ≥ 2.30 | Version control |
| PostgreSQL | ≥ 14 | Odoo database (only for running the addon, not for lint/format) |
| Odoo | 18.0 Community | Target runtime (checkout next to this repo) |

### Pinned tool versions

The repo pins tool versions inside config files so that `pre-commit` produces
identical output locally and in CI:

| Tool | Version | Pinned in |
|---|---|---|
| `black` | 24.4.2 | `.pre-commit-config.yaml` |
| `isort` | 5.13.2 | `.pre-commit-config.yaml` |
| `ruff` | 0.4.9 | `.pre-commit-config.yaml` |
| `pre-commit-hooks` | 4.6.0 | `.pre-commit-config.yaml` |
| `prettier` | 3.3.2 | `package.json` + `.pre-commit-config.yaml` |
| `@prettier/plugin-xml` | 3.4.1 | `package.json` + `.pre-commit-config.yaml` |
| `eslint` | ^8.57.0 | `package.json` |
| `eslint-config-prettier` | ^9.1.0 | `package.json` |

### Clone

```bash
git clone https://github.com/lutfidev/modern_accounting.git
cd modern_accounting
```

### Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install pre-commit black isort ruff coverage pytest
```

### Node environment (for OWL lint/format)

```bash
npm install
```

### Install pre-commit hooks

```bash
pre-commit install
```

Verify the hook runs by deliberately uglifying a file and attempting a commit — the hook should auto-format and block the commit until you re-stage the cleaned file.

### Run formatters and linters manually

```bash
# Python
black .
isort .
ruff check --fix .

# JS / XML / Markdown / SCSS
npm run format
npm run lint:js
```

### Run pre-commit against all files

```bash
pre-commit run --all-files
```

### Running the module in Odoo

> These commands assume Odoo 18 is checked out at `~/odoo/odoo18` and this repo lives at `~/odoo/odoo18/addons_new/modern_accounting`.

```bash
cd ~/odoo/odoo18
./odoo-bin -c odoo.conf \
    --addons-path=addons,addons_new/modern_accounting \
    -d modern_dev \
    -u modern_accounting_base,modern_reports,modern_dashboard \
    --dev=all
```

> 🚧 All three modules are currently marked `installable=False` during Phase 0. They flip to `True` incrementally as their owning phase (1, 2, 3) closes its verification gate.

### Running tests

```bash
# Python unit + integration (runs via Odoo's test harness)
./odoo-bin -c odoo.conf \
    --addons-path=addons,addons_new/modern_accounting \
    -d modern_test \
    --test-enable \
    --test-tags=modern_accounting_base,modern_reports,modern_dashboard \
    --stop-after-init

# OWL unit tests (hoot)
# Command lands in Phase 1 when first components ship.
```

### CI pipeline

Every push and pull request triggers `.github/workflows/ci.yml` with five jobs:

1. **lint** — `ruff`, `black --check`, `isort --check`, `prettier --check`, `eslint`.
2. **test-python** — Odoo test harness (no-op until Phase 1 adds tests).
3. **test-owl** — hoot (no-op until Phase 1).
4. **test-e2e** — Playwright (no-op until Phase 1 wizard ships).
5. **coverage** — aggregates and enforces the 80% threshold (no-op until Phase 1).

All five jobs must be green before a PR can merge.

### Commit conventions

See [../CHANGELOG.md](../CHANGELOG.md) and [DESIGN.md](./DESIGN.md) §13 (Versioning & Release). Short version:

- Conventional Commits format (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`, `perf:`, `ci:`).
- All three modules share `MAJOR.MINOR` — use `scripts/release.sh` (lands Phase 4) when bumping.
- Every public-API change (see DESIGN.md §4.4) is called out in `CHANGELOG.md`.

### Where to read next

- [DESIGN.md](./DESIGN.md) — architecture, theme strategy, model catalog, entity relationships.
- [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) — phase-by-phase delivery with verification gates.
