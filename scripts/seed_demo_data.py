#!/usr/bin/env python3
"""Seed demo data for Modern Accounting Kit performance testing.

Phase 0 scope: create the target company, set the fiscal year, and install
a minimal Chart of Accounts. Journal item seeding (the 10k-row fixture
that performance benchmarks depend on) is deferred to Phase 4 / E4.2 and
will be added incrementally to the same script.

Usage
-----

As an Odoo shell script (recommended — uses real ORM, respects record rules):

    ./odoo-bin shell \\
        -c odoo.conf \\
        --addons-path=addons,addons_new/modern_accounting \\
        -d modern_dev \\
        < scripts/seed_demo_data.py

Or import from a custom init script::

    from modern_accounting.scripts import seed_demo_data
    seed_demo_data.seed(env, phase="phase0")

Phases
------

- ``phase0`` (this commit)  — company + fiscal year + Chart of Accounts only.
- ``phase4`` (deferred)     — adds 500 partners, 50 accounts, 3 fiscal years,
                              and 10,000 journal items across random dates.

The ``phase`` parameter is explicit so a partial re-seed never silently
overwrites work from a later phase.
"""

from __future__ import annotations

import logging
from datetime import date
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    # Type-only import to keep this script importable outside an Odoo shell.
    from odoo.api import Environment

_logger = logging.getLogger("modern_accounting.seed")

Phase = Literal["phase0", "phase4"]

DEFAULT_COMPANY_NAME = "Modern Accounting Demo"
DEFAULT_COMPANY_VAT = "01.234.567.8-999.000"
DEFAULT_CURRENCY_CODE = "IDR"
DEFAULT_FISCALYEAR_LAST_MONTH = "12"  # December — calendar fiscal year
DEFAULT_FISCALYEAR_LAST_DAY = 31
DEFAULT_COA_TEMPLATE = "generic"  # aligned with DESIGN.md §8.5 setup wizard


# ──────────────────────────────────────────────────────────────────────────
# Public entry point
# ──────────────────────────────────────────────────────────────────────────
def seed(env: Environment, phase: Phase = "phase0") -> None:
    """Seed demo data into the active Odoo environment.

    Args:
        env: Odoo environment from ``odoo-bin shell`` or equivalent.
        phase: Which seeding scope to apply. See module docstring.
    """
    _logger.info("Modern Accounting seed — phase=%s", phase)

    if phase == "phase0":
        _seed_phase0(env)
    elif phase == "phase4":
        _seed_phase0(env)
        _seed_phase4_journal_items(env)  # stub — lands in Phase 4.
    else:
        raise ValueError(f"Unknown phase: {phase!r}")

    _logger.info("Modern Accounting seed — done.")


# ──────────────────────────────────────────────────────────────────────────
# Phase 0 — company, fiscal year, Chart of Accounts
# ──────────────────────────────────────────────────────────────────────────
def _seed_phase0(env: Environment) -> None:
    company = _ensure_company(env)
    _set_fiscal_year(company)
    _install_chart_of_accounts(env, company, template=DEFAULT_COA_TEMPLATE)
    _logger.info("Phase 0 seed complete — company %s (id=%s) ready.", company.name, company.id)


def _ensure_company(env: Environment):
    """Return the demo company, creating it on first run."""
    Company = env["res.company"]
    company = Company.search([("name", "=", DEFAULT_COMPANY_NAME)], limit=1)
    if company:
        _logger.info("Company already exists: %s (id=%s).", company.name, company.id)
        return company

    currency = env["res.currency"].search([("name", "=", DEFAULT_CURRENCY_CODE)], limit=1)
    if not currency:
        raise RuntimeError(
            f"Currency {DEFAULT_CURRENCY_CODE!r} not active. "
            "Activate it first via Settings → Currencies."
        )

    company = Company.create(
        {
            "name": DEFAULT_COMPANY_NAME,
            "vat": DEFAULT_COMPANY_VAT,
            "currency_id": currency.id,
        }
    )
    _logger.info("Created company %s (id=%s).", company.name, company.id)
    return company


def _set_fiscal_year(company) -> None:
    """Set a calendar fiscal year (ends December 31) on the company."""
    company.write(
        {
            "fiscalyear_last_month": DEFAULT_FISCALYEAR_LAST_MONTH,
            "fiscalyear_last_day": DEFAULT_FISCALYEAR_LAST_DAY,
        }
    )
    _logger.info(
        "Set fiscal year on company %s: ends %s-%s.",
        company.name,
        DEFAULT_FISCALYEAR_LAST_MONTH,
        DEFAULT_FISCALYEAR_LAST_DAY,
    )


def _install_chart_of_accounts(env: Environment, company, *, template: str) -> None:
    """Install a Chart of Accounts on the company.

    Phase 0 stub: delegates to the setup wizard's CoA installer once it
    exists (Phase 1). For now, logs the intent so seeding succeeds on a
    repo that has not yet implemented the wizard.
    """
    wizard_model = env.get("modern.setup.wizard")
    if wizard_model is None:
        _logger.warning(
            "modern.setup.wizard not available — skipping Chart of Accounts install. "
            "This is expected until Phase 1 ships the setup wizard."
        )
        return

    # Real installation path lands with E1.5 (setup wizard).
    wizard = wizard_model.with_company(company).create(
        {
            "company_id": company.id,
            "coa_template": template,
        }
    )
    wizard._install_coa_template(template)
    _logger.info("Installed Chart of Accounts template %r on %s.", template, company.name)


# ──────────────────────────────────────────────────────────────────────────
# Phase 4 — journal item seeding (stub)
# ──────────────────────────────────────────────────────────────────────────
def _seed_phase4_journal_items(env: Environment) -> None:
    """Seed 10,000 journal items for performance benchmarking.

    Not implemented in Phase 0. Will land in Phase 4 / E4.2 alongside the
    performance hardening pass. Signature kept stable so CI and benchmark
    scripts can reference it today without breakage.
    """
    _logger.warning(
        "Phase 4 journal item seeding not implemented yet. "
        "Scheduled for IMPLEMENTATION_PLAN.md E4.2."
    )
    _ = env, date  # silence unused warnings until implementation lands


# ──────────────────────────────────────────────────────────────────────────
# Odoo shell entry — `< scripts/seed_demo_data.py`
# ──────────────────────────────────────────────────────────────────────────
# When executed via `odoo-bin shell < seed_demo_data.py`, the symbol `env`
# is already bound in the shell's globals. We detect it and run phase0 by
# default. When imported as a module (tests, orchestrators), this block is
# skipped.
if "env" in globals() and __name__ == "__builtin__":  # pragma: no cover
    seed(globals()["env"], phase="phase0")
