# VolleyScore docs tooling

The user manual is written in Italian in [`manuale-utente.md`](manuale-utente.md) and shipped as
[`manuale-utente.pdf`](manuale-utente.pdf). Screenshots live in [`assets/manuale/`](assets/manuale/).

Everything here is optional maintenance tooling: you can edit the Markdown by hand and rebuild only
the PDF.

## Requirements

- Node.js 18+
- Microsoft Edge installed (the scripts launch Edge through Playwright's `channel: 'msedge'`, so no
  extra browser download is needed)
- The project virtualenv at `.venv/` (used to start a throwaway demo server for the screenshots)

## Commands

Run from this `docs/` folder:

```powershell
npm.cmd install          # once
npm.cmd run shots        # regenerate every screenshot from a demo instance
npm.cmd run pdf          # rebuild manuale-utente.pdf
npm.cmd run build        # shots + pdf
```

## How it works

- `tools/capture-screenshots.mjs` starts `scorebug/server.py` on port `8141` with an isolated config
  (`tools/demo-config.json`) and isolated log folder, both under `.build/`. It never touches the real
  `scorebug/config.json`, `scorebug/logs/` or `scorebug/uploads/`. The demo teams are "Leoni Blu" and
  "Aquile Rosse".
- `tools/build-pdf.mjs` renders the Markdown with `marked`, applies the print stylesheet, and prints
  the result to PDF with Chromium's `Page.printToPDF` (A4, page numbers in the footer, PDF outline).
  The intermediate HTML is written to `.build/` and is git-ignored.

## Editing the manual

- Keep the two reading paths intact: operator (Part 2) and OBS/direction (Part 3).
- Screenshots are referenced with relative paths such as `assets/manuale/pannello-match.png`.
- Callouts use blockquotes that start with `**In pratica.**`, `**Attenzione.**` or `**Consiglio.**`.
- Raw HTML blocks (`<figure>`, `<ul class="checklist">`, the TOC) are passed through as-is, so inside
  them write HTML (`<strong>`, `<code>`), not Markdown.
