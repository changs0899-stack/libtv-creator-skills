import fs from 'node:fs';
import path from 'node:path';

const port = process.env.CDP_PORT || '9226';
const outDir = process.env.AUDIT_OUT || 'mobile-audit';
fs.mkdirSync(outDir, { recursive: true });
const pages = await fetch(`http://127.0.0.1:${port}/json`).then(r => r.json());
const page = pages.find(p => p.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
let seq = 0;
const waiting = new Map();
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.id && waiting.has(msg.id)) { waiting.get(msg.id)(msg.result); waiting.delete(msg.id); }
};
await new Promise(r => { ws.onopen = r; });
function send(method, params = {}) {
  const id = ++seq;
  return new Promise(resolve => { waiting.set(id, resolve); ws.send(JSON.stringify({ id, method, params })); });
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
const routes = ['/', '/activity', '/activity/72', '/academy', '/academy/article/01a0d2362f7a7267bf58f4cb881b2e07', '/plugin', '/desktop', '/mobile', '/3d-box', '/feature-updates'];
await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
await send('Page.enable');
const results = [];
for (const route of routes) {
  await send('Page.navigate', { url: 'http://127.0.0.1:8787' + route });
  await sleep(1800);
  const evalResult = await send('Runtime.evaluate', {
    expression: `(() => {
      const w = innerWidth;
      const offenders = [...document.querySelectorAll('body *')].filter(el => {
        const r = el.getBoundingClientRect();
        return r.width > 0 && (r.right > w + 2 || r.left < -2);
      }).slice(0, 8).map(el => ({ tag: el.tagName, cls: String(el.className || '').slice(0, 80), right: Math.round(el.getBoundingClientRect().right), left: Math.round(el.getBoundingClientRect().left) }));
      return { scrollWidth: document.documentElement.scrollWidth, innerWidth: w, offenders,
        redPacket: getComputedStyle(document.querySelector('.red-packet') || document.body).display,
        h1: document.querySelector('h1')?.textContent?.slice(0, 60) || '' };
    })()`, returnByValue: true,
  });
  const data = evalResult.result?.value || {};
  results.push({ route, ...data });
  const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  fs.writeFileSync(path.join(outDir, route === '/' ? 'home.png' : route.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '') + '.png'), Buffer.from(shot.data, 'base64'));
  console.log(route, JSON.stringify(data));
}
fs.writeFileSync(path.join(outDir, 'responsive-report.json'), JSON.stringify(results, null, 2));
ws.close();
