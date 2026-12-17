"""Command line entry point: `python update.py` (from the repo root) or `python -m investe_data`."""

from __future__ import annotations

import argparse
import logging
import sys
import time
from datetime import date
from pathlib import Path

from . import b3, banks, bcb, cvm, tesouro
from .output import now_brt, read_json, write_json

log = logging.getLogger("investe_data")

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "web" / "src" / "data" / "generated"
DEFAULT_CACHE = ROOT / ".cache"
STEPS = ("indicators", "tesouro", "funds", "etfs", "banks")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Baixa dados oficiais (BC, Tesouro, CVM, B3, bancos) e gera os JSON do site.")
    p.add_argument("--only", nargs="+", choices=STEPS, help="rodar só algumas etapas")
    p.add_argument("--skip", nargs="+", choices=STEPS, default=[], help="pular etapas (ex.: --skip funds etfs)")
    p.add_argument("--out", type=Path, default=DEFAULT_OUT, help="pasta de saída dos JSON")
    p.add_argument("--cache", type=Path, default=DEFAULT_CACHE, help="pasta de cache dos downloads")
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args(argv)

    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
    steps = [s for s in (args.only or STEPS) if s not in args.skip]
    today = now_brt().date()
    failures: list[str] = []
    cdi_daily: dict[date, float] | None = None

    def run(name: str, fn):
        t0 = time.time()
        log.info("── %s", name)
        try:
            payload = fn()
        except Exception as exc:  # keep going: other steps are independent
            log.exception("%s failed: %s", name, exc)
            failures.append(name)
            return
        write_json(args.out, name, payload)
        log.info("%s ok (%.0fs)", name, time.time() - t0)

    needs_cdi = any(s in steps for s in ("indicators", "funds", "etfs"))
    if needs_cdi:
        try:
            indicators, cdi_daily = bcb.collect(today)
        except Exception as exc:
            log.exception("Banco Central failed: %s", exc)
            failures.append("indicators")
        else:
            if "indicators" in steps:
                write_json(args.out, "indicators", indicators)
                log.info("indicators ok")

    if "tesouro" in steps:
        run("tesouro", lambda: tesouro.collect(args.cache))
    if "funds" in steps and cdi_daily:
        run("funds", lambda: cvm.collect(args.cache, today, cdi_daily))
    if "etfs" in steps and cdi_daily:
        run("etfs", lambda: b3.collect(args.cache, today, cdi_daily))
    if "banks" in steps:
        run("banks", lambda: banks.collect(read_json(args.out, "banks")))

    missing = [s for s in STEPS if not (args.out / f"{s}.json").exists()]
    if failures:
        log.warning("etapas com erro: %s (os arquivos anteriores foram mantidos)", ", ".join(failures))
    if missing:
        log.error("faltam arquivos para o site: %s", ", ".join(missing))
        return 1
    log.info("pronto! agora rode: cd web && npm run build")
    return 0 if not failures else 2


if __name__ == "__main__":
    sys.exit(main())
