const { test, expect } = require('@playwright/test');
const { openPanel, getState, expectState } = require('./helpers');

const LINEUP = {
  homeName: 'Ribera',
  awayName: 'Sciacca',
  homeP1: 'Rossi',
  homeP2: 'Bianchi',
  homeP3: 'Verdi',
  homeP4: 'Esposito',
  homeP5: 'Russo',
  homeP6: 'Ferrari',
};

async function setup(page) {
  await page.request.post('/reset_config');
  await page.request.post('/update', { form: LINEUP });
}

test('a substitution made in the panel goes on air, updates the lineup and fades out by itself', async ({ page, context }) => {
  await setup(page);
  await openPanel(page);

  const overlay = await context.newPage();
  await overlay.goto('/substitution');
  const card = overlay.locator('#subCard');
  await expect(card).toHaveClass(/hidden/);

  // Position 4 leaves, a new player comes on; the graphic stays 2 seconds
  await expect(page.locator('#subOut option').nth(3)).toHaveText('Pos 4 · Esposito');
  await page.locator('#subOut').selectOption('4');
  await page.locator('#subIn').fill('De Luca');
  await page.locator('#subDuration').fill('2');
  await page.getByRole('button', { name: 'Show graphic' }).click();

  await expect(card).not.toHaveClass(/hidden/);
  await expect(overlay.locator('#subInName')).toHaveText('De Luca');
  await expect(overlay.locator('#subOutName')).toHaveText('Esposito');
  await expect(overlay.locator('#subTeamName')).toHaveText('Ribera');
  // No type column, and the logo's own background fills the whole left column
  await expect(overlay.locator('.sub-type')).toHaveCount(0);
  await expect(overlay.locator('#subLogoColumn')).toHaveCSS('background-color', /^rgb\(/);

  // The lineup follows: state, panel list and the formation overlay
  await expectState(page.request, { homePlayers: ['Rossi', 'Bianchi', 'Verdi', 'De Luca', 'Russo', 'Ferrari'] });
  await expect(page.locator('#subOut option').nth(3)).toHaveText('Pos 4 · De Luca');
  const formation = await context.newPage();
  await formation.goto('/dual_formation');
  await expect(formation.locator('#home-p4')).toHaveText('De Luca');
  await formation.close();

  // The form is ready for the next one, and the log shows this one
  await expect(page.locator('#subIn')).toHaveValue('');
  await expect(page.locator('#subLog li').first()).toContainText('De Luca');
  await expect(page.locator('#subSummary')).toContainText('Ribera 1');

  // Fades out on its own
  await expect(card).toHaveClass(/hidden/, { timeout: 6000 });
  expect((await getState(page.request)).substitution.visible).toBe(false);
  await overlay.close();
});

test('a second substitution replaces the one on air, away team and permanent', async ({ page, context }) => {
  await setup(page);
  await openPanel(page);
  const overlay = await context.newPage();
  await overlay.goto('/substitution');
  const card = overlay.locator('#subCard');

  await page.request.post('/substitution_control', {
    form: { action: 'trigger', team: 'home', type: 'temporary', outName: 'Esposito', inName: 'De Luca', slot: '4', duration: '0' },
  });
  await expect(overlay.locator('#subInName')).toHaveText('De Luca');
  await expect(card).not.toHaveClass(/hidden/);

  await page.locator('#subTeamAway').click();
  await page.locator('#subOut').selectOption('3'); // the away lineup is empty: type the name
  await page.locator('#subOutName').fill('Montalbano');
  await page.locator('#subIn').fill('Di Stefano');
  await page.getByRole('button', { name: 'Permanent' }).click();
  await page.locator('#subDuration').fill('0');
  await page.getByRole('button', { name: 'Show graphic' }).click();

  await expect(overlay.locator('#subInName')).toHaveText('Di Stefano');
  await expect(overlay.locator('#subOutName')).toHaveText('Montalbano');
  await expect(overlay.locator('#subTeamName')).toHaveText('Sciacca');
  await expect(overlay.locator('#subLogoColumn')).toHaveCSS('background-color', /^rgb\(/);
  await expect(card).not.toHaveClass(/hidden/);
  await expectState(page.request, { awayPlayers: ['', '', 'Di Stefano', '', '', ''] });
  await overlay.close();
});

test('Return brings a temporary substitute off again, once', async ({ page, context }) => {
  await setup(page);
  await page.request.post('/substitution_control', {
    form: { action: 'trigger', team: 'home', type: 'temporary', outName: 'Esposito', inName: 'De Luca', slot: '4', duration: '0' },
  });
  await page.request.post('/substitution_control', {
    form: { action: 'trigger', team: 'home', type: 'permanent', outName: 'Rossi', inName: 'Neri', slot: '1', duration: '0' },
  });
  await openPanel(page);

  // Only the temporary one offers Return
  await expect(page.locator('#subLog li')).toHaveCount(2);
  await expect(page.locator('#subLog').getByRole('button', { name: /Return/ })).toHaveCount(1);

  const overlay = await context.newPage();
  await overlay.goto('/substitution');
  await page.locator('#subLog').getByRole('button', { name: /Return/ }).click();

  await expect(overlay.locator('#subInName')).toHaveText('Esposito');
  await expect(overlay.locator('#subOutName')).toHaveText('De Luca');
  await expectState(page.request, { homePlayers: ['Neri', 'Bianchi', 'Verdi', 'Esposito', 'Russo', 'Ferrari'] });
  await expect(page.locator('#subLog').getByRole('button', { name: /Return/ })).toHaveCount(0);
  await expect(page.locator('#subLog li')).toHaveCount(3);
  await overlay.close();
});

test('Ctrl+5 takes the graphic off air and brings the last one back', async ({ page, context }) => {
  await setup(page);
  await page.request.post('/substitution_control', {
    form: { action: 'trigger', team: 'home', type: 'temporary', outName: 'Esposito', inName: 'De Luca', slot: '4', duration: '0' },
  });
  await openPanel(page);
  const overlay = await context.newPage();
  await overlay.goto('/substitution');
  await expect(overlay.locator('#subCard')).not.toHaveClass(/hidden/);

  const toggle = page.locator('#subToggleBtn');
  await expect(toggle).toHaveText('Hide graphic');
  await page.keyboard.press('Control+5');
  await expectState(page.request, { substitution: { visible: false } });
  await expect(overlay.locator('#subCard')).toHaveClass(/hidden/);
  await expect(toggle).toHaveText('Show last');

  await page.keyboard.press('Control+5');
  await expectState(page.request, { substitution: { visible: true } });
  await expect(overlay.locator('#subCard')).not.toHaveClass(/hidden/);
  await expect(overlay.locator('#subInName')).toHaveText('De Luca');
  await overlay.close();
});

test('the panel asks for both names and nothing goes on air without them', async ({ page }) => {
  await setup(page);
  await openPanel(page);
  await page.locator('#subOut').selectOption('4');
  await page.getByRole('button', { name: 'Show graphic' }).click();
  await expect(page.locator('#toast-container')).toContainText('Enter the player coming on');
  expect((await getState(page.request)).substitutionLog).toEqual([]);
});

test('the substitution overlay works with no Internet access', async ({ page, context }) => {
  // Only the local server is reachable (web fonts may fail, scripts must not)
  await context.route(/^https?:\/\/(?!127\.0\.0\.1)/, (route) => route.abort());
  const errors = [];
  context.on('weberror', (e) => errors.push(e.error().message));

  await setup(page);
  await page.request.post('/substitution_control', {
    form: { action: 'trigger', team: 'away', type: 'permanent', outName: 'A', inName: 'B', duration: '0' },
  });
  await page.goto('/substitution');
  await expect(page.locator('#subCard')).not.toHaveClass(/hidden/);
  await expect(page.locator('#subInName')).toHaveText('B');
  await expect(page.locator('svg.lucide')).not.toHaveCount(0);
  expect(errors).toEqual([]);
});

test('?preview keeps the graphic visible with sample names until a real one exists', async ({ page }) => {
  await setup(page);
  await page.goto('/substitution?preview=1');
  await expect(page.locator('#subCard')).not.toHaveClass(/hidden/);
  await expect(page.locator('#subInName')).toHaveText('Player In');

  await page.request.post('/substitution_control', {
    form: { action: 'trigger', team: 'home', type: 'permanent', outName: 'Esposito', inName: 'De Luca', duration: '0' },
  });
  await expect(page.locator('#subInName')).toHaveText('De Luca');
  await page.request.post('/substitution_control', { form: { action: 'hide' } });
  await page.waitForTimeout(1000);
  await expect(page.locator('#subCard')).not.toHaveClass(/hidden/); // previews never fade out
});
