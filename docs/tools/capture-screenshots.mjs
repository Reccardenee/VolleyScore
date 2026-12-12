// Capture the screenshots used by the Italian user manual.
//
// It starts an isolated VolleyScore instance (own port, config and log folder)
// so the real config.json, logs/ and uploads/ are never touched.
//
// Usage: npm run shots   (from the docs/ folder)

import { spawn, spawnSync } from 'node:child_process';
import { mkdir, readFile, writeFile, rm } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const docsDir = path.resolve(__dirname, '..');
const repoRoot = path.resolve(docsDir, '..');
const buildDir = path.join(docsDir, '.build');
const shotsDir = path.join(docsDir, 'assets', 'manuale');
const configPath = path.join(buildDir, 'demo-config.json');
const logDir = path.join(buildDir, 'logs');
const PORT = 8141;
const BASE = `http://127.0.0.1:${PORT}`;
const python = path.join(repoRoot, '.venv', 'Scripts', 'python.exe');
const serverScript = path.join(repoRoot, 'scorebug', 'server.py');

const DARK_BACKDROP = `
  html {
    background: radial-gradient(circle at 50% 28%, #2b3648 0%, #151b28 68%, #0d121c 100%) !important;
  }
`;

const NO_ANIMATION = `
  *, *::before, *::after {
    animation: none !important;
    transition: none !important;
    caret-color: transparent !important;
  }
`;

function logoDataUri(initials, bg, fg = '#ffffff') {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">
    <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="${bg}"/><stop offset="1" stop-color="#0b1220"/>
    </linearGradient></defs>
    <circle cx="60" cy="60" r="56" fill="url(#g)" stroke="${fg}" stroke-width="4"/>
    <text x="60" y="75" font-family="Arial, Helvetica, sans-serif" font-size="40"
      font-weight="bold" fill="${fg}" text-anchor="middle">${initials}</text>
  </svg>`;
  return `data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}`;
}

async function waitForServer(timeoutMs = 60000) {
  const started = Date.now();
  while (Date.now() - started < timeoutMs) {
    try {
      const response = await fetch(`${BASE}/current`);
      if (response.ok) return;
    } catch {
      // server not up yet
    }
    await new Promise((resolve) => setTimeout(resolve, 400));
  }
  throw new Error('VolleyScore demo server did not start in time');
}

async function main() {
  if (!existsSync(python)) {
    throw new Error(`Python venv not found: ${python}`);
  }

  await mkdir(buildDir, { recursive: true });
  await mkdir(logDir, { recursive: true });
  await mkdir(shotsDir, { recursive: true });

  const demo = JSON.parse(await readFile(path.join(__dirname, 'demo-config.json'), 'utf8'));
  demo.homeLogo = logoDataUri('LB', '#1d4ed8');
  demo.awayLogo = logoDataUri('AR', '#dc2626');
  demo.timerStarted = true;
  demo.timerPaused = false;
  demo.timerStartTimestamp = Date.now() / 1000;
  demo.accumulatedTime = 1342; // 22:22 on the clock
  await writeFile(configPath, JSON.stringify(demo, null, 4), 'utf8');

  const server = spawn(python, [serverScript], {
    cwd: path.join(repoRoot, 'scorebug'),
    windowsHide: true,
    env: {
      ...process.env,
      VOLLEYSCORE_PORT: String(PORT),
      VOLLEYSCORE_CONFIG: configPath,
      VOLLEYSCORE_LOG_DIR: logDir,
      PYTHONUNBUFFERED: '1',
    },
    stdio: ['ignore', 'pipe', 'pipe'],
  });

  server.stdout.on('data', (data) => process.stdout.write(`[server] ${data}`));
  server.stderr.on('data', (data) => process.stderr.write(`[server] ${data}`));

  let browser;
  try {
    // Use the Microsoft Edge already installed on Windows instead of
    // downloading a separate Chromium build for the docs tooling.
    browser = await chromium.launch({ channel: 'msedge' });
    await waitForServer();

    const context = await browser.newContext({
      viewport: { width: 1440, height: 1250 },
      deviceScaleFactor: 1.5,
      colorScheme: 'dark',
    });
    const page = await context.newPage();
    await page.goto(`${BASE}/control_panel`, { waitUntil: 'networkidle' });
    await page.evaluate(() => {
      if (typeof setLang === 'function') setLang('it');
    });
    await page.addStyleTag({ content: NO_ANIMATION });
    await page.waitForTimeout(1200);

    // --- Annotated Match tab (top of the page, badges added in-page) -------
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.evaluate(() => {
      const badge = (number, element, position = 'tl') => {
        if (!element) return;
        const rect = element.getBoundingClientRect();
        const el = document.createElement('div');
        el.className = '__shot_badge';
        el.textContent = String(number);
        let top = rect.top + 8;
        let left = rect.left + 8;
        if (position === 'tr') left = rect.right - 38;
        if (position === 'out-left') left = rect.left - 38;
        if (position === 'out-top') top = rect.top - 38;
        el.style.cssText = [
          'position:fixed',
          `top:${Math.round(top)}px`,
          `left:${Math.round(left)}px`,
          'width:30px',
          'height:30px',
          'border-radius:50%',
          'background:#f0a500',
          'color:#141414',
          'font:700 17px/30px system-ui,sans-serif',
          'text-align:center',
          'border:2px solid #ffffff',
          'box-shadow:0 2px 8px rgba(0,0,0,.45)',
          'z-index:99999',
        ].join(';');
        document.body.appendChild(el);
      };

      const cardOf = (selector) => document.querySelector(selector)?.closest('.card');
      const teamOf = (inputId) => document.querySelector(inputId)?.closest('.team-score-control');

      badge(1, teamOf('#homeScore'), 'tl');
      badge(2, teamOf('#awayScore'), 'tr');
      badge(3, document.querySelector('.possession-row'), 'out-left');
      badge(4, cardOf('#overlayToggleSets'), 'tr');
      badge(5, cardOf('#timerDisplay'), 'tr');
      badge(6, cardOf('#homeTimeoutDots'), 'tr');
    });
    await page.screenshot({ path: path.join(shotsDir, 'pannello-match.png') });
    await page.reload({ waitUntil: 'networkidle' });
    await page.addStyleTag({ content: NO_ANIMATION });
    await page.waitForTimeout(700);

    // --- Individual Match cards -------------------------------------------
    await page.locator('#tab-match .cards-2col').first().screenshot({
      path: path.join(shotsDir, 'pannello-timer-timeout.png'),
    });
    await page.locator('#tab-match .cards-2col').nth(1).screenshot({
      path: path.join(shotsDir, 'pannello-storico.png'),
    });

    // --- Teams tab ---------------------------------------------------------
    await page.click('.tab-btn[data-tab="teams"]');
    await page.waitForTimeout(500);
    await page.locator('.team-settings').screenshot({
      path: path.join(shotsDir, 'pannello-squadre.png'),
    });

    // --- Settings tab: PIN + theme cards together -------------------------
    await page.click('.tab-btn[data-tab="settings"]');
    await page.waitForTimeout(500);
    await page.evaluate(() => {
      const tab = document.querySelector('#tab-settings');
      const cards = Array.from(tab.querySelectorAll(':scope > .card'));
      const wrap = document.createElement('div');
      wrap.id = '__settings_shot';
      wrap.style.cssText = 'background:#1a1a2e;padding:18px;';
      tab.insertBefore(wrap, cards[0]);
      wrap.appendChild(cards[0]);
      wrap.appendChild(cards[1]);
    });
    await page.locator('#__settings_shot').screenshot({
      path: path.join(shotsDir, 'pannello-impostazioni.png'),
    });
    await page.reload({ waitUntil: 'networkidle' });
    await page.evaluate(() => {
      if (typeof setLang === 'function') setLang('it');
    });

    // --- Substitution: one on air, then the panel card ---------------------
    // The lineup is left alone (updateLineup=false) so the teams screenshot
    // and the formation overlay keep showing the same six players.
    await page.click('.tab-btn[data-tab="match"]');
    await page.request.post(`${BASE}/substitution_control`, {
      form: {
        action: 'trigger',
        team: 'home',
        type: 'temporary',
        outName: 'Esposito',
        inName: 'De Luca',
        slot: '4',
        duration: '0',
        updateLineup: 'false',
      },
    });
    await page.waitForTimeout(1200);
    await page.locator('#substitutionCard').screenshot({
      path: path.join(shotsDir, 'pannello-sostituzione.png'),
    });

    // --- Export page -------------------------------------------------------
    const exportPage = await context.newPage();
    await exportPage.setViewportSize({ width: 900, height: 760 });
    await exportPage.goto(`${BASE}/export_match`, { waitUntil: 'networkidle' });
    await exportPage.addStyleTag({ content: NO_ANIMATION });
    await exportPage.screenshot({
      path: path.join(shotsDir, 'pagina-export.png'),
    });
    await exportPage.close();

    // --- Integrated guide page --------------------------------------------
    const guidePage = await context.newPage();
    await guidePage.setViewportSize({ width: 1100, height: 900 });
    await guidePage.goto(`${BASE}/guide`, { waitUntil: 'networkidle' });
    await guidePage.evaluate(() => {
      if (typeof setLang === 'function') setLang('it');
    });
    await guidePage.addStyleTag({ content: NO_ANIMATION });
    await guidePage.waitForTimeout(500);
    await guidePage.screenshot({ path: path.join(shotsDir, 'pagina-guida.png') });
    await guidePage.close();

    // --- Overlays ----------------------------------------------------------
    const overlays = [
      ['overlay-scorebug.png', '/', 1050, 300],
      ['overlay-set.png', '/scorebug_sets', 1050, 350],
      ['overlay-timer.png', '/match_timer', 400, 200],
      ['overlay-timeout.png', '/timeouts', 550, 300],
      ['overlay-storico.png', '/score_history', 450, 350],
      ['overlay-sostituzione.png', '/substitution', 900, 340],
      ['overlay-formazioni.png', '/dual_formation', 1920, 1080],
    ];
    for (const [filename, url, width, height] of overlays) {
      const overlayPage = await context.newPage();
      await overlayPage.setViewportSize({ width, height });
      await overlayPage.goto(`${BASE}${url}`, { waitUntil: 'networkidle' });
      // The main scorebug ships with a grey page background; the manual
      // documents the one-line OBS custom CSS that makes it transparent.
      const transparentBody = url === '/' ? 'body { background: transparent !important; }' : '';
      await overlayPage.addStyleTag({ content: DARK_BACKDROP + transparentBody });
      await overlayPage.waitForTimeout(1600);
      await overlayPage.screenshot({ path: path.join(shotsDir, filename) });
      await overlayPage.close();
    }

    // --- "How it fits in the broadcast" diagram ---------------------------
    const diagram = await context.newPage();
    await diagram.setViewportSize({ width: 1500, height: 820 });
    await diagram.setContent(diagramHtml());
    await diagram.addStyleTag({ content: NO_ANIMATION });
    await diagram.waitForTimeout(300);
    await diagram.screenshot({ path: path.join(shotsDir, 'schema-diretta.png') });
    await diagram.close();

    console.log(`\nScreenshots written to ${shotsDir}`);
  } finally {
    if (browser) await browser.close();
    if (server.pid) {
      try {
        server.kill();
      } catch {
        // ignore
      }
      spawnSync('taskkill', ['/pid', String(server.pid), '/T', '/F'], {
        windowsHide: true,
        stdio: 'ignore',
      });
    }
    await rm(logDir, { recursive: true, force: true });
  }
}

function diagramHtml() {
  return `<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; width: 1500px; height: 820px; padding: 46px 54px;
    font-family: "Segoe UI", system-ui, sans-serif; color: #eef2ff;
    background: radial-gradient(circle at 50% 18%, #23304a 0%, #111827 62%, #0b1120 100%);
  }
  h1 { margin: 0 0 10px; font-size: 34px; letter-spacing: .3px; }
  .sub { margin: 0 0 36px; color: #aab4c8; font-size: 18px; }
  .flow { display: flex; align-items: stretch; gap: 18px; }
  .col { display: flex; flex-direction: column; gap: 14px; }
  .box {
    border: 1px solid #3c4b68; border-radius: 16px; padding: 20px 24px;
    background: linear-gradient(160deg, rgba(58,74,104,.55), rgba(25,33,50,.9));
    box-shadow: 0 10px 28px rgba(0,0,0,.28);
  }
  .regia { width: 430px; border-color: #4a90e2; }
  .regia .label { color: #8ec2ff; font-size: 14px; font-weight: 700; letter-spacing: 1.6px; text-transform: uppercase; margin-bottom: 14px; }
  .chip { background: #16233b; border: 1px solid #334763; border-radius: 12px; padding: 12px 16px; margin-top: 10px; font-size: 20px; font-weight: 600; }
  .chip small { display: block; font-size: 13px; font-weight: 400; color: #9fb0c9; margin-top: 3px; }
  .arrow { align-self: center; color: #f0a500; font-size: 42px; line-height: 1; padding: 0 2px; }
  .mid { width: 300px; align-self: center; text-align: center; font-size: 20px; font-weight: 600; }
  .mid small, .public small { display: block; font-size: 14px; font-weight: 400; color: #9fb0c9; margin-top: 6px; }
  .public { width: 250px; align-self: center; text-align: center; font-size: 22px; font-weight: 700; border-color: #f0a500; }
  .lan { display: flex; align-items: center; gap: 20px; margin-top: 34px; }
  .phone { width: 300px; text-align: center; font-size: 19px; font-weight: 600; border-style: dashed; border-color: #8ec2ff; }
  .phone small { display: block; font-size: 14px; font-weight: 400; color: #9fb0c9; margin-top: 5px; }
  .wifi { color: #8ec2ff; font-size: 17px; font-weight: 600; }
  .wifi span { display: block; font-size: 13px; font-weight: 400; color: #9fb0c9; margin-top: 4px; }
  .note {
    margin-top: 30px; padding: 16px 22px; border-radius: 12px;
    background: rgba(240,165,0,.12); border: 1px solid rgba(240,165,0,.45);
    color: #ffd98a; font-size: 16px;
  }
</style>
</head>
<body>
  <h1>Come si inserisce VolleyScore nella diretta</h1>
  <p class="sub">Il tabellone gira sul PC della regia e OBS lo mostra in sovrimpressione.</p>

  <div class="flow">
    <div class="box regia">
      <div class="label">PC della regia</div>
      <div class="chip">VolleyScore<small>server.exe + pannello nel browser</small></div>
      <div class="chip">OBS Studio<small>overlay e scena della diretta</small></div>
    </div>
    <div class="arrow">&#8594;</div>
    <div class="box mid">Piattaforma di streaming<small>YouTube, Twitch, Facebook...</small></div>
    <div class="arrow">&#8594;</div>
    <div class="box public">Pubblico<small>vede la partita con il punteggio</small></div>
  </div>

  <div class="lan">
    <div class="box phone">Telefono o tablet<small>pannello di controllo</small></div>
    <div class="wifi">&#8597; Wi-Fi della stessa rete<span>nessun cavo, nessun account</span></div>
  </div>

  <div class="note">Tutto resta nella rete locale: il tabellone funziona anche senza internet. Serve internet solo per trasmettere la diretta.</div>
</body>
</html>`;
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
