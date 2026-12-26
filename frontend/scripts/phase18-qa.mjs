import fs from 'node:fs';
import path from 'node:path';

const root = process.cwd();
const failures = [];
const checks = [];

function check(name, condition, detail = '') {
  checks.push({ name, passed: Boolean(condition), detail });
  if (!condition) failures.push(`${name}${detail ? ` — ${detail}` : ''}`);
}
function exists(rel) { return fs.existsSync(path.join(root, rel)); }
function read(rel) { return fs.readFileSync(path.join(root, rel), 'utf8'); }
function walk(dir) {
  const out = [];
  for (const entry of fs.readdirSync(path.join(root, dir), { withFileTypes: true })) {
    const rel = path.join(dir, entry.name);
    if (entry.isDirectory() && !['node_modules', '.git', 'dist'].includes(entry.name)) out.push(...walk(rel));
    else if (entry.isFile()) out.push(rel);
  }
  return out;
}

check('package.json exists', exists('package.json'));
check('TypeScript config exists', exists('tsconfig.app.json'));
check('Vite config exists', exists('vite.config.ts'));
check('Environment example exists', exists('.env.example'));
check('Responsive stylesheet exists', exists('src/index.css'));
check('API endpoint registry exists', exists('src/api/endpoints.ts'));
check('Authorization constants exist', exists('src/constants/permissions.ts'));
check('Route configuration exists', exists('src/routes/AppRoutes.tsx'));

const routes = read('src/routes/AppRoutes.tsx');
const endpoints = read('src/api/endpoints.ts');
const css = read('src/index.css');
const pkg = JSON.parse(read('package.json'));
const allSource = walk('src').filter(f => /\.(ts|tsx|css)$/.test(f)).map(read).join('\n');

const expectedRoutes = [
  '/dashboard', '/students', '/parents', '/teachers', '/academics/departments',
  '/attendance/sessions', '/examinations', '/fees/invoices', '/reports',
  '/notifications', '/users', '/settings', '/profile', '/change-password'
];
for (const route of expectedRoutes) check(`Route ${route}`, routes.includes(`path="${route}"`));

const expectedEndpointGroups = ['students:', 'teachers:', 'academics:', 'attendance:', 'examinations:', 'fees:'];
for (const group of expectedEndpointGroups) check(`Endpoint group ${group.slice(0,-1)}`, endpoints.includes(group));

for (const permission of ['STUDENTS', 'TEACHERS', 'ACADEMICS', 'ATTENDANCE', 'EXAMINATIONS', 'FEES', 'REPORTS', 'USERS']) {
  check(`Permission ${permission}`, allSource.includes(`PERMISSIONS.${permission}`) || read('src/constants/permissions.ts').includes(permission));
}

check('Responsive media queries exist', /@media\s*\(/.test(css));
check('Reduced-motion support exists', /prefers-reduced-motion/.test(css));
check('Touch-target support exists', /pointer\s*:\s*coarse/.test(css) || /min-height\s*:\s*44px/.test(css));
check('Mobile viewport overflow is controlled', /overflow-x\s*:\s*hidden/.test(css) || /overflow-x\s*:\s*auto/.test(css));
check('Mobile form font-size protection exists', /font-size\s*:\s*16px/.test(css));

check('Build script exists', typeof pkg.scripts?.build === 'string');
check('Lint script exists', typeof pkg.scripts?.lint === 'string');
check('QA script is registered', typeof pkg.scripts?.qa === 'string');
check('API host is environment-configurable', /VITE_API_BASE_URL/.test(read('.env.example')) && /rawApiBaseUrl/.test(read('src/config/env.ts')));
check('No password values rendered from source constants', !/password\s*[:=]\s*["'][^"']+["']/.test(allSource));

const routeMatches = [...routes.matchAll(/path="([^"]+)"/g)].map(m => m[1]);
const duplicates = routeMatches.filter((r, i) => routeMatches.indexOf(r) !== i);
check('No duplicate literal routes', duplicates.length === 0, duplicates.join(', '));

const report = [
  '# Phase 18 QA Smoke Test',
  '',
  `Generated: ${new Date().toISOString()}`,
  '',
  ...checks.map(c => `- ${c.passed ? 'PASS' : 'FAIL'} — ${c.name}${c.detail ? ` (${c.detail})` : ''}`),
  '',
  `Result: ${failures.length ? 'FAIL' : 'PASS'}`,
  failures.length ? `Failures: ${failures.join('; ')}` : 'All static smoke checks passed.'
].join('\n');
fs.writeFileSync(path.join(root, 'PHASE18-QA-RESULTS.md'), report);
console.log(report);
if (failures.length) process.exit(1);
