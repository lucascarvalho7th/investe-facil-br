// All data is bundled at build time (no network at runtime): run `python update.py` to refresh it.
import indicatorsJson from "./generated/indicators.json";
import tesouroJson from "./generated/tesouro.json";
import fundsJson from "./generated/funds.json";
import etfsJson from "./generated/etfs.json";
import banksJson from "./generated/banks.json";
import type { BanksFile, EtfsFile, FundsFile, IndicatorsFile, TesouroFile } from "./types";

export const indicators = indicatorsJson as unknown as IndicatorsFile;
export const tesouro = tesouroJson as unknown as TesouroFile;
export const funds = fundsJson as unknown as FundsFile;
export const etfs = etfsJson as unknown as EtfsFile;
export const banks = banksJson as unknown as BanksFile;
