{
    "name": "Modern Accounting — Base",
    "version": "18.0.1.0.0",
    "category": "Accounting/Accounting",
    "summary": "Shared foundation: OWL component library, design tokens, "
    "period resolver, setup wizard, and security groups for the "
    "Modern Accounting Kit suite.",
    "description": """
Modern Accounting — Base
========================

Foundation module for the Modern Accounting Kit suite. Ships the shared OWL
component library, semantic design tokens with theme cascade, the period
resolver, a 6-step setup wizard, and the three security groups consumed by
downstream modules (``modern_reports``, ``modern_dashboard``).

This module is a prerequisite — it does not provide user-visible features on
its own.
    """,
    "author": "LutfiDev",
    "website": "https://github.com/lutfidev/modern_accounting",
    "license": "LGPL-3",
    "depends": [
        "base",
        "account",
        "web",
    ],
    "data": [],
    "assets": {
        "web.assets_backend": [],
    },
    "installable": False,
    "application": False,
    "auto_install": False,
}
