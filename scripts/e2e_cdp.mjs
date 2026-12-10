const port = process.env.CDP_PORT || '9224';
const pages = await fetch(`http://127.0.0.1:${port}/json`).then(r => r.json());
const page = pages.find(p => p.type === 'page');
if (!page) throw new Error('no page target');
const ws = new WebSocket(page.webSocketDebuggerUrl);
let seq = 0;
const waiting = new Map();
const runtimeExceptions = [];
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.method === 'Runtime.exceptionThrown') runtimeExceptions.push(msg.params?.exceptionDetails);
  if (msg.id && waiting.has(msg.id)) {
    const { resolve, reject } = waiting.get(msg.id);
    waiting.delete(msg.id);
    if (msg.error) reject(new Error(JSON.stringify(msg.error)));
    else resolve(msg.result);
  }
};
await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });

function send(method, params = {}) {
  const id = ++seq;
  return new Promise((resolve, reject) => {
    waiting.set(id, { resolve, reject });
    ws.send(JSON.stringify({ id, method, params }));
  });
}
function evaluate(expression) {
  return send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function value(expression) {
  const result = await evaluate(expression);
  if (result.exceptionDetails) throw new Error(JSON.stringify(result.exceptionDetails).slice(0, 1600));
  return result.result?.value;
}
const checks = [];
function check(name, condition, detail = '') {
  checks.push({ name, ok: Boolean(condition), detail });
  if (!condition) throw new Error(`FAIL ${name}: ${detail}`);
}

try {
  await send('Runtime.enable');
  await send('Page.enable');
  await send('Page.reload', { ignoreCache: true });
  for (let i = 0; i < 50; i += 1) {
    if (await value(`typeof works !== 'undefined'`)) break;
    await sleep(300);
  }
  if (runtimeExceptions.length) console.log('RUNTIME_EXCEPTIONS', JSON.stringify(runtimeExceptions).slice(0, 3000));
  const state = await value(`({ href: location.href, ready: document.readyState, cards: document.querySelectorAll('.work-card').length, worksType: typeof works,
    awards: typeof window.LIBTV_ACTIVITY_AWARDS, articles: typeof window.LIBTV_ACADEMY_ARTICLES, catalog: typeof window.LIBTV_SKILL_CATALOG,
    resources: performance.getEntriesByType('resource').filter(r=>r.name.endsWith('.js')).map(r=>({name:r.name.split('/').pop(),duration:Math.round(r.duration),size:r.transferSize})) })`);
  console.log('PAGE_STATE', JSON.stringify(state));
  check('home rendered', state.ready !== 'loading' && state.cards >= 20, JSON.stringify(state));
  for (let i = 0; i < 10; i += 1) {
    if (await value(`Boolean(window.LIBTV_SKILL_CATALOG)`)) break;
    await sleep(200);
  }
  const unified = await value(`toUnifiedProject({ id:'p-e2e', title:'Unified', prompt:'brief', aspectRatio:'9:16', storyboard:[{ id:'s1', scene:'S1', visual:'Door', seconds:4, shotSize:'近景', movement:'推进' }] })`);
  check('unified project export', unified.schemaVersion === '1.0' && unified.shots.length === 1 && unified.shots[0].durationSec === 4, JSON.stringify(unified).slice(0, 180));
  const handoff = await value(`(() => { const p={title:'Cut',storyboard:[{seconds:2,note:'Hello'},{seconds:3,note:''},{seconds:4,note:'World'}]}; return { srt:projectToSRT(p), edl:projectToEDL(p) }; })()`);
  check('srt export', handoff.srt.includes('00:00:00,000 --> 00:00:02,000') && handoff.srt.includes('00:00:05,000 --> 00:00:09,000') && handoff.srt.includes('World'));
  check('edl export', handoff.edl.includes('001  AX') && handoff.edl.includes('00:00:09:00') && handoff.edl.includes('SHOT_03'));
  const csv = await value(`projectToCSV({ title:'Cut', storyboard:[{ scene:'S,1', visual:'Door "open"', seconds:2 }] })`);
  check('csv export', csv.includes('shot,scene,durationSec') && csv.includes('"S,1"') && csv.includes('"Door ""open"""'));
  const roundtrip = await value(`unifiedToLocalProject(${JSON.stringify(unified)})`);
  check('unified import', roundtrip.title === 'Unified' && roundtrip.storyboard.length === 1 && roundtrip.storyboard[0].seconds === 4);
  const drafts = await value(`generationTaskDrafts({ id:'p1', aspectRatio:'9:16', storyboard:[{ id:'s1', visual:'Door', imagePrompt:'Door', videoPrompt:'Push' }] }, 'image.generate')`);
  check('batch generation drafts', drafts.length === 1 && drafts[0].status === 'pending_provider' && drafts[0].payload.shotIndex === 1);
  const imageToVideo = await value(`generationTaskDrafts({ id:'p1', aspectRatio:'9:16', storyboard:[{ id:'s1', visual:'one' },{ id:'s2', visual:'two', generatedImage:'/api/artifacts/s2.png' }] }, 'video.generate', true)`);
  check('image to video drafts', imageToVideo.length === 1 && imageToVideo[0].payload.shotIndex === 2 && imageToVideo[0].payload.firstFrameUrl.includes('s2.png'));
  const approvedVideo = await value(`generationTaskDrafts({ id:'p1', storyboard:[{ id:'s2', generatedImage:'a.png', reviewStatus:'approved' },{ id:'s3', generatedImage:'b.png', reviewStatus:'needs_refilm' }] }, 'video.generate', true, true)`);
  check('approved video only', approvedVideo.length === 1 && approvedVideo[0].payload.shotIndex === 1);
  const review = await value(`reviewSummary({ storyboard:[{reviewStatus:'approved'},{reviewStatus:'needs_refilm'},{}] })`);
  check('review summary', review.total === 3 && review.approved === 1 && review.needsRefilm === 1 && review.draft === 1);
  const reviewed = await value(`toUnifiedProject({ id:'p2', title:'Review', storyboard:[{ reviewStatus:'approved', reviewNote:'ok' }] })`);
  check('review export', reviewed.shots[0].status === 'approved' && reviewed.shots[0].reviewNote === 'ok');
  const report = await value(`reviewReportMarkdown({ title:'Review', storyboard:[{ scene:'S1', seconds:3, reviewStatus:'needs_refilm', reviewNote:'Continuity', generatedImage:'a.png' }] })`);
  check('review report', report.includes('需重拍') && report.includes('Continuity') && report.includes('总镜头：1'));
  const publish = await value(`buildPublishKit({ title:'Bangkok' })`);
  check('publish kit', publish.platforms.length === 3 && publish.hashtags.includes('#เยาวราช'));
  const metrics = await value(`summarizePublishMetrics([{platform:'tiktok',views:1000,likes:100,comments:20,shares:30}])`);
  check('publish metrics', metrics.interactions === 150 && Math.abs(metrics.engagementRate - 0.15) < 0.001 && metrics.byPlatform.tiktok.posts === 1);
  const importedMetrics = await value(`parsePublishMetricsCSV('\\uFEFFplatform,views,likes,comments,shares,recordedAt\\ntiktok,1200,80,10,5,2026-12-10\\n')`);
  check('metrics csv import', importedMetrics.length === 1 && importedMetrics[0].views === 1200 && importedMetrics[0].platform === 'tiktok');
  const delivery = await value(`assessDelivery({ title:'X', audioUrl:'a.wav', finalVideo:'/api/artifacts/final.mp4', publishKit:{checks:{rights:true}}, storyboard:[{reviewStatus:'approved',generatedImage:'a.png',note:'Hi'}] })`);
  check('delivery assessment', delivery.score === 100 && delivery.blockers.length === 0, JSON.stringify(delivery));
  const total = await value(`typeof works === 'undefined' ? null : works.length`);
  if (typeof total === 'number') check('showcase merged', total >= 300, `works=${total}`);

  await value(`document.querySelector('[data-view="membership"]').click()`);
  await sleep(1200);
  const plans = await value(`document.querySelectorAll('[data-buy-item]').length`);
  check('membership plans', plans >= 3, `plans=${plans}`);
  await value(`document.querySelector('[data-close-dialog]')?.click()`);

  await value(`(() => { const s=document.querySelector('#showcase-sort'); s.value='likes'; s.dispatchEvent(new Event('change',{bubbles:true})); return true; })()`);
  await sleep(300);
  const sortedCards = await value(`document.querySelectorAll('.work-card').length`);
  check('showcase sorting', sortedCards >= 20, `cards=${sortedCards}`);
  await value(`document.querySelector('[data-author]').click()`);
  await sleep(350);
  const authorPanel = await value(`Boolean(document.querySelector('.author-profile'))`);
  check('author page', authorPanel);
  await value(`document.querySelector('[data-close-dialog]')?.click()`);

  await value(`document.querySelector('[data-view="tasks"]').click()`);
  await sleep(1200);
  const taskState = await value(`({ open: document.querySelector('#app-dialog')?.open, title: document.querySelector('#dialog-title')?.textContent, text: document.querySelector('#dialog-content')?.innerText?.slice(0,220), buttons: document.querySelectorAll('[data-view="tasks"]').length })`);
  console.log('TASK_STATE', JSON.stringify(taskState));
  const taskCenter = await value(`Boolean(document.querySelector('.task-center'))`);
  check('task center', taskCenter);
  const errorLog = await value(`Boolean(document.querySelector('.error-log'))`);
  check('error log', errorLog);
  const usage = await value(`Boolean(document.querySelector('.usage-summary'))`);
  check('usage summary', usage);
  const providers = await value(`document.querySelectorAll('.provider-status span').length`);
  check('provider registry', providers >= 6, `providers=${providers}`);
  await value(`document.querySelector('[data-close-dialog]')?.click()`);

  let skillCards = 0;
  for (let attempt = 0; attempt < 3 && skillCards < 16; attempt += 1) {
    await value(`document.querySelector('[data-action="skills"]').click()`);
    for (let i = 0; i < 10; i += 1) {
      await sleep(250);
      skillCards = await value(`document.querySelectorAll('.skill-card').length`);
      if (skillCards >= 16) break;
    }
  }
  check('skill catalog', skillCards >= 16, `cards=${skillCards}`);
  await value(`document.querySelector('[data-close-dialog]')?.click()`);

  await value(`document.querySelector('[data-view="academy"]').click()`);
  await sleep(500);
  const search = await value(`Boolean(document.querySelector('.academy-search'))`);
  check('academy search', search);
  await value(`(() => { const el=document.querySelector('.academy-search'); el.value='画布'; el.dispatchEvent(new Event('input',{bubbles:true})); return true; })()`);
  await sleep(250);
  const visibleCards = await value(`[...document.querySelectorAll('.tutorial-card')].filter(c=>!c.hidden).length`);
  check('academy filter', visibleCards > 0 && visibleCards < 15, `visible=${visibleCards}`);

  await value(`document.querySelector('.tutorial-card:not([hidden]) [data-tutorial-id]').click()`);
  await sleep(500);
  const practice = await value(`Boolean(document.querySelector('.academy-practice'))`);
  check('academy practice', practice);
  await value(`document.querySelector('[data-complete-article]').click()`);
  const saved = await value(`Object.keys(JSON.parse(localStorage.getItem('libtv-replica:academy-progress-v1')||'{}')).length`);
  check('progress saved', saved >= 1, `entries=${saved}`);

  await value(`(() => { const s=document.querySelector('#lang-select'); s.value='en'; s.dispatchEvent(new Event('change',{bubbles:true})); return true; })()`);
  await sleep(150);
  const enLabel = await value(`document.querySelector('.side-link[data-view="projects"]')?.textContent || ''`);
  check('english switch', enLabel.includes('Projects'), enLabel);
  await value(`(() => { const s=document.querySelector('#lang-select'); s.value='th'; s.dispatchEvent(new Event('change',{bubbles:true})); return true; })()`);
  await sleep(150);
  const thLabel = await value(`document.querySelector('.side-link[data-view="projects"]')?.textContent || ''`);
  check('thai switch', thLabel.includes('โปรเจกต์'), thLabel);
  await value(`(() => { const s=document.querySelector('#lang-select'); s.value='zh'; s.dispatchEvent(new Event('change',{bubbles:true})); return true; })()`);

  const studioHref = await value(`document.querySelector('.studio-link')?.getAttribute('href') || ''`);
  check('studio entry', studioHref.includes('libtv-studio/index.html'), studioHref);

  await send('Network.enable');
  await send('Network.setBlockedURLs', { urls: ['*://127.0.0.1:8787/api/*'] });
  const directorProject = {
    id: 'e2e-director', title: 'Director E2E', prompt: 'A door opens。Ming enters。Grandma smiles。The key turns。The guitar starts。The city glows。',
    mode: 'canvas', model: 'SD 2.5 Flash', aspectRatio: '9:16', storyboard: [], attachments: [],
    createdAt: new Date().toISOString(), updatedAt: new Date().toISOString(), status: '草稿',
  };
  await value(`localStorage.setItem('libtv-replica:projects', JSON.stringify([${JSON.stringify(directorProject)}]))`);
  await send('Page.reload', { ignoreCache: true });
  for (let i = 0; i < 50; i += 1) {
    if (await value(`typeof works !== 'undefined'`)) break;
    await sleep(300);
  }
  await value(`document.querySelector('[data-view="projects"]').click()`);
  await sleep(400);
  await value(`document.querySelector('[data-open-project="e2e-director"]').click()`);
  await sleep(400);
  await value(`document.querySelector('[data-generate-board="e2e-director"]').click()`);
  await sleep(800);
  const shotCards = await value(`document.querySelectorAll('.shot-card').length`);
  check('director storyboard generated', shotCards === 6, `shots=${shotCards}`);
  await value(`(() => { const s=document.querySelector('select[data-shot-field="reviewStatus"]'); s.value='approved'; s.dispatchEvent(new Event('input',{bubbles:true})); return true; })()`);
  await sleep(250);
  const reviewText = await value(`document.querySelector('#board-review-summary')?.textContent || ''`);
  check('director review update', reviewText.includes('1/6'), reviewText);
  await value(`(() => { const f=document.querySelector('#board-review-filter'); f.value='approved'; f.dispatchEvent(new Event('change',{bubbles:true})); return true; })()`);
  await sleep(200);
  const visibleShots = await value(`[...document.querySelectorAll('.shot-card')].filter(c=>!c.hidden).length`);
  check('director review filter', visibleShots === 1, `visible=${visibleShots}`);

  await value(`document.querySelector('[data-view="tasks"]').click()`);
  await sleep(900);
  const localMode = await value(`document.querySelector('.task-center')?.innerText.includes('浏览器本地模式') || false`);
  check('static local task mode', localMode);
  await value(`(() => { const input=document.querySelector('#task-create-form input[name="text"]'); input.value='E2E static task'; document.querySelector('#task-create-form').requestSubmit(); return true; })()`);
  await sleep(1000);
  const localTasks = await value(`JSON.parse(localStorage.getItem('libtv-replica:tasks-v1')||'[]').length`);
  check('static task saved', localTasks >= 1, `tasks=${localTasks}`);
  await value(`document.querySelector('[data-view="membership"]').click()`);
  await sleep(800);
  await value(`document.querySelector('[data-buy-item]').click()`);
  await sleep(1000);
  const localOrders = await value(`JSON.parse(localStorage.getItem('libtv-replica:orders-v1')||'[]').length`);
  check('static order saved', localOrders >= 1, `orders=${localOrders}`);
  await send('Network.setBlockedURLs', { urls: [] });

  await value(`localStorage.setItem('fc-import-project', JSON.stringify({ title:'E2E Film', prompt:'brief', aspectRatio:'9:16', storyboard:[{ scene:'Scene 1', visual:'E2E storyboard visual', seconds:4, shotSize:'近景', movement:'推进' }] }))`);
  const studioUrl = await value(`new URL('libtv-studio/index.html?title=E2E%20Film&prompt=brief&aspect=9:16', document.baseURI).href`);
  await value(`location.href=${JSON.stringify(studioUrl)}`);
  await sleep(2200);
  const imported = await value(`({ open: document.querySelector('#project-dialog')?.open, name: document.querySelector('#project-name')?.value })`);
  check('studio brief import', imported.open && imported.name === 'E2E Film', JSON.stringify(imported));
  await value(`document.querySelector('#project-form').requestSubmit()`);
  await sleep(900);
  const storyboardVisible = await value(`document.querySelector('.imported-storyboard')?.innerText.includes('E2E storyboard visual') || false`);
  check('storyboard transfer', storyboardVisible);

  console.log(JSON.stringify({ ok: true, checks }, null, 2));
} catch (error) {
  console.log(JSON.stringify({ ok: false, checks, error: String(error) }, null, 2));
  process.exitCode = 1;
} finally {
  ws.close();
}
