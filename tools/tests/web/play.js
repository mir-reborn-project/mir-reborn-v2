// Opens the browser build as a phone does and plays it (CI, "Play the browser build"; the owner, 2026-12-27: a crash and a reload
// with no UI that no test could see, because nothing ever opened this build).
//   node play.js <the build> <the same build with bot.gd in it> [folder for its pictures]
// Two pages side by side: `hand` taps through the very build that gets published, in a frame as itch.io holds it (start, walk, reload,
// Continue, a voice note, the frame squashed to nothing and back, the graphics taken away), `bot` walks the province and fights down every floor. Fails on a crash, an engine or script error, a page that reloads by itself, no UI, a hero
// not saved, or more memory than the limits. Needs playwright-core and a Chrome (CHROME: its path).
const fs = require('fs'), http = require('http'), os = require('os'), path = require('path');
let pw; try { pw = require('playwright-core'); } catch { pw = require('playwright'); }
const LIMITS = { textures: 230, heap: 260 };      // MB. 2026-12-27: 197 (the plaza) and 199; without main.release_sheets 253, on the walk
const START = 120, PLAY = 540;                    // seconds before a page is given up
const [build, botBuild, shots = os.tmpdir()] = process.argv.slice(2).map(d => path.resolve(d));
const W = 915, H = 412;                           // the owner's phone, held sideways
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.png': 'image/png' };
const wait = ms => new Promise(r => setTimeout(r, ms));
const bad = [], facts = [];
const FRAME = '<!doctype html><meta name=viewport content="width=device-width"><style>body{margin:0;background:#334}#f{position:fixed;inset:0;width:100%;height:100%;border:0}</style><iframe id=f src="/index.html"></iframe>';

function serve(dir) {
  return new Promise(done => {
    const s = http.createServer((q, r) => {
      if (q.url === '/frame') { r.writeHead(200, { 'Content-Type': 'text/html' }); return r.end(FRAME); }
      const f = path.join(dir, path.normalize(q.url.split('?')[0] === '/' ? '/index.html' : q.url.split('?')[0]));
      if (!f.startsWith(path.resolve(dir)) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream', 'Content-Length': fs.statSync(f).size });
      fs.createReadStream(f).pipe(r);
    }).listen(0, '127.0.0.1', () => done(`http://127.0.0.1:${s.address().port}/`));
  });
}

// Between the graphics taken away (`taps`) and the page's next load every shader the game builds fails, and with nothing to say: a broken one
// always comes with the compiler's words, and still counts (run 760: a new shader was wanted in that very moment).
const NO_GRAPHICS = /^ERROR: (\w+: \w+( shader)? (compilation|linking) failed:|Method\/function failed\.)\s*$/;

async function open(browser, name, url) {
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  const it = { name, page, url, lines: [], loads: 0, asked: 1, dead: false, taken: false };
  await page.addInitScript(() => {      // the engine's own memory, to be read from outside
    for (const n of ['instantiate', 'instantiateStreaming']) {
      const was = WebAssembly[n];
      WebAssembly[n] = async (...a) => {
        const r = await was.apply(WebAssembly, a);
        for (const x of Object.values((r.instance || r).exports)) if (x instanceof WebAssembly.Memory) window.__memory = x;
        return r;
      };
    }
  });
  const fault = what => { bad.push(`${name}: ${what}`); console.log(`FAIL ${name}: ${what}`); };
  it.fault = fault;
  page.on('crash', () => { it.dead = true; fault('the page crashed'); });
  page.on('pageerror', e => { it.dead = true; fault(`the engine stopped: ${String(e.message || e).slice(0, 300)}`); });
  page.on('dialog', d => { fault(`a message box: ${d.message()}`); d.accept().catch(() => {}); });
  page.on('framenavigated', f => {
    if (!/\/(index\.html)?$/.test(f.url())) return;
    it.taken = false;
    if (++it.loads > it.asked) fault('the game loaded again by itself');
  });
  page.on('console', m => {
    const s = m.text();
    it.lines.push(s);
    if (s.startsWith('WEBBOT')) console.log(s);
    if (it.taken && NO_GRAPHICS.test(s)) console.log(`(${name}, the graphics just taken: ${s.trim()})`);
    else if (/^(SCRIPT |USER |USER SCRIPT )?ERROR:/.test(s)) fault(s.slice(0, 300));
  });
  await page.goto(url);
  return it;
}

const heap = it => it.page.evaluate(() => window.__memory ? window.__memory.buffer.byteLength / 1048576 : 0).catch(() => 0);

// The mean colour of a part of the screen (fractions of it), and how much it varies.
async function look(it, eye, [x, y, w, h]) {
  const png = (await it.page.screenshot({ timeout: 60000 })).toString('base64');
  return eye.evaluate(async ([b, x, y, w, h]) => {
    const im = await createImageBitmap(await (await fetch('data:image/png;base64,' + b)).blob());
    const c = new OffscreenCanvas(im.width, im.height).getContext('2d'); c.drawImage(im, 0, 0);
    const d = c.getImageData(x * im.width, y * im.height, w * im.width, h * im.height).data, n = d.length / 4, m = [0, 0, 0];
    for (let i = 0; i < d.length; i++) if (i % 4 < 3) m[i % 4] += d[i] / n;
    return m;
  }, [png, x, y, w, h]);
}
const PLAQUE = [0.375, 0.86, 0.17, 0.09];      // Begin or Continue: gold-rimmed stone, lit
const HEALTH = [0.12, 0.05, 0.14, 0.025], MANA = [0.12, 0.12, 0.14, 0.02];
const isPlaque = ([r, g, b]) => r > 35 && r > b * 1.25;
const isBars = (a, b) => a[0] > 110 && a[0] > 2 * a[2] && b[2] > 90 && b[2] > 1.5 * b[0];

async function until(it, secs, what, test) {
  const t0 = Date.now();
  while (!it.dead && Date.now() - t0 < secs * 1000) {
    if (await test()) return (Date.now() - t0) / 1000;
    await wait(1000);
  }
  if (!it.dead) { it.fault(`no ${what} after ${secs} s`); await it.page.screenshot({ path: path.join(shots, `web_${it.name}_fail.png`) }).catch(() => {}); }
  return -1;
}

async function hand(browser, url) {
  const it = await open(browser, 'hand', url + 'frame');
  try { await taps(it, browser); } finally { await it.page.context().close().catch(() => {}); }   // left open it goes on drawing, and the bot has half the machine (run 748)
}

async function taps(it, browser) {
  const eye = await (await browser.newContext()).newPage();
  const screen = () => until(it, START, 'start screen', async () => isPlaque(await look(it, eye, PLAQUE)));
  const ui = () => until(it, 60, 'health and mana bars (the UI)', async () => isBars(await look(it, eye, HEALTH), await look(it, eye, MANA)));
  const begin = () => it.page.touchscreen.tap(W * 0.5, H * 0.905);
  const saved = () => it.page.evaluate(() => new Promise(r => {
    const q = indexedDB.open('/userfs'); q.onerror = () => r(null);
    q.onsuccess = () => {
      if (!q.result.objectStoreNames.contains('FILE_DATA')) return r(null);
      const g = q.result.transaction('FILE_DATA').objectStore('FILE_DATA').get('/userfs/godot/app_userdata/Mir Reborn/save.json');
      g.onerror = () => r(null); g.onsuccess = () => r(g.result && g.result.contents ? new TextDecoder().decode(g.result.contents) : null);
    };
  })).catch(() => null);
  const first = await screen(); if (first < 0) return;
  facts.push(['Start screen up after', `${first.toFixed(0)} s (no download)`]);
  await wait(1500); await begin(); if (await ui() < 0) return;
  for (const [x, y] of [[0.65, 0.6], [0.4, 0.7], [0.55, 0.4]]) { await it.page.touchscreen.tap(W * x, H * y); await wait(1500); }
  if (await until(it, 20, 'saved hero in the browser', async () => /"hero_class":"sellsword"/.test(await saved() || '')) < 0) return;
  it.asked = 2; await it.page.reload();
  if (await screen() < 0) return;
  await wait(1500); await begin(); if (await ui() < 0) return;
  await it.page.screenshot({ path: path.join(shots, 'web_continue.png') });
  facts.push(['Began, walked, reloaded, Continue', 'UI there both times, hero saved']);
  if (!await spoken(it)) return;
  // itch.io puts the game aside: its frame has no height, or no size at all, and then it is back (T196's picture never came back)
  for (const css of ['height:0', 'width:0;height:0']) {
    const frame = c => it.page.evaluate(c => { document.getElementById('f').style.cssText = c; }, c);
    await frame(css); await wait(3000); await frame(''); await wait(2000);
    if (await until(it, 20, `UI after the frame was squashed (${css})`, async () => isBars(await look(it, eye, HEALTH), await look(it, eye, MANA))) < 0) return;
  }
  facts.push(['Put aside and brought back', 'UI there']);
  // the phone takes the graphics away: the page saves, says so, loads again by itself and keeps a note
  it.asked = 3; it.taken = true;
  const game = () => it.page.frames().find(f => f !== it.page.mainFrame());
  await game().evaluate(() => document.querySelector('canvas').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext());
  if (await until(it, 20, 'second load after the graphics were lost', async () => it.loads === 3) < 0) return;
  if (await screen() < 0) return;
  await it.page.screenshot({ path: path.join(shots, 'web_after_loss.png') });
  const notes = await game().evaluate(() => localStorage.getItem('mir_notes') || '');
  if (!/graphics/.test(notes) || !/"map":"saltmere"/.test(notes)) return it.fault(`no note of the lost graphics: ${notes.slice(0, 200)}`);
  if (JSON.parse(notes).length !== 1) it.fault(`notes of crashes that never were: ${notes.slice(0, 600)}`);
  await wait(1500); await begin(); if (await ui() < 0) return;
  facts.push(['Graphics taken away', 'saved, loaded again, noted, Continue']);
}

// A voice note (voice_note.gd) as the owner makes one: Note, a few seconds of the browser's own test microphone, Note; Dev, Notes, Save.
async function spoken(it) {
  const at = (x, y, side) => it.page.touchscreen.tap((x + (W * 720 / H - 1280) * side) * H / 720, y * H / 720);     // a place on the HUD's sheet (edges.gd)
  const file = name => it.page.evaluate(name => new Promise(r => {
    const q = indexedDB.open('/userfs'); q.onerror = () => r(null);
    q.onsuccess = () => {
      const g = q.result.transaction('FILE_DATA').objectStore('FILE_DATA').get('/userfs/godot/app_userdata/Mir Reborn/voice/' + name);
      g.onerror = () => r(null); g.onsuccess = () => r(g.result && g.result.contents ? { size: g.result.contents.length, text: name.endsWith('.json') ? new TextDecoder().decode(g.result.contents) : '' } : null);
    };
  }), name).catch(() => null);
  await at(1077, 40, 1); await wait(4000);
  await it.page.screenshot({ path: path.join(shots, 'web_note.png') });
  await at(1077, 40, 1);
  let voice, shot, list;
  if (await until(it, 60, 'voice note in the browser', async () => {
    [voice, shot, list] = [await file('note_01.webm'), await file('note_01.jpg'), await file('notes.json')];
    return voice && shot && list && /"voice":"note_01.webm"/.test(list.text);
  }) < 0) { console.log(list && list.text); return false; }
  if (voice.size < 2000 || shot.size < 20000 || !/"map":"saltmere"/.test(list.text)) { it.fault(`a poor voice note: ${voice.size} bytes of voice, ${shot.size} of picture, ${list.text.slice(0, 300)}`); return false; }
  await at(1210, 40, 1); await wait(1500); await at(712, 112, 0.5); await wait(1500);
  await it.page.screenshot({ path: path.join(shots, 'web_notes_tab.png') });
  const [zip] = await Promise.all([it.page.waitForEvent('download', { timeout: 20000 }).catch(() => null), at(382, 186, 0.5)]);
  if (!zip || !/^mir-notes-.*\.zip$/.test(zip.suggestedFilename())) { it.fault('the notes were not saved to the phone'); return false; }
  await zip.saveAs(path.join(shots, 'web_notes.zip'));
  await at(1073, 112, 0.5); await wait(1000);
  facts.push(['Voice note', `${(voice.size / 1024).toFixed(0)} KB of voice, ${(shot.size / 1024).toFixed(0)} KB of picture, saved as ${zip.suggestedFilename()}`]);
  return true;
}

async function bot(browser, url) {
  const it = await open(browser, 'bot', url);
  let top = 0;
  const done = await until(it, PLAY, 'end to the bot\'s tour', async () => { top = Math.max(top, await heap(it)); return it.lines.includes('WEBBOT DONE'); });
  const mb = it.lines.map(l => /^WEBBOT (.*?) \| (\w+) .*textures (\d+) MB/.exec(l)).filter(Boolean).map(m => [+m[3], `${m[1]}, ${m[2]}`]).sort((a, b) => b[0] - a[0]);
  await it.page.screenshot({ path: path.join(shots, 'web_bot.png') }).catch(() => {});
  if (it.lines.some(l => l.startsWith('WEBBOT LOST'))) it.fault('the walk went through a door three times');
  if (it.lines.some(l => l.startsWith('WEBBOT') && l.endsWith('hud false'))) it.fault('the UI was gone at a stop');
  if (!mb.length) return it.fault('the bot never got going');
  facts.push(['Textures at most', `${mb[0][0]} MB (limit ${LIMITS.textures}), at "${mb[0][1]}"`], ['Engine memory at most', `${top.toFixed(0)} MB (limit ${LIMITS.heap})`]);
  if (mb[0][0] > LIMITS.textures) it.fault(`${mb[0][0]} MB of textures at "${mb[0][1]}", over ${LIMITS.textures}`);
  if (top > LIMITS.heap) it.fault(`the engine took ${top.toFixed(0)} MB, over ${LIMITS.heap}`);
  if (done > 0) facts.push(['Province walked, every floor fought', `${done.toFixed(0)} s (given up after ${PLAY})`]);
}

(async () => {
  fs.mkdirSync(shots, { recursive: true });
  const size = fs.readdirSync(build).reduce((n, f) => n + fs.statSync(path.join(build, f)).size, 0) / 1048576;
  facts.push(['Download before it starts', `${size.toFixed(0)} MB`]);
  const browser = await pw.chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
    '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', ...(process.env.VOICE ? [`--use-file-for-fake-audio-capture=${process.env.VOICE}`] : [])] });     // (a microphone that beeps, or says VOICE, a wav)
  await Promise.all([hand(browser, await serve(build)), bot(browser, await serve(botBuild))].map(p => p.catch(e => { bad.push(String(e.message || e).slice(0, 300)); console.log('FAIL', e); })));
  await Promise.race([browser.close().catch(() => {}), wait(10000)]);     // (a page busy drawing can hang it)
  const rows = ['### Browser build, played', '', '| | |', '|---|---|', ...facts.map(f => `| ${f[0]} | ${f[1]} |`), ...bad.map(b => `| ❌ | ${b.replace(/\|/g, '\\|')} |`), ''];
  if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, rows.join('\n') + '\n');
  console.log(rows.join('\n'));
  console.log(bad.length ? `FAIL browser build: ${bad.length} fault(s)` : 'PASS browser build');
  process.exit(bad.length ? 1 : 0);
})();
