// Project lint: no console.log and no `var` in src/.
import { readdirSync, readFileSync } from "node:fs";

let bad = 0;
for (const f of readdirSync("src")) {
  readFileSync(`src/${f}`, "utf8").split("\n").forEach((line, i) => {
    if (/console\.log|\bvar\s/.test(line)) {
      console.error(`src/${f}:${i + 1}: ${line.trim()}`);
      bad++;
    }
  });
}
process.exit(bad ? 1 : 0);
