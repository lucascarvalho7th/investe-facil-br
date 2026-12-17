// Fails early with a clear message when the data files have not been generated yet.
import { existsSync } from "node:fs";

const files = ["indicators", "tesouro", "funds", "etfs", "banks"];
const missing = files.filter((f) => !existsSync(new URL(`../src/data/generated/${f}.json`, import.meta.url)));
if (missing.length) {
  console.error(`\nFaltam dados: ${missing.join(", ")}.\nRode antes, na raiz do repositório:  python update.py\n`);
  process.exit(1);
}
