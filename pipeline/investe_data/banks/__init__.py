"""Bank CDB/RDB/LCI/LCA rates scraped from public pages, with date and origin of every number."""

from __future__ import annotations

import logging
import time

from .base import BankResult, Offer
from .sites import SCRAPERS

log = logging.getLogger(__name__)

__all__ = ["collect", "BankResult", "Offer", "SCRAPERS"]

PAUSE_SECONDS = 2.0


def collect(previous: dict | None = None) -> dict:
    """Run every scraper; when one fails, keep the last good offers and mark them as stale."""
    prev_by_bank = {b["bank"]: b for b in (previous or {}).get("banks", [])}
    banks = []
    for i, cls in enumerate(SCRAPERS):
        if i:
            time.sleep(PAUSE_SECONDS)
        result = cls().run().to_dict()
        prev = prev_by_bank.get(result["bank"])
        if result["status"] != "ok" and prev and prev.get("offers"):
            result.update(
                status="stale",
                reason=f"{result['reason']} — mostrando a última coleta válida",
                offers=prev["offers"],
                scraped_at=prev.get("scraped_at"),
            )
        log.info("bank %-16s %s %s", result["bank"], result["status"], result.get("reason") or "")
        banks.append(result)
    return {
        "banks": banks,
        "note": (
            "Taxas raspadas das páginas públicas de cada banco, no dia indicado. "
            "Confirme sempre no app do banco antes de investir."
        ),
    }
