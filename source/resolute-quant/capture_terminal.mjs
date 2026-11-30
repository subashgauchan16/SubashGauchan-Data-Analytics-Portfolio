/* Captures the 30 Nov 2026 screenshots (panel frame, light theme, PESTLE rebuild) from the simulated backend
 * (demo_workspace.py with demo_pestle.py), using headless Edge. Every value on screen is invented.
 *
 *   node capture_terminal.mjs <python.exe> <terminal checkout with the new UI> <output folder> [office|pipeline]
 * Every screen is taken twice, dark then light.
 */
import { spawn, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const [python, checkout, out, ONLY] = process.argv.slice(2);   // ONLY = "office" takes just the bot office shot
const PORT = 8797, DEBUG = 9337, W = 1600, H = 1000;
const EDGE = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";
const HERE = dirname(fileURLToPath(import.meta.url));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
mkdirSync(out, { recursive: true });

const SEED = `
try{
  localStorage.setItem('subash.wsSymbol',JSON.stringify('ATLAS'));
  localStorage.setItem('subash.wsInterval2',JSON.stringify('1D'));
  localStorage.setItem('subash.mlist',JSON.stringify(['ATLAS','BOREAL','CORVUS','DRAKE','ELDER','FERRO']));
  localStorage.setItem('subash.sel',JSON.stringify('ATLAS'));
  sessionStorage.setItem('rq.introSeen','1');
}catch(e){}`;

const server = spawn(python, [join(HERE, "demo_workspace.py"), checkout, String(PORT)], { stdio: "ignore", env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" } });
const profile = mkdtempSync(join(tmpdir(), "rq-capture-"));
spawn(EDGE, ["--headless=new", `--remote-debugging-port=${DEBUG}`, `--user-data-dir=${profile}`, "--no-first-run", "--disable-extensions", `--window-size=${W},${H}`, "--hide-scrollbars", "--enable-unsafe-swiftshader", "about:blank"], { stdio: "ignore" });
let id = 0, ws;
const pending = new Map();
const send = (method, params = {}) => new Promise((resolve, reject) => {
  const key = ++id;
  pending.set(key, { resolve, reject });
  ws.send(JSON.stringify({ id: key, method, params }));
});
const run = async (code) => {
  const r = await send("Runtime.evaluate", { expression: `(async()=>{${code}})()`, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
};
const shot = async (name, clip) => {
  const { data } = await send("Page.captureScreenshot", clip ? { format: "png", clip: { ...clip, scale: 1 } } : { format: "png" });
  writeFileSync(join(out, `${name}.png`), Buffer.from(data, "base64"));
  console.log("saved", name);
};
const size = (height) => send("Emulation.setDeviceMetricsOverride", { width: W, height, deviceScaleFactor: 1, mobile: false });
const theme = (t) => run(`document.documentElement.dataset.theme='${t}';return 1`);
const go = async (hash, wait) => { await run(`location.hash='${hash}';return 1`); await sleep(wait); };

async function main() {
  await sleep(4000);
  const target = (await (await fetch(`http://127.0.0.1:${DEBUG}/json/list`)).json()).find((x) => x.type === "page");
  ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => { ws.onopen = r; });
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && pending.has(m.id)) {
      const p = pending.get(m.id);
      pending.delete(m.id);
      m.error ? p.reject(new Error(m.error.message)) : p.resolve(m.result);
    }
  };
  await send("Page.enable");
  await send("Runtime.enable");
  await size(H);
  await send("Page.addScriptToEvaluateOnNewDocument", { source: SEED });
  await send("Page.navigate", { url: `http://127.0.0.1:${PORT}/#overview` });
  await sleep(14000);
  if (ONLY === "pipeline") { await go("overview", 4000); await run(`document.querySelector('[data-ws="BOTS"]').click();return 1`); await sleep(7000); await pipeline(); return; }
  if (ONLY !== "office") await everything();
  // the BOTS tab's Office view: the 3D bot office, lit from each program's state in the demo backend (agent desks simulated)
  await run(`window.dispatchEvent(new CustomEvent('rq:botsview',{detail:'office'}));location.hash='bots';return 1`);
  await run(`for(let i=0;i<60&&!document.querySelector('#botsoffice canvas');i++)await new Promise(r=>setTimeout(r,500));return !!document.querySelector('#botsoffice canvas')`);
  await sleep(12000);
  await pair("terminal-bots-office");
}

/* Every screen in both themes: <name>-dark.png, then <name>-light.png, for the sites' dark and light swap. */
async function pair(name, settle = 3000) {
  await shot(`${name}-dark`);
  await theme("light"); await sleep(settle);
  await shot(`${name}-light`);
  await theme("dark"); await sleep(1500);
}

/* The bot pipeline tile filling the desk, so each agent desk's model, key and calls can be read. */
async function pipeline() {
  await run(`document.querySelector('.rqtmax[data-max="0"]').click();return 1`); await sleep(3000);
  await pair("terminal-bots-pipeline");
  await run(`document.querySelector('.rqtmax[data-max="0"]').click();return 1`); await sleep(1500);
}

async function everything() {
  await pair("terminal-desk");
  // PESTLE: scrolled to each part, so the page's own banner stays in every frame
  await go("pestle", 9000);
  await run(`for(let i=0;i<30&&!document.querySelector('#pwlands .cty');i++)await new Promise(r=>setTimeout(r,500));return 1`);
  await sleep(2500);
  const scrollTo = (sel, pad) => run(`const el=document.querySelector('${sel}');let s=el.parentElement;while(s&&!(s.scrollHeight>s.clientHeight+4&&/auto|scroll/.test(getComputedStyle(s).overflowY)))s=s.parentElement;s=s||document.scrollingElement;s.scrollTop+=el.getBoundingClientRect().top-${pad};return Math.round(el.getBoundingClientRect().top)`);
  await scrollTo("#px", 182); await sleep(800);
  await pair("pestle-world");
  await scrollTo("[data-tile=signals]", 186); await sleep(1500);
  await pair("pestle-signals");
  // desks: the bot tiles and the FA tile with a company's revenue
  await go("overview", 4000);
  await run(`document.querySelector('[data-ws="BOTS"]').click();return 1`); await sleep(7000);
  await pair("terminal-bots-desk");
  await pipeline();
  await run(`document.getElementById('rqcmd').value='FA ATLAS';document.getElementById('rqgo').click();return 1`); await sleep(6000);
  await pair("terminal-fa");
  await run(`window.dispatchEvent(new CustomEvent('rq:botsview',{detail:'page'}));return 1`);
  for (const [hash, name, wait] of [["portfolio", "terminal-portfolio", 9000], ["markets", "terminal-markets", 7000], ["bots", "terminal-bots-page", 9000]]) {
    await go(hash, wait);
    await pair(name);
  }
}

main().catch((e) => console.error(e)).finally(async () => {
  try { server.kill(); } catch { /* already stopped */ }
  spawnSync("powershell", ["-NoProfile", "-Command", `Get-CimInstance Win32_Process -Filter "Name='msedge.exe'" | Where-Object { $_.CommandLine -like '*${profile}*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }`]);
  await sleep(1500);
  try { rmSync(profile, { recursive: true, force: true }); } catch { /* still held */ }
  process.exit(0);
});
