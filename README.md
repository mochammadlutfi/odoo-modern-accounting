# Modern Accounting Kit

> A modular suite of free, open-source modules that modernize accounting capability in Odoo 18 Community Edition.

**Status:** 🚧 Under active development — targeting v18.0.1.0.0

Modern Accounting Kit closes the gap between Odoo 18 Community's baseline `account` module and Enterprise-only accounting features (Financial Reports, Dashboard, Asset Management, etc.), while differentiating from incumbent free alternatives on **UX depth, not feature quantity**.

## Modules (v1.0)

| Module | Purpose |
|---|---|
| `modern_accounting_base` | Shared OWL component library, design tokens, period resolver, setup wizard, security groups |
| `modern_reports` | Six interactive financial reports (P&L, Balance Sheet, Trial Balance, General Ledger, Partner Ledger, Aged Payable/Receivable) with PDF + Excel export |
| `modern_dashboard` | Interactive landing dashboard with KPI cards, charts, and list widgets |

## Key Differentiators

- **Interactive dashboard** with KPI + charts + drill-through (incumbents ship reports only).
- **Adaptive drill-down drawer** (desktop slide-in / tablet bottom / mobile full-screen) instead of full-page reloads.
- **6-step setup wizard** (welcome → company → fiscal year → chart of accounts → tax → bank) so a fresh company is productive in under five minutes.
- **Theme-agnostic token cascade** — components pick up the host theme's colors, spacing, and radius without code changes.

## Documentation

- [docs/DESIGN.md](docs/DESIGN.md) — architecture, theme strategy, component library, and testing strategy.
- [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) — phase-by-phase delivery plan with verification gates.
- [docs/getting-started.md](docs/getting-started.md) — 5-minute setup walkthrough for contributors.

## Installation

> ⚠️ Under development. Installation docs will be finalized at v18.0.1.0.0 release.

```bash
# Placeholder — full install flow arrives with v1.0
git clone https://github.com/lutfidev/modern_accounting.git
cp -r modern_accounting/modern_* /path/to/odoo/addons/
./odoo-bin -u modern_accounting_base,modern_reports,modern_dashboard
```

## License

Licensed under the [GNU Lesser General Public License v3.0](LICENSE).

## Author

**LutfiDev** — [Mochammad Lutfi](mailto:mochammadlutfi125@gmail.com)
