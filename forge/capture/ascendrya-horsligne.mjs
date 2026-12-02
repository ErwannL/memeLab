// Capture l'écran « retour hors ligne » d'Ascendrya après N heures d'absence.
//   node forge/capture/ascendrya-horsligne.mjs <dossier idleproject> <sortie.png> [heures] [largeur] [hauteur]
import { readFile } from 'node:fs/promises';
import { join, resolve } from 'node:path';
const [jeu, sortie, heures = '8', w = '1366', h = '768'] = process.argv.slice(2);
const out = resolve(sortie);
process.chdir(resolve(jeu));
const { startApp } = await import(join(resolve('.'), 'tools/lib-1013.mjs'));
const app = await startApp();
try {
  const save = JSON.parse(await readFile('tests/fixtures/endgame.json', 'utf8'));
  const ctx = await app.browser.newContext({ viewport: { width: Number(w), height: Number(h) } });
  const page = await ctx.newPage();
  await page.addInitScript(([s, hrs]) => {
    if (sessionStorage.getItem('cap')) return;
    s.lastSaved = Date.now() - hrs * 3600e3;
    localStorage.setItem('idle-rpg.save', JSON.stringify(s));
    sessionStorage.setItem('cap', '1');
  }, [save, Number(heures)]);
  await page.goto(app.url);
  await page.waitForSelector('#modal:not(.hidden)', { timeout: 30000 });
  await page.waitForTimeout(2500);
  const modal = await page.$('#modal:not(.hidden) .modal, #modal:not(.hidden) > *');
  await (modal ?? page).screenshot({ path: out });
} finally { await app.close(); }
