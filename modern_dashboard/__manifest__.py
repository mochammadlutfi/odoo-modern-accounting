{
    "name": "Modern Accounting — Dashboard",
    "version": "18.0.1.0.0",
    "category": "Accounting/Accounting",
    "summary": "Interactive landing dashboard with KPI cards, charts, and "
    "list widgets, powered by a single bundled RPC endpoint.",
    "description": """
Modern Accounting — Dashboard
=============================

Interactive landing dashboard for the Modern Accounting Kit suite. Renders
four KPI cards, three charts (revenue trend, top customers, expense
categories), and three lists (overdue invoices, upcoming bills, recent
transactions). All widget data flows through a single bundled RPC endpoint
with per-user caching.

Consumes the shared OWL component library and services from
``modern_accounting_base``, and routes drill-through clicks into reports
shipped by ``modern_reports``.
    """,
    "author": "LutfiDev",
    "website": "https://github.com/lutfidev/modern_accounting",
    "license": "LGPL-3",
    # Hard dependency: modern_accounting_base (shared components + aggregator mixin).
    # Soft dependency on modern_reports: KPI/chart click-through opens reports
    # when modern_reports is installed, gracefully degrades otherwise. Runtime
    # check via ir.module.module — NOT declared here to keep dashboard usable
    # standalone. See DESIGN.md §8.6 (Cross-module dependency edges).
    "depends": [
        "modern_accounting_base",
    ],
    "data": [],
    "assets": {
        "web.assets_backend": [],
    },
    "installable": False,
    "application": False,
    "auto_install": False,
}
