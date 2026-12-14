// Project type rule: every exported function declares its parameter and return types.
import { readdirSync, readFileSync } from "node:fs";

let bad = 0;
for (const f of readdirSync("src")) {
  const text = readFileSync(`src/${f}`, "utf8");
  for (const m of text.matchAll(/export function (\w+)\(([^)]*)\)\s*(:?)/g)) {
    const untyped = m[2].split(",").map((p) => p.trim()).filter((p) => p && !p.includes(":"));
    if (untyped.length || !m[3]) {
      console.error(`src/${f}: ${m[1]} needs parameter and return types`);
      bad++;
    }
  }
}
process.exit(bad ? 1 : 0);
