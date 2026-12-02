// Filme le vrai jeu Ascendrya (dépôt idleproject) : node forge/capture/ascendrya.mjs <dossier idleproject> <sortie> [n images] [pas ms] [jeu: endgame|fresh]
import { mkdir } from 'node:fs/promises';
import { join, resolve } from 'node:path';
const [jeu, sortie, n = '1', pas = '100', partie = 'endgame'] = process.argv.slice(2);
process.chdir(resolve(jeu));
const { startApp, openGame } = await import(join(resolve('.'), 'tools/lib-1013.mjs'));
await mkdir(sortie, { recursive: true });
const app = await startApp();
try {
  const { page } = await openGame(app, partie, 1366, 768);
  await page.waitForTimeout(1500);
  for (let i = 0; i < Number(n); i++) {
    await page.screenshot({ path: join(sortie, `f${String(i).padStart(3, '0')}.png`) });
    await page.waitForTimeout(Number(pas));
  }
} finally { await app.close(); }
