import fs from "node:fs";
import path from "node:path";

const root = process.cwd();
const checks = [];
const read = (file) => fs.readFileSync(path.join(root, file), "utf8");
const exists = (file) => fs.existsSync(path.join(root, file));

function check(name, condition, detail = "") {
  checks.push({ name, ok: Boolean(condition), detail });
}

const pkg = JSON.parse(read("package.json"));
const vite = read("vite.config.ts");
const env = read("src/config/env.ts");
const dockerfile = read("Dockerfile");
const nginx = read("nginx.conf");
const gitignore = read(".gitignore");
const envExample = read(".env.production.example");
const index = read("index.html");

check("Production build script exists", pkg.scripts?.build === "tsc -b && vite build");
check("Deployment audit is registered", pkg.scripts?.["deployment:audit"] === "node scripts/phase21-deployment-audit.mjs");
check("Production sourcemaps are disabled", /sourcemap:\s*false/.test(vite));
check("Production CSS minification is enabled", /cssMinify:\s*true/.test(vite));
check("Production API URL is required", /import\.meta\.env\.PROD/.test(env) && /VITE_API_BASE_URL must be defined/.test(env));
check("Production environment example exists", exists(".env.production.example"));
check("Production example uses a non-local API URL", /VITE_API_BASE_URL=https:\/\//.test(envExample));
check("Docker build uses npm ci", /RUN npm ci/.test(dockerfile));
check("Docker build runs the production build", /RUN npm run build/.test(dockerfile));
check("Docker image has a health check", /HEALTHCHECK/.test(dockerfile));
check("Nginx supports React Router", /try_files \$uri \$uri\/ \/index\.html/.test(nginx));
check("Nginx caches hashed assets", /immutable/.test(nginx));
check("Nginx adds security headers", /X-Content-Type-Options/.test(nginx) && /X-Frame-Options/.test(nginx));
check("Local environment files remain ignored", /\.env\.\*/.test(gitignore) && /!\.env\.example/.test(gitignore));
check("Production page title uses configured app name", /%VITE_APP_NAME%/.test(index));

const failed = checks.filter((item) => !item.ok);
console.log("Phase 21 Production Deployment Audit");
for (const item of checks) console.log(`${item.ok ? "PASS" : "FAIL"} — ${item.name}`);
if (failed.length) {
  console.error(`\\nDeployment audit failed: ${failed.length} check(s).`);
  process.exit(1);
}
console.log("\\nDeployment audit passed: all checks passed.");
