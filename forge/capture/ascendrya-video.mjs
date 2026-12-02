// Filme le vrai jeu Ascendrya en vidéo (webm) et enregistre sa vraie musique (wav, moteur audio du jeu).
//   node forge/capture/ascendrya-video.mjs <dossier idleproject> <dossier sortie>
// Produit : fresh.webm (partie neuve), endgame.webm (partie de fin), musique.wav, sfx-*.wav
import { mkdir, readdir, rename, writeFile } from 'node:fs/promises';
import { join, resolve } from 'node:path';

const [jeu, sortieRel, secondes = '14'] = process.argv.slice(2);
const sortie = resolve(sortieRel);
process.chdir(resolve(jeu));
const { startApp, closeAll } = await import(join(resolve('.'), 'tools/lib-1013.mjs'));
await mkdir(sortie, { recursive: true });
const app = await startApp();

async function filmer(partie) {
  const dir = join(sortie, `tmp-${partie}`);
  const ctx = await app.browser.newContext({ viewport: { width: 1366, height: 768 }, recordVideo: { dir, size: { width: 1366, height: 768 } } });
  const page = await ctx.newPage();
  const save = JSON.stringify(app.fixture);
  await page.addInitScript(([p, s]) => {
    if (sessionStorage.getItem('cap')) return;
    if (p === 'endgame') localStorage.setItem('idle-rpg.save', s); else localStorage.removeItem('idle-rpg.save');
    sessionStorage.setItem('cap', '1');
  }, [partie, save]);
  await page.goto(app.url);
  await page.waitForFunction(() => window.__idle?.ui, null, { timeout: 30000 });
  await page.waitForTimeout(3000);
  await page.addStyleTag({ content: '[class*="tuto"], .tour, .prologue2, #boot { display: none !important; }' });
  await closeAll(page);
  await page.evaluate(() => { const t = performance.now(); window.__t0 = t; });
  console.log(`${partie} : début utile à`, Date.now());
  await page.waitForTimeout(Number(secondes) * 1000);
  await ctx.close();
  const f = (await readdir(dir)).find((x) => x.endsWith('.webm'));
  await rename(join(dir, f), join(sortie, `${partie}.webm`));
}

async function audio() {
  const ctx = await app.browser.newContext();
  const page = await ctx.newPage();
  await page.goto(app.url + 'tools/blank.html').catch(() => page.goto(app.url));
  const pistes = {
    musique: { seconds: 30, world: 0, mode: 'normal' },
    'musique-boss': { seconds: 30, world: 0, mode: 'boss' },
    'sfx-boss': { seconds: 4, music: 0, sfx: [{ name: 'bossDefeated', at: 0.1 }] },
    'sfx-levelup': { seconds: 3, music: 0, sfx: [{ name: 'levelUp', at: 0.1 }] },
    'sfx-loot': { seconds: 3, music: 0, sfx: [{ name: 'loot', at: 0.1, opts: { rarity: 'legendary' } }, { name: 'coin', at: 0.5 }] },
    'sfx-crit': { seconds: 2, music: 0, sfx: [{ name: 'crit', at: 0.05 }, { name: 'crit', at: 0.35 }, { name: 'kill', at: 0.7 }] },
  };
  for (const [nom, opts] of Object.entries(pistes)) {
    const b64 = await page.evaluate(async (o) => {
      const { renderOffline } = await import('/src/audio/audio.js');
      const buf = await renderOffline(o);
      const n = buf.length, ch = 2, sr = buf.sampleRate;
      const dv = new DataView(new ArrayBuffer(44 + n * ch * 2));
      const w = (p, s) => [...s].forEach((c, i) => dv.setUint8(p + i, c.charCodeAt(0)));
      w(0, 'RIFF'); dv.setUint32(4, 36 + n * ch * 2, true); w(8, 'WAVEfmt '); dv.setUint32(16, 16, true);
      dv.setUint16(20, 1, true); dv.setUint16(22, ch, true); dv.setUint32(24, sr, true); dv.setUint32(28, sr * ch * 2, true);
      dv.setUint16(32, ch * 2, true); dv.setUint16(34, 16, true); w(36, 'data'); dv.setUint32(40, n * ch * 2, true);
      const L = buf.getChannelData(0), R = buf.getChannelData(1);
      for (let i = 0; i < n; i++) for (const [k, d] of [[0, L], [1, R]]) dv.setInt16(44 + (i * 2 + k) * 2, Math.max(-1, Math.min(1, d[i])) * 32767, true);
      let s = ''; const u = new Uint8Array(dv.buffer);
      for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode(...u.subarray(i, i + 0x8000));
      return btoa(s);
    }, opts);
    await writeFile(join(sortie, `${nom}.wav`), Buffer.from(b64, 'base64'));
    console.log('audio', nom);
  }
  await ctx.close();
}

try {
  await audio();
  await filmer('fresh');
  await filmer('endgame');
} finally { await app.close(); }
