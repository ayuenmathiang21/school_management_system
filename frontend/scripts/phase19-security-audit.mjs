import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, extname } from "node:path";

const root = new URL("..", import.meta.url).pathname;
const sourceRoot = join(root, "src");
const failures = [];
const warnings = [];

function walk(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    return entry.isDirectory() ? walk(path) : [path];
  });
}

const files = walk(sourceRoot).filter((file) => [".ts", ".tsx"].includes(extname(file)));
const source = files.map((file) => ({ file, text: readFileSync(file, "utf8") }));

const checks = [
  ["No unsafe HTML sinks", /dangerouslySetInnerHTML|\.innerHTML\s*=/, failures],
  ["No hard-coded secrets", /(SECRET_KEY|PRIVATE_KEY|BEGIN RSA PRIVATE KEY|(?:["'](?:password|passwd|pwd|secret|api[_-]?key|token)["']\s*[:=]|\b(?:password|passwd|pwd|secret|api[_-]?key|token)\s*=)\s*["'][^"']{6,})/i, failures],
  ["No console logging in application source", /console\.(log|debug|info|warn|error)\s*\(/, warnings],
  ["JWT tokens are not persisted in localStorage", /localStorage\.(getItem|setItem|removeItem)\(["'](?:access_token|refresh_token)/, failures],
];

for (const [name, pattern, target] of checks) {
  const matches = source.filter(({ text }) => pattern.test(text));
  if (matches.length) target.push(`${name}: ${matches.map(({ file }) => file.replace(root, "")).join(", ")}`);
}

const axiosSource = readFileSync(join(sourceRoot, "api/axios.ts"), "utf8");
if (!axiosSource.includes("sessionStorage")) failures.push("Token storage policy: sessionStorage is not configured.");
if (!axiosSource.includes("Authorization = `Bearer")) failures.push("Authorization header injection is missing.");

const envExample = readFileSync(join(root, ".env.example"), "utf8");
if (!envExample.includes("VITE_API_BASE_URL=")) failures.push(".env.example is missing VITE_API_BASE_URL.");

const gitignore = readFileSync(join(root, ".gitignore"), "utf8");
if (!gitignore.includes(".env") || !gitignore.includes("!.env.example")) failures.push("Local .env files are not protected by .gitignore.");

console.log("Phase 19 Security Audit");
console.log(`Source files scanned: ${files.length}`);
if (warnings.length) {
  console.log("Warnings:");
  warnings.forEach((item) => console.log(`- ${item}`));
}
if (failures.length) {
  console.error("Security audit failed:");
  failures.forEach((item) => console.error(`- ${item}`));
  process.exit(1);
}
console.log("Result: PASS");
