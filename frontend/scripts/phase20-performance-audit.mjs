import fs from "node:fs";
import path from "node:path";

const root = process.cwd();
const src = path.join(root, "src");
const routes = fs.readFileSync(path.join(src, "routes/AppRoutes.tsx"), "utf8");
const axios = fs.readFileSync(path.join(src, "api/axios.ts"), "utf8");
const resource = fs.readFileSync(path.join(src, "features/shared/pages/ResourceListPage.tsx"), "utf8");
const pkg = JSON.parse(fs.readFileSync(path.join(root, "package.json"), "utf8"));

const checks = [
  ["Route-level code splitting is enabled", /lazy\(\(\) => import\(/.test(routes)],
  ["Suspense loading boundary exists", /<Suspense fallback=/.test(routes)],
  ["GET response cache has a bounded TTL", /GET_CACHE_TTL_MS\s*=\s*15_000/.test(axios)],
  ["GET cache is invalidated after mutations", /invalidateGetCache\(\)/.test(axios)],
  ["Search input is debounced", /setDebouncedSearch\(search\.trim\(\)\)/.test(resource) && /setTimeout\(.*300/.test(resource.replace(/\n/g, " "))],
  ["Performance audit script is registered", pkg.scripts?.["performance:audit"] === "node scripts/phase20-performance-audit.mjs"],
  ["Build script remains TypeScript + Vite", pkg.scripts?.build === "tsc -b && vite build"],
];

let failed = 0;
for (const [label, passed] of checks) {
  console.log(`${passed ? "PASS" : "FAIL"} - ${label}`);
  if (!passed) failed++;
}
console.log(failed ? `\nPerformance audit failed: ${failed} check(s).` : "\nPerformance audit passed: all checks passed.");
process.exitCode = failed ? 1 : 0;
