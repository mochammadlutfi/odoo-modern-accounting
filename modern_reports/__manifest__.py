{
    "name": "Modern Accounting — Reports",
    "version": "18.0.1.0.0",
    "category": "Accounting/Reporting",
    "summary": "Six interactive financial reports (P&L, Balance Sheet, Trial "
    "Balance, General Ledger, Partner Ledger, Aged Payable/"
    "Receivable) with PDF and Excel export.",
    "description": """
Modern Accounting — Reports
===========================

Delivers six interactive financial reports, each with three output modes
(interactive HTML, PDF via QWeb, Excel via ``xlsxwriter``). Consumes the
component library and services from ``modern_accounting_base``.

Reports:

* Profit & Loss
* Balance Sheet
* Trial Balance
* General Ledger
* Partner Ledger
* Aged Payable / Receivable
    """,
    "author": "LutfiDev",
    "website": "https://github.com/lutfidev/modern_accounting",
    "license": "LGPL-3",
    "depends": [
        "modern_accounting_base",
    ],
    "external_dependencies": {
        "python": ["xlsxwriter"],
    },
    "data": [],
    "assets": {
        "web.assets_backend": [],
    },
    "installable": False,
    "application": False,
    "auto_install": False,
}
