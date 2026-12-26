import fs from 'node:fs';
import path from 'node:path';

const root = process.cwd();
const failures = [];
const checks = [];
const pass = (name) => checks.push(`PASS — ${name}`);
const fail = (name) => { checks.push(`FAIL — ${name}`); failures.push(name); };
const exists = (p) => fs.existsSync(path.join(root, p));
const read = (p) => fs.readFileSync(path.join(root, p), 'utf8');

console.log('# Phase 22 Final System Audit');
console.log(`Generated: ${new Date().toISOString()}\n`);

for (const p of ['package.json','tsconfig.json','vite.config.ts','src/main.tsx','src/App.tsx','src/routes/AppRoutes.tsx','src/api/axios.ts','src/constants/permissions.ts','README.md']) {
  exists(p) ? pass(`Required project file exists: ${p}`) : fail(`Missing required project file: ${p}`);
}

const pkg = JSON.parse(read('package.json'));
for (const script of ['dev','build','lint','qa','security:audit','performance:audit','deployment:audit']) {
  pkg.scripts?.[script] ? pass(`npm script exists: ${script}`) : fail(`npm script missing: ${script}`);
}

const routes = read('src/routes/AppRoutes.tsx');
const routeChecks = [
  '/dashboard','/students','/parents','/teachers','/academics/departments',
  '/attendance/sessions','/examinations','/fees/invoices','/reports',
  '/notifications','/users','/settings','/profile','/change-password'
];
for (const r of routeChecks) routes.includes(`path="${r}"`) ? pass(`Application route exists: ${r}`) : fail(`Application route missing: ${r}`);

const perms = read('src/constants/permissions.ts');
for (const p of ['STUDENTS','TEACHERS','ACADEMICS','ATTENDANCE','EXAMINATIONS','FEES','REPORTS','USERS']) {
  perms.includes(`${p}:`) ? pass(`Permission constant exists: ${p}`) : fail(`Permission constant missing: ${p}`);
}

const css = read('src/index.css');
css.includes('@media') ? pass('Responsive media queries remain present') : fail('Responsive media queries missing');
css.includes('prefers-reduced-motion') ? pass('Reduced-motion support remains present') : fail('Reduced-motion support missing');

const env = read('.env.production.example');
env.includes('VITE_API_BASE_URL=') && !env.includes('http://localhost') ? pass('Production API URL is environment-configured') : fail('Production API URL configuration is invalid');

const gitignore = read('.gitignore');
gitignore.includes('.env') ? pass('Environment files are ignored') : fail('Environment files are not protected by .gitignore');

const nginx = read('nginx.conf');
for (const token of ['try_files $uri $uri/ /index.html;', 'X-Content-Type-Options', 'X-Frame-Options']) {
  nginx.includes(token) ? pass(`Nginx production configuration contains: ${token}`) : fail(`Nginx configuration missing: ${token}`);
}

const docs = ['PHASE18-TESTING.md','PHASE19-SECURITY-AUDIT.md','PHASE20-PERFORMANCE.md','PHASE21-PRODUCTION-DEPLOYMENT.md','PHASE22-FINAL-AUDIT.md'];
for (const d of docs) exists(d) ? pass(`Phase documentation exists: ${d}`) : fail(`Phase documentation missing: ${d}`);

// Confirm the prior automated audits are still available for regression verification.
for (const s of ['scripts/phase18-qa.mjs','scripts/phase19-security-audit.mjs','scripts/phase20-performance-audit.mjs','scripts/phase21-deployment-audit.mjs']) {
  exists(s) ? pass(`Regression audit exists: ${s}`) : fail(`Regression audit missing: ${s}`);
}

console.log(checks.join('\n'));
console.log(`\nFinal audit result: ${failures.length ? 'FAIL' : 'PASS'}`);
if (failures.length) process.exit(1);
