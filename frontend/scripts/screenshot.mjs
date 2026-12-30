/**
 * Capture full-page screenshots of the 4 app pages (plus the login screen)
 * for the project report / PPT. Uses the system Microsoft Edge — no browser
 * download needed.
 *
 *   node scripts/screenshot.mjs
 *
 * Output: docs/screenshots/*.png
 */
import { mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';

const BASE = process.env.APP_URL || 'http://localhost:5173';
const OUT = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'docs', 'screenshots');
mkdirSync(OUT, { recursive: true });

const FAKE_USER = { id: 'demo-user', email: 'demo@educonnect.app' };

const PAGES = [
  { route: '/overview', file: '1_overview.png', auth: true },
  { route: '/', file: '2_institution_analysis.png', auth: true },
  { route: '/compare', file: '3_compare.png', auth: true },
  { route: '/analyze', file: '4_analyze.png', auth: true },
  { route: '/login', file: '5_login.png', auth: false },
];

const browser = await chromium.launch({ channel: 'msedge', headless: true });

for (const { route, file, auth } of PAGES) {
  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    deviceScaleFactor: 1.5,
  });
  if (auth) {
    await context.addInitScript(
      ([token, user]) => {
        localStorage.setItem('absa_token', token);
        localStorage.setItem('absa_user', user);
      },
      ['preview-token', JSON.stringify(FAKE_USER)],
    );
  }
  const page = await context.newPage();
  await page.goto(BASE + route, { waitUntil: 'networkidle', timeout: 45000 });
  await page.waitForTimeout(1800); // let recharts animate/finish layout
  await page.screenshot({ path: join(OUT, file), fullPage: true });
  console.log('saved', join(OUT, file));
  await context.close();
}

await browser.close();
console.log('done ->', OUT);
