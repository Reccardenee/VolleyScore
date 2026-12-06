// Build the printable Italian user manual:
//   docs/manuale-utente.md  ->  docs/manuale-utente.pdf
//
// The intermediate HTML is written to docs/.build/ (git-ignored) so the
// Markdown stays the single editable source.
//
// Usage: npm run pdf   (from the docs/ folder)

import { mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { marked } from 'marked';
import { chromium } from 'playwright';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const docsDir = path.resolve(__dirname, '..');
const buildDir = path.join(docsDir, '.build');
const sourcePath = path.join(docsDir, 'manuale-utente.md');
const htmlPath = path.join(buildDir, 'manuale-utente.html');
const pdfPath = path.join(docsDir, 'manuale-utente.pdf');

const monthYear = new Intl.DateTimeFormat('it-IT', {
  month: 'long',
  year: 'numeric',
}).format(new Date());

function escapeHtml(value) {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function coverHtml() {
  return `
  <section class="cover">
    <div class="cover-top">
      <img class="cover-logo" src="../scorebug/static/icon.png" alt="">
      <div class="cover-brand">VolleyScore</div>
    </div>
    <div class="cover-main">
      <div class="cover-kicker">Manuale utente</div>
      <h1 class="cover-title">Il tabellone<br>in diretta,<br><span>senza pensieri.</span></h1>
      <p class="cover-sub">Guida pratica per chi gestisce il punteggio e per chi monta la diretta con OBS.</p>
    </div>
    <div class="cover-foot">
      <div class="cover-path">Percorso operatore &nbsp;·&nbsp; Percorso regia/OBS</div>
      <div class="cover-meta">Edizione 1.0 &nbsp;·&nbsp; ${escapeHtml(monthYear)}</div>
    </div>
  </section>`;
}

function pageCss() {
  return `
  :root {
    --ink: #1b2432;
    --muted: #5b6779;
    --navy: #142850;
    --blue: #1d4ed8;
    --gold: #c07a00;
    --line: #d7deea;
    --soft: #f4f7fc;
  }

  * { box-sizing: border-box; }

  html { background: #ffffff; }

  body {
    margin: 0;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    font-size: 10.5pt;
    line-height: 1.5;
    color: var(--ink);
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  /* ---------- Cover ---------- */
  .cover {
    height: 258mm;
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 18mm 16mm;
    margin: -4mm -2mm 0;
    border-radius: 4mm;
    color: #eef3ff;
    background:
      radial-gradient(circle at 82% 12%, rgba(29,78,216,.55), transparent 46%),
      radial-gradient(circle at 12% 88%, rgba(240,165,0,.22), transparent 50%),
      linear-gradient(150deg, #0d1730 0%, #142850 55%, #0a1222 100%);
  }
  .cover-top { display: flex; align-items: center; gap: 12px; }
  .cover-logo { width: 42px; height: 42px; object-fit: contain; filter: drop-shadow(0 4px 10px rgba(0,0,0,.4)); }
  .cover-brand { font-size: 15pt; font-weight: 700; letter-spacing: .6px; color: #ffffff; }
  .cover-main { margin-top: 10mm; }
  .cover-kicker {
    display: inline-block;
    font-size: 10pt;
    font-weight: 700;
    letter-spacing: 2.4px;
    text-transform: uppercase;
    color: #ffd98a;
    border-bottom: 2px solid rgba(240,165,0,.7);
    padding-bottom: 4px;
    margin-bottom: 8mm;
  }
  .cover-title {
    margin: 0;
    font-size: 34pt;
    line-height: 1.07;
    letter-spacing: -.6px;
    color: #ffffff;
    border: 0;
    page-break-before: avoid;
  }
  .cover-title span { color: #ffc24d; }
  .cover-sub {
    margin-top: 8mm;
    max-width: 135mm;
    font-size: 13pt;
    line-height: 1.5;
    color: #c3cee3;
  }
  .cover-foot {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 10mm;
    font-size: 9.5pt;
    color: #9fb0c9;
    border-top: 1px solid rgba(255,255,255,.18);
    padding-top: 5mm;
  }
  .cover-path { color: #dbe5f7; }

  /* ---------- Headings ---------- */
  h1 {
    page-break-before: always;
    margin: 0 0 6mm;
    padding: 0 0 3mm;
    font-size: 21pt;
    line-height: 1.15;
    color: var(--navy);
    border-bottom: 3px solid #f0a500;
  }
  h2 {
    margin: 5.5mm 0 2.4mm;
    font-size: 14pt;
    line-height: 1.25;
    color: var(--navy);
    page-break-after: avoid;
  }
  h3 {
    margin: 5mm 0 1.5mm;
    font-size: 11.3pt;
    color: #24365a;
    page-break-after: avoid;
  }
  h4 {
    margin: 4mm 0 1mm;
    font-size: 10.5pt;
    color: #24365a;
    page-break-after: avoid;
  }

  p { margin: 0 0 2.2mm; orphans: 3; widows: 3; }

  a { color: var(--blue); text-decoration: none; }

  ul, ol { margin: 0 0 3mm 5.5mm; padding: 0; }
  li { margin: 0 0 1.1mm; }
  li::marker { color: #8a97ab; }

  strong { color: #101827; }

  code {
    font-family: "Cascadia Mono", Consolas, monospace;
    font-size: 9pt;
    background: #edf2f9;
    border: 1px solid #dbe4ef;
    border-radius: 3px;
    padding: 0.5pt 3pt;
    color: #14315f;
  }

  /* ---------- Callouts ---------- */
  blockquote {
    margin: 4mm 0;
    padding: 3mm 4mm;
    background: #fff8e6;
    border-left: 4px solid #f0a500;
    border-radius: 0 3px 3px 0;
    page-break-inside: avoid;
  }
  blockquote p { margin: 0; font-size: 10pt; color: #5a4500; }
  blockquote p + p { margin-top: 1.5mm; }
  blockquote strong { color: #7a4d00; }

  /* ---------- Tables ---------- */
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 3mm 0 4mm;
    font-size: 9.3pt;
    page-break-inside: avoid;
  }
  th {
    background: #eaf1fb;
    color: var(--navy);
    text-align: left;
    font-weight: 700;
    padding: 2.2mm 2.6mm;
    border: 1px solid #c9d6e8;
  }
  td {
    padding: 2mm 2.6mm;
    border: 1px solid var(--line);
    vertical-align: top;
  }
  tr:nth-child(even) td { background: #fafcff; }
  td code, th code { white-space: nowrap; }

  /* ---------- Figures ---------- */
  figure {
    margin: 4mm 0 4.5mm;
    page-break-inside: avoid;
    text-align: center;
  }
  figure img {
    display: block;
    max-width: 100%;
    max-height: 150mm;
    margin: 0 auto;
    border: 1px solid #cfd9e8;
    border-radius: 2.5mm;
  }
  figcaption {
    margin-top: 1.8mm;
    font-size: 8.6pt;
    line-height: 1.4;
    color: var(--muted);
    text-align: center;
  }
  figure.wide img { max-height: 105mm; }
  figure.tall img { max-height: 185mm; }
  figure.compact img { max-height: 62mm; width: auto; }

  /* ---------- TOC ---------- */
  .toc {
    columns: 2;
    column-gap: 10mm;
    margin: 3mm 0 5mm;
    padding: 4mm 5mm;
    background: var(--soft);
    border: 1px solid #dbe4ef;
    border-radius: 3px;
    font-size: 9.4pt;
    line-height: 1.6;
  }
  .toc ul.toc-list { margin: 0; padding-left: 0; list-style: none; }
  .toc li { margin: 0 0 1mm; break-inside: avoid; }
  .toc .part {
    font-weight: 700;
    color: var(--navy);
    margin-top: 2.5mm;
    list-style: none;
    margin-left: 0;
  }

  .lead {
    font-size: 11pt;
    color: #33415c;
    margin-bottom: 3.5mm;
  }

  .page-break { page-break-before: always; }

  .checklist { list-style: none; margin-left: 0; }
  .checklist li { padding-left: 6mm; text-indent: -6mm; }
  .checklist li::before { content: "☐"; color: #8a97ab; margin-right: 2.5mm; }

  .small { font-size: 9pt; color: var(--muted); }
  `;
}

function htmlDocument(bodyHtml) {
  const baseHref = pathToFileURL(docsDir).href + '/';
  return `<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>Manuale utente VolleyScore</title>
<base href="${baseHref}">
<style>${pageCss()}</style>
</head>
<body>
${coverHtml()}
<main>
${bodyHtml}
</main>
</body>
</html>`;
}

async function main() {
  await mkdir(buildDir, { recursive: true });

  const markdown = await readFile(sourcePath, 'utf8');
  const bodyHtml = marked.parse(markdown, {
    gfm: true,
    breaks: false,
  });

  const html = htmlDocument(bodyHtml);
  await writeFile(htmlPath, html, 'utf8');

  const browser = await chromium.launch({ channel: 'msedge' });
  try {
    const page = await browser.newPage();
    await page.goto(pathToFileURL(htmlPath).href, { waitUntil: 'load' });
    await page.addStyleTag({
      content: 'html { background: #ffffff !important; }',
    });
    await page.evaluate(async () => {
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
      const images = Array.from(document.images);
      await Promise.all(
        images.map((img) =>
          img.complete
            ? Promise.resolve()
            : new Promise((resolve) => {
                img.addEventListener('load', resolve, { once: true });
                img.addEventListener('error', resolve, { once: true });
              })
        )
      );
    });

    const client = await page.context().newCDPSession(page);
    const footer = `
      <div style="width:100%;padding:0 16mm;font-family:'Segoe UI',system-ui,sans-serif;
        font-size:8px;color:#7b8798;display:flex;justify-content:space-between;">
        <span>VolleyScore · Manuale utente</span>
        <span>pagina <span class="pageNumber"></span> di <span class="totalPages"></span></span>
      </div>`;

    const printOptions = {
      printBackground: true,
      paperWidth: 8.27,
      paperHeight: 11.69,
      marginTop: 0.55,
      marginBottom: 0.62,
      marginLeft: 0.63,
      marginRight: 0.63,
      displayHeaderFooter: true,
      headerTemplate: '<div></div>',
      footerTemplate: footer,
      generateDocumentOutline: true,
    };

    let result;
    try {
      result = await client.send('Page.printToPDF', printOptions);
    } catch (error) {
      console.warn('PDF outline not supported, retrying without it:', error.message);
      delete printOptions.generateDocumentOutline;
      result = await client.send('Page.printToPDF', printOptions);
    }

    const pdf = Buffer.from(result.data, 'base64');
    await writeFile(pdfPath, pdf);

    const sizeMb = (pdf.length / (1024 * 1024)).toFixed(2);
    console.log(`\nManual written:\n  ${htmlPath}\n  ${pdfPath} (${sizeMb} MB)`);
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
