const APP_BASE = window.LIBTV_BASE || '/';

// Local server auth: when STUDIO_TOKEN is set on server.app every /api call needs it.
(function installStudioAuth() {
  const nativeFetch = window.fetch.bind(window);
  const TOKEN_KEY = 'libtv-replica:studio-token';
  let asking = null;
  const readToken = () => { try { return localStorage.getItem(TOKEN_KEY) || ''; } catch { return ''; } };
  const storeToken = (token) => {
    try { localStorage.setItem(TOKEN_KEY, token); } catch {}
    // cookie lets <video>/<img> load protected /api/artifacts URLs
    document.cookie = `studio_token=${encodeURIComponent(token)}; path=/; SameSite=Strict`;
  };
  const isApi = (input) => {
    const url = typeof input === 'string' ? input : input?.url || '';
    try { const parsed = new URL(url, location.href); return parsed.origin === location.origin && parsed.pathname.includes('/api/'); }
    catch { return false; }
  };
  const withToken = (init = {}) => {
    const token = readToken();
    if (!token) return init;
    const headers = new Headers(init.headers || {});
    headers.set('X-Studio-Token', token);
    return { ...init, headers };
  };
  if (readToken()) storeToken(readToken());
  window.fetch = async (input, init) => {
    if (!isApi(input)) return nativeFetch(input, init);
    let response = await nativeFetch(input, withToken(init));
    if (response.status === 401) {
      asking = asking || Promise.resolve(window.prompt('本地制作台已开启访问令牌，请输入 STUDIO_TOKEN：') || '');
      const token = (await asking).trim();
      asking = null;
      if (token) { storeToken(token); response = await nativeFetch(input, withToken(init)); }
    }
    return response;
  };
}());
function appUrl(path) {
  return APP_BASE.replace(/\/?$/, '/') + String(path).replace(/^\//, '');
}
function currentAppPath() {
  if (APP_BASE !== '/' && location.pathname.startsWith(APP_BASE)) {
    return '/' + location.pathname.slice(APP_BASE.length).replace(/^\//, '');
  }
  return location.pathname;
}

let works = [
  { title: '毛茸环球宇宙', author: '油条', image: 'assets/cover-01.webp', likes: 40, category: 'short' },
  { title: '山海经', author: '郭同学AIGC', image: 'assets/cover-02.webp', likes: 58, category: 'video' },
  { title: '搭把手', author: '两头人丨AI片场', image: 'assets/cover-03.webp', likes: 156, category: 'short' },
  { title: '国风舞剧《上元诀》剧情概念篇预告', author: 'JuicyOrangeee', image: 'assets/cover-04.webp', likes: 54, category: 'video' },
  { title: '《秋风起》原创国风MV', author: '曾小寻', image: 'assets/cover-05.webp', likes: 57, category: 'music' },
  { title: 'My Name is Evan', author: '小胡的AI奇想', image: 'assets/cover-06.webp', likes: 87, category: 'video' },
  { title: '发芽', author: '熙勐', image: 'assets/cover-07.webp', likes: 57, category: 'short' },
  { title: '《告白日》', author: '舟游Joey', image: 'assets/cover-08.webp', likes: 24, category: 'music' },
  { title: '“取”经', author: '野也也ouy', image: 'assets/cover-09.webp', likes: 46, category: 'short' },
  { title: '甩不掉的毛茸茸', author: '叁小石', image: 'assets/cover-10.webp', likes: 114, category: 'video' },
  { title: '《相思》', author: '米山药', image: 'assets/cover-11.webp', likes: 61, category: 'music' },
  { title: '坐拢点', author: 'ZIv生成中', image: 'assets/cover-12.webp', likes: 17, category: 'short' },
  { title: '看海的人', author: 'ZERO', image: 'assets/cover-13.webp', likes: 8, category: 'video' },
  { title: 'ENDLESS', author: '方大钊', image: 'assets/cover-14.webp', likes: 15, category: 'music' },
  { title: '东方未来复古', author: 'Beichen_', image: 'assets/cover-15.webp', likes: 34, category: 'short' },
  { title: '替海点灯的人', author: '一元AIGC', image: 'assets/cover-16.webp', likes: 17, category: 'video' },
  { title: '科幻电影短片《SASHA》', author: '胡小毅AIGC', image: 'assets/cover-17.webp', likes: 70, category: 'short' },
  { title: '青城山下丨千年缘', author: 'Beichen_', image: 'assets/cover-18.webp', likes: 10, category: 'video' },
  { title: '醉破人间假象真', author: '两头人丨AI片场', image: 'assets/cover-19.webp', likes: 51, category: 'video' },
  { title: '《机关烬》', author: '一苛', image: 'assets/cover-20.webp', likes: 22, category: 'short' },
];

const skillTemplates = [
  ['短片分镜', '把这个想法拆成 6 个连续镜头，写出景别、主体动作、运镜、光线和每镜时长：'],
  ['角色设定', '为这个故事设计主角设定，保持脸型、发型、服装与配饰在不同镜头中一致：'],
  ['产品广告', '把产品卖点改写成 15 秒广告脚本，包含开场钩子、镜头、字幕和结尾 CTA：'],
  ['音乐 MV', '按音乐情绪设计一支 30 秒 MV 的画面段落、色彩和转场节奏：'],
  ['镜头润色', '优化这段画面描述，让主体、构图、镜头运动、光线和风格更具体：'],
  ['故事梗概', '把这个点子扩写成有开端、转折和结尾的短片梗概：'],
  ['角色三视图', '为锁定角色制作正面、侧面、背面三视图，固定脸型、发型、服装、配饰和一致性标记：'],
  ['泰语本地化', '把这段中文脚本改写为自然泰语，按镜头时长压缩，并给出字幕、旁白和泰国文化适配建议：'],
  ['中文歌转泰语', '保留原曲旋律与段落，把中文歌词译配成可演唱的泰语，并标注换气、重音和韵脚：'],
  ['A/B/C 视频段', '把项目拆成 A/B/C 三段，分别绑定角色、场景、音频、运镜和口型，再合并为 30 秒成片：'],
];

const storageKeys = {
  projects: 'libtv-replica:projects',
  history: 'libtv-replica:history',
  likes: 'libtv-replica:likes',
  profile: 'libtv-replica:profile',
  model: 'libtv-replica:model',
  mode: 'libtv-replica:mode',
  promo: 'libtv-replica:promo-dismissed',
  launchDismissed: 'libtv-replica:launch-dismissed',
};

const gallery = document.querySelector('#gallery');
const toast = document.querySelector('#toast');
const search = document.querySelector('#showcase-search');
const promptField = document.querySelector('#prompt');
const dialog = document.querySelector('#app-dialog');
const dialogTitle = document.querySelector('#dialog-title');
const dialogContent = document.querySelector('#dialog-content');
const filePicker = document.querySelector('#file-picker');
const backupPicker = document.querySelector('#backup-picker');
const attachmentTray = document.querySelector('#attachments');
let activeFilter = 'all';
function communityEntryToWork(item) {
  const tags = (item.tags || []).map((tag) => tag.tagLabel || tag).filter(Boolean);
  const tagCodes = (item.tags || []).map((tag) => tag.code || "").filter(Boolean);
  return {
    title: item.name || item.title || '未命名作品',
    author: item.nickname || item.author || 'LibTV 创作者',
    image: item.coverUrl || item.image || '',
    videoUrl: item.finalOutput || item.videoUrl || '',
    likes: Number(item.likeCount ?? item.likes) || 0,
    summary: (item.description || item.summary || '').slice(0, 300),
    publishedAt: item.publishAt || item.createAt || item.publishedAt || '',
    tags, tagCodes,
    templateUuid: item.templateUuid || '', ownerUuid: item.ownerUuid || '',
    category: tagCodes.includes('short_series') ? 'short' : 'video',
    communityFeed: true,
  };
}

(() => {
  const seen = new Set(works.map((work) => `${work.title}|${work.author}`));
  (window.LIBTV_COMMUNITY_FEED || []).forEach((entry) => {
    const key = `${entry.title}|${entry.author}`;
    if (seen.has(key)) return;
    seen.add(key);
    works.push(entry.tagCodes ? { ...entry, category: entry.tagCodes.includes('short_series') ? 'short' : 'video', communityFeed: true } : communityEntryToWork(entry));
  });
})();

let visibleCount = 20;
let activeSort = 'featured';

// Merge the 295 public award records into the showcase without replacing the
// curated local samples. Only public title/author/cover/like data is used.
(() => {
  const awards = window.LIBTV_ACTIVITY_AWARDS || {};
  const seen = new Set(works.map((work) => `${work.title}|${work.author}`));
  Object.entries(awards).forEach(([eventId, list]) => {
    (list || []).forEach((entry) => {
      const title = entry.name || '未命名作品';
      const author = entry.author || 'LibTV 创作者';
      const key = `${title}|${author}`;
      if (seen.has(key)) return;
      seen.add(key);
      const image = entry.coverUrl
        ? entry.coverUrl + (entry.coverUrl.includes('?') ? '&' : '?') + 'x-oss-process=image/resize,w_560,m_lfit/format,webp'
        : 'assets/cover-01.webp';
      works.push({
        title, author, image, likes: Number(entry.likes) || 0,
        videoUrl: entry.videoUrl || '', summary: entry.summary || '', tags: entry.tags || [],
        category: 'video', sourceEvent: eventId, officialAward: true,
        createdAt: entry.publishAt || entry.createAt || '',
      });
    });
  });
})();
let toastTimer;
let pendingUploads = [];
let uploadedAssets = [];
let projects = readStore(storageKeys.projects, []);
let historyEntries = readStore(storageKeys.history, []);
let likes = new Set(readStore(storageKeys.likes, []));
let profile = readStore(storageKeys.profile, null);
let selectedModel = readStore(storageKeys.model, 'SD 2.5 Flash');
let selectedMode = readStore(storageKeys.mode, 'canvas');

function readStore(key, fallback) {
  try {
    const value = localStorage.getItem(key);
    return value ? JSON.parse(value) : fallback;
  } catch {
    return fallback;
  }
}

function newId() {
  return globalThis.crypto?.randomUUID?.() || `local-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

function writeStore(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    showToast('浏览器存储空间不足，部分内容未保存。');
    return false;
  }
}

function escapeHTML(value = '') {
  return String(value).replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('visible');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('visible'), 2400);
}

function showDialog(title, content, onReady) {
  dialog.classList.remove('wide-dialog');
  dialogTitle.textContent = title;
  dialogContent.innerHTML = content;
  if (!dialog.open) dialog.showModal();
  onReady?.();
}

function closeDialog() {
  if (window.taskCenterTimer) { clearInterval(window.taskCenterTimer); window.taskCenterTimer = null; }
  if (dialog.open) dialog.close();
}

function toUnifiedProject(project) {
  const shots = (project.storyboard || []).map((shot, index) => ({
    id: shot.id || `shot-${String(index + 1).padStart(2, '0')}`,
    index: index + 1,
    sceneId: shot.scene || '',
    durationSec: Math.min(30, Math.max(0.5, Number(shot.seconds) || 3)),
    trimStart: Math.max(0, Number(shot.trimStart) || 0),
    transition: shot.transition || 'cut',
    speed: Math.min(4, Math.max(0.25, Number(shot.speed) || 1)),
    look: shot.look || 'none',
    kenBurns: shot.kenBurns || 'none',
    shotSize: shot.shotSize || '',
    cameraMove: shot.movement || '',
    visual: shot.visual || '',
    lighting: shot.lighting || '',
    dialogue: [],
    sfx: shot.note || '',
    referenceIds: Array.isArray(shot.referenceIds) ? shot.referenceIds : [],
    imagePrompt: shot.imagePrompt || shot.visual || '',
    videoPrompt: shot.videoPrompt || [shot.movement, shot.visual].filter(Boolean).join('；'),
    cameraPreset: shot.cameraPreset || null,
    generatedImage: shot.generatedImage || '',
    imageVersions: shot.imageVersions || [],
    generatedVideo: shot.generatedVideo || '',
    videoVersions: shot.videoVersions || [],
    status: ['approved', 'needs_refilm'].includes(shot.reviewStatus) ? shot.reviewStatus : 'draft',
    reviewNote: shot.reviewNote || '',
    assetIds: Array.isArray(shot.assetIds) ? shot.assetIds : [],
  }));
  const duration = shots.reduce((sum, shot) => sum + shot.durationSec, 0);
  return {
    schemaVersion: '1.0', id: project.id, title: project.title,
    format: 'social', aspectRatio: project.aspectRatio || '9:16',
    targetDurationSec: Math.max(1, duration || 30), language: project.language || 'zh-CN',
    style: project.style || 'cinematic', logline: project.logline || '',
    script: { sourceText: project.prompt || '', scenes: [] },
    characters: project.characters || [], locations: project.locations || [], props: project.props || [],
    shots, assets: [], generationJobs: [], timeline: { tracks: [], fps: 30 },
    export: {
      resolution: project.aspectRatio === '16:9' ? '1920x1080' : '1080x1920',
      fps: 30, recipe: 'local_ffmpeg',
    },
    skillsUsed: ['libtv-ai-video', 'storyboard-prompt-builder', 'batch-storyboard-video', 'continuity-refilm'],
    metadata: { source: 'libtv-replica', createdAt: project.createdAt, updatedAt: project.updatedAt, audioUrl: project.audioUrl || '', subtitleStyle: project.subtitleStyle || {}, narrationVolume: project.narrationVolume ?? 1, musicVolume: project.musicVolume ?? 0.25,
      narrationFadeIn: project.narrationFadeIn ?? 0, narrationFadeOut: project.narrationFadeOut ?? 0,
      musicFadeIn: project.musicFadeIn ?? 0, musicFadeOut: project.musicFadeOut ?? 0 },
  };
}

function downloadJsonFile(data, filename) {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url; link.download = filename; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function projectTimestamp(project) {
  return Date.parse(project?.updatedAt || project?.createdAt || '') || 0;
}

function mergeProjects(local, remote) {
  const byId = new Map((local || []).map((project) => [project.id, project]));
  (remote || []).forEach((project) => {
    if (!project?.id) return;
    const current = byId.get(project.id);
    if (!current || projectTimestamp(project) >= projectTimestamp(current)) byId.set(project.id, project);
  });
  return [...byId.values()].sort((a, b) => projectTimestamp(b) - projectTimestamp(a));
}

async function hydrateAppState() {
  if (location.protocol === 'file:') return;
  try {
    const response = await fetch('/api/state/projects');
    const payload = await response.json();
    const remote = Array.isArray(payload.value) ? payload.value : [];
    if (remote.length) {
      projects = mergeProjects(projects, remote);
      writeStore(storageKeys.projects, projects);
      if (document.querySelector('.project-list')) renderProjectList();
    }
    const historyResponse = await fetch('/api/state/history');
    const historyPayload = await historyResponse.json();
    const remoteHistory = Array.isArray(historyPayload.value) ? historyPayload.value : [];
    if (!historyEntries.length && remoteHistory.length) {
      historyEntries = remoteHistory.slice(0, 30);
      writeStore(storageKeys.history, historyEntries);
    }
  } catch {}
}

function syncAppState(key, value) {
  if (location.protocol === 'file:') return Promise.resolve();
  return fetch(`/api/state/${key}`, {
    method: 'PUT', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ value }),
  }).catch(() => {});
}

function syncAssetMetadata(asset) {
  if (location.protocol === 'file:') return;
  fetch('/api/assets', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id: asset.id, name: asset.name, type: asset.type, size: asset.size, createdAt: asset.createdAt, tags: asset.tags || [] }),
  }).catch(() => {});
}

function readLocalTasks() {
  try { return JSON.parse(localStorage.getItem('libtv-replica:tasks-v1') || '[]'); }
  catch { return []; }
}

function writeLocalTasks(tasks) {
  localStorage.setItem('libtv-replica:tasks-v1', JSON.stringify(tasks.slice(0, 100)));
}

function localUsage(tasks) {
  const finished = tasks.filter((task) => ['completed', 'failed'].includes(task.status));
  return {
    total: tasks.length,
    completed: tasks.filter((task) => task.status === 'completed').length,
    failed: tasks.filter((task) => task.status === 'failed').length,
    queued: tasks.filter((task) => task.status === 'queued').length,
    running: tasks.filter((task) => task.status === 'running').length,
    completionRate: finished.length ? tasks.filter((task) => task.status === 'completed').length / finished.length : 0,
    audioSeconds: tasks.reduce((sum, task) => sum + Number(task.result?.seconds || 0), 0),
    totalCost: tasks.reduce((sum, task) => sum + Number(task.cost || 0), 0), currency: 'CREDITS',
  };
}

function readLocalErrors() {
  try { return JSON.parse(localStorage.getItem('libtv-replica:errors-v1') || '[]'); }
  catch { return []; }
}

function reportClientError(message, stack = '') {
  const entry = { message: String(message).slice(0, 2000), stack: String(stack).slice(0, 8000), created_at: new Date().toISOString() };
  try {
    const errors = [entry, ...readLocalErrors()].slice(0, 20);
    localStorage.setItem('libtv-replica:errors-v1', JSON.stringify(errors));
  } catch {}
  if (location.protocol === 'file:') return;
  fetch('/api/client-errors', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(entry),
  }).catch(() => {});
}

window.addEventListener('error', (event) => reportClientError(event.message, event.error?.stack || ''));
window.addEventListener('unhandledrejection', (event) => reportClientError('unhandledrejection', String(event.reason?.stack || event.reason || '')));

function saveProjects() {
  writeStore(storageKeys.projects, projects);
  syncAppState('projects', projects);
}

function saveHistory() {
  const entries = historyEntries.slice(0, 30);
  writeStore(storageKeys.history, entries);
  syncAppState('history', entries);
}

function dateLabel(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '时间未知';
  return new Intl.DateTimeFormat('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' }).format(date);
}

function matchesShowcaseCategory(work, filter) {
  if (filter === 'all') return true;
  const codes = work.tagCodes || [];
  const tags = (work.tags || []).join(' ');
  const text = `${work.title} ${tags}`;
  if (filter === 'viral') return work.likes >= 50 || codes.some((code) => String(code).startsWith('viral_'));
  if (filter === 'canvas') return /画布|工作流|canvas/i.test(text);
  if (filter === 'ads') return codes.includes('marketing_ads') || /广告|TVC|商业/i.test(text);
  if (filter === 'tutorial') return /教程|教学|工作流|tutorial/i.test(text);
  if (filter === 'king') return /王者|机关烬|战舞者|青城山下|孙尚香/.test(text);
  if (filter === 'film') return work.category === 'video' || /影视|电影|剧情|短片/.test(text);
  if (filter === 'anime') return codes.includes('short_animation') || /动画|动漫|二次元|山海经|姬小满|毛茸/.test(text);
  if (filter === 'life') return /生活|教育|Vlog|vlog|发芽|告白日|相思|秋风起/.test(text);
  return true;
}

function renderWorks() {
  const query = search.value.trim().toLowerCase();
  const filtered = works.filter((work) => {
    const matchesCategory = matchesShowcaseCategory(work, activeFilter);
    const searchText = `${work.title} ${work.author} ${work.summary || ''} ${(work.tags || []).join(' ')} ${(work.tagCodes || []).join(' ')}`.toLowerCase();
    const matchesQuery = !query || searchText.includes(query);
    return matchesCategory && matchesQuery;
  });
  if (activeSort === 'likes') filtered.sort((a, b) => b.likes - a.likes);
  if (activeSort === 'newest') filtered.sort((a, b) => workDate(b.createdAt) - workDate(a.createdAt));
  const visibleWorks = filtered.slice(0, visibleCount);

  if (!visibleWorks.length) {
    gallery.innerHTML = '<div class="gallery-empty">没有找到相关作品，试试其他关键词。</div>';
    return;
  }

  gallery.innerHTML = visibleWorks.map((work, index) => {
    const liked = likes.has(work.title);
    return `
      <article class="work-card">
        <div class="work-cover">
          <img src="${work.image}" alt="${escapeHTML(work.title)}" loading="${index < 8 ? 'eager' : 'lazy'}" />
          <div class="work-overlay"></div>
          <button class="like-button ${liked ? 'liked' : ''}" aria-label="${liked ? '取消点赞' : '点赞'} ${escapeHTML(work.title)}" data-like="${escapeHTML(work.title)}"><span>${liked ? '♥' : '♡'}</span><b>${work.likes + (liked ? 1 : 0)}</b></button>
          <button class="process-button" data-process="${escapeHTML(work.title)}">查看创作过程 ↗</button>
        </div>
        <div class="work-meta">
          <div class="avatar" aria-hidden="true">${escapeHTML(work.author.slice(0, 1))}</div>
          <div class="work-copy"><span class="work-title">${escapeHTML(work.title)}</span><button class="work-author" data-author="${escapeHTML(work.author)}">${escapeHTML(work.author)}</button></div>
          <button class="card-menu" aria-label="更多选项" data-work-menu="${escapeHTML(work.title)}">···</button>
        </div>
      </article>`;
  }).join('');

  gallery.querySelectorAll('[data-like]').forEach((button) => button.addEventListener('click', () => {
    const title = button.dataset.like;
    likes.has(title) ? likes.delete(title) : likes.add(title);
    writeStore(storageKeys.likes, [...likes]);
    renderWorks();
  }));
  gallery.querySelectorAll('[data-author]').forEach((button) => button.addEventListener('click', () => openAuthorWorks(button.dataset.author)));
  gallery.querySelectorAll('[data-process]').forEach((button) => button.addEventListener('click', () => openWorkDetails(button.dataset.process)));
  gallery.querySelectorAll('[data-work-menu]').forEach((button) => button.addEventListener('click', () => openWorkDetails(button.dataset.workMenu)));
}

function createProject({ prompt = '', mode = selectedMode, model = selectedModel, attachments = [] } = {}) {
  const title = prompt.trim().split(/[，。！？\n]/)[0].slice(0, 24) || '未命名创作';
  const now = new Date().toISOString();
  const project = { id: newId(), title, prompt, mode, model, attachments, aspectRatio: '9:16', storyboard: [], createdAt: now, updatedAt: now, status: '草稿' };
  projects.unshift(project);
  saveProjects();
  return project;
}

async function importAIEditorProject() {
  const path = window.prompt('输入 AI Editor 项目文件夹或 project.json 的本机绝对路径：');
  if (!path) return;
  try {
    const response = await fetch('/api/integrations/ai-editor/import', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ path }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'import failed');
    const imported = unifiedToLocalProject(result.project);
    projects = [imported, ...projects.filter((item) => item.id !== imported.id)];
    saveProjects();
    closeDialog();
    showToast(`已从 AI Editor 导入「${imported.title}」，共 ${imported.storyboard.length} 镜。`);
    renderProjectList();
  } catch (error) { showToast(`AI Editor 导入失败：${error.message}`); }
}

async function exportAIEditorProject(project) {
  const folderPath = window.prompt('输入导出的 AI Editor 项目文件夹（需为空或不存在）：', '');
  if (!folderPath) return;
  try {
    const response = await fetch('/api/integrations/ai-editor/export', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ project: toUnifiedProject(project), folderPath }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'export failed');
    showToast(`已写入 AI Editor 工程：${result.result.projectJson}`);
  } catch (error) { showToast(`AI Editor 导出失败：${error.message}`); }
}

async function refreshAIEditorStatus() {
  const badge = dialogContent.querySelector('#ai-editor-status');
  if (!badge) return;
  try {
    const response = await fetch('/api/integrations/ai-editor');
    if (!response.ok) throw new Error('unavailable');
    const status = await response.json();
    badge.textContent = status.connected ? `AI Editor：已连接 · ${status.tools} tools` : 'AI Editor：未连接';
    badge.classList.toggle('connected', Boolean(status.connected));
  } catch {
    badge.textContent = 'AI Editor：需本地服务';
  }
}

function renderProjectList() {
  const body = projects.length ? projects.map((project) => `
    <article class="project-row" data-project-search="${escapeHTML(`${project.title} ${project.status} ${project.model}`.toLowerCase())}">
      <div class="project-thumb"><span>${project.mode === 'chat' ? '✧' : '▦'}</span></div>
      <div class="project-info"><strong>${escapeHTML(project.title)}</strong><span>${escapeHTML(project.status)} · ${project.storyboard?.length || 0} 镜头 · ${escapeHTML(project.model)} · ${dateLabel(project.updatedAt)}</span></div>
      <button class="secondary-action" data-duplicate-project="${escapeHTML(project.id)}">复制</button><button class="panel-button" data-open-project="${escapeHTML(project.id)}">打开</button>
    </article>`).join('') : '<div class="empty-state"><span class="empty-icon">▱</span><strong>还没有项目</strong><p>输入创作想法后保存为项目，草稿会保存在这台设备。</p></div>';
  showDialog('我的项目', `
    <div class="panel-intro"><p>本地项目保存在当前浏览器中，不会上传到云端。</p><div class="panel-actions"><span id="ai-editor-status" class="local-badge">AI Editor：检测中</span><button class="secondary-action" data-ai-import>AI Editor 导入</button><button class="secondary-action" data-export-backup>导出备份</button><button class="secondary-action" data-import-backup>导入备份</button><button class="primary-action" data-new-project>＋ 新建项目</button></div></div>
    <input class="academy-search project-search" type="search" placeholder="搜索项目" aria-label="搜索项目" />
    <div class="project-list">${body}</div>
    <div class="panel-footnote">本地体验模式 · ${projects.length} 个项目</div>`, () => {
    refreshAIEditorStatus();
    dialogContent.querySelector('[data-ai-import]')?.addEventListener('click', importAIEditorProject);
    dialogContent.querySelector('[data-new-project]').addEventListener('click', () => {
      const project = createProject({ prompt: promptField.value, attachments: pendingUploads.map((item) => item.id) });
      openProject(project.id);
    });
    dialogContent.querySelector('[data-export-backup]').addEventListener('click', exportBackup);
    dialogContent.querySelector('[data-import-backup]').addEventListener('click', () => backupPicker.click());
    const projectSearch = dialogContent.querySelector('.project-search');
    projectSearch?.addEventListener('input', () => {
      const query = projectSearch.value.trim().toLowerCase();
      dialogContent.querySelectorAll('[data-project-search]').forEach((row) => { row.hidden = Boolean(query) && !row.dataset.projectSearch.includes(query); });
    });
    dialogContent.querySelectorAll('[data-duplicate-project]').forEach((button) => button.addEventListener('click', () => {
      const source = projects.find((item) => item.id === button.dataset.duplicateProject);
      if (!source) return;
      const now = new Date().toISOString();
      const copy = JSON.parse(JSON.stringify(source));
      copy.id = newId();
      copy.title = `${source.title} 副本`.slice(0, 60);
      copy.createdAt = now;
      copy.updatedAt = now;
      projects.unshift(copy);
      saveProjects();
      showToast('项目副本已创建。');
      renderProjectList();
    }));
    dialogContent.querySelectorAll('[data-open-project]').forEach((button) => button.addEventListener('click', () => openProject(button.dataset.openProject)));
  });
}

function snapshotProject(project, label = '自动快照') {
  const data = JSON.parse(JSON.stringify(project));
  delete data.versions;
  project.versions = [{ id: newId(), label, savedAt: new Date().toISOString(), data }, ...(project.versions || [])].slice(0, 10);
}

function openProjectVersions(id) {
  const project = projects.find((item) => item.id === id);
  if (!project) return;
  const versions = project.versions || [];
  showDialog(`版本历史 · ${project.title}`, `
    <div class="version-list">${versions.length ? versions.map((version) => `<article><div><strong>${escapeHTML(version.label)}</strong><small>${dateLabel(version.savedAt)} · ${version.data?.storyboard?.length || 0} 镜</small></div><button class="secondary-action" data-restore-version="${escapeHTML(version.id)}">恢复</button></article>`).join('') : '<div class="academy-empty">暂无历史版本。重新生成分镜前会自动保存当前版本。</div>'}</div>
    <div class="dialog-actions"><button class="secondary-action" data-close-versions>关闭</button></div>`, () => {
    dialogContent.querySelector('[data-close-versions]').addEventListener('click', closeDialog);
    dialogContent.querySelectorAll('[data-restore-version]').forEach((button) => button.addEventListener('click', () => {
      const version = versions.find((item) => item.id === button.dataset.restoreVersion);
      if (!version) return;
      snapshotProject(project, '恢复前快照');
      const restored = JSON.parse(JSON.stringify(version.data));
      restored.versions = project.versions;
      const index = projects.findIndex((item) => item.id === id);
      projects[index] = restored;
      saveProjects();
      showToast('已恢复历史版本，当前状态已另行快照。');
      openProject(id);
    }));
  });
}

function openProject(id) {
  const project = projects.find((item) => item.id === id);
  if (!project) return renderProjectList();
  showDialog(project.title, `
    <form class="project-editor" data-project-form="${escapeHTML(project.id)}">
      <label class="field-label">项目名称<input name="title" maxlength="60" value="${escapeHTML(project.title)}" /></label>
      <label class="field-label">创作描述<textarea name="prompt" rows="5" placeholder="写下创作想法">${escapeHTML(project.prompt)}</textarea></label>
      <label class="field-label">旁白地址<span class="inline-upload"><input name="audioUrl" value="${escapeHTML(project.narrationUrl || project.audioUrl || '')}" placeholder="/api/artifacts/narration.wav" /><button class="secondary-action" type="button" data-upload-audio="audioUrl">上传</button></span></label>
      <label class="field-label">BGM 地址（自动压低于旁白）<span class="inline-upload"><input name="soundtrackUrl" value="${escapeHTML(project.soundtrackUrl || '')}" placeholder="/api/artifacts/bgm.mp3" /><button class="secondary-action" type="button" data-upload-audio="soundtrackUrl">上传</button></span></label>
      <div class="project-volume-settings"><label class="field-label">旁白音量<input name="narrationVolume" type="number" min="0" max="2" step="0.1" value="${Number(project.narrationVolume) || 1}" /></label><label class="field-label">BGM 音量<input name="musicVolume" type="number" min="0" max="1" step="0.05" value="${Number(project.musicVolume) || 0.25}" /></label><label class="field-label">旁白淡入（秒）<input name="narrationFadeIn" type="number" min="0" max="10" step="0.1" value="${Number(project.narrationFadeIn) || 0}" /></label><label class="field-label">旁白淡出（秒）<input name="narrationFadeOut" type="number" min="0" max="10" step="0.1" value="${Number(project.narrationFadeOut) || 0}" /></label><label class="field-label">BGM 淡入（秒）<input name="musicFadeIn" type="number" min="0" max="10" step="0.1" value="${Number(project.musicFadeIn) || 0}" /></label><label class="field-label">BGM 淡出（秒）<input name="musicFadeOut" type="number" min="0" max="10" step="0.1" value="${Number(project.musicFadeOut) || 0}" /></label></div>
      <label class="field-label">画幅比例<select name="aspectRatio"><option value="9:16" ${project.aspectRatio === '9:16' ? 'selected' : ''}>9:16 · 竖屏短视频</option><option value="16:9" ${project.aspectRatio === '16:9' ? 'selected' : ''}>16:9 · 横屏视频</option><option value="1:1" ${project.aspectRatio === '1:1' ? 'selected' : ''}>1:1 · 方形画面</option><option value="4:5" ${project.aspectRatio === '4:5' ? 'selected' : ''}>4:5 · 竖版海报</option></select></label>
      <div class="project-subtitle-settings"><label class="field-label">字幕位置<select name="subtitlePosition"><option value="bottom" ${(project.subtitleStyle?.position || 'bottom') === 'bottom' ? 'selected' : ''}>底部</option><option value="top" ${project.subtitleStyle?.position === 'top' ? 'selected' : ''}>顶部</option></select></label><label class="field-label">字幕字号<input name="subtitleSize" type="number" min="12" max="56" value="${Number(project.subtitleStyle?.fontSize) || 20}" /></label><label class="field-label">描边粗细<input name="subtitleOutline" type="number" min="0" max="6" value="${Number(project.subtitleStyle?.outline) || 2}" /></label></div>
      <div class="project-facts"><span>模式：${project.mode === 'chat' ? '对话创作' : '画布创作'}</span><span>模型：${escapeHTML(project.model)}</span><span>镜头：${project.storyboard?.length || 0}</span><span>状态：${escapeHTML(project.status)}</span></div>
      <div class="project-next-step"><div><strong>导演台 / 分镜</strong><span>${project.storyboard?.length ? `${project.storyboard.length} 个镜头 · 可继续编辑` : '把创作描述整理成镜头草案'}</span></div><div><button class="secondary-action" type="button" data-generate-board="${escapeHTML(project.id)}">${project.storyboard?.length ? '重新生成草案' : '生成分镜草案'}</button><button class="primary-action" type="button" data-open-director="${escapeHTML(project.id)}">打开导演台</button><a class="secondary-action framecraft-link" target="_blank" rel="noopener" href="${escapeHTML('libtv-studio/index.html?title=' + encodeURIComponent(project.title) + '&prompt=' + encodeURIComponent(project.prompt || '') + '&aspect=' + encodeURIComponent(project.aspectRatio || '9:16'))}">Framecraft 制作台 ↗</a></div></div>
      <div class="dialog-actions spread"><button class="danger-action" type="button" data-delete-project="${escapeHTML(project.id)}">删除项目</button><div><button class="secondary-action" type="button" data-project-versions>版本历史</button><button class="secondary-action" type="button" data-ai-export>AI Editor 导出</button><button class="secondary-action" type="button" data-delivery="${escapeHTML(project.id)}">交付检查</button><button class="secondary-action" type="button" data-publish-kit="${escapeHTML(project.id)}">发布包</button><button class="secondary-action" type="button" data-export-unified>导出 project.json</button><button class="secondary-action" type="button" data-load-project="${escapeHTML(project.id)}">载入创作区</button><button class="primary-action" type="submit">保存</button></div></div>
    </form>`, () => {
    const form = dialogContent.querySelector('[data-project-form]');
    form.querySelectorAll('[name="narrationVolume"],[name="musicVolume"],[name="narrationFadeIn"],[name="narrationFadeOut"],[name="musicFadeIn"],[name="musicFadeOut"]').forEach((field) => field.addEventListener('change', () => {
      project.narrationVolume = Math.min(2, Math.max(0, Number(form.elements.narrationVolume.value) || 1));
      project.musicVolume = Math.min(1, Math.max(0, Number(form.elements.musicVolume.value) || 0.25));
      ['narrationFadeIn', 'narrationFadeOut', 'musicFadeIn', 'musicFadeOut'].forEach((key) => {
        project[key] = Math.min(10, Math.max(0, Number(form.elements[key].value) || 0));
      });
      project.updatedAt = new Date().toISOString();
      saveProjects();
    }));
    form.querySelectorAll('[name="subtitlePosition"],[name="subtitleSize"],[name="subtitleOutline"]').forEach((field) => field.addEventListener('change', () => {
      project.subtitleStyle = {
        position: form.elements.subtitlePosition.value,
        fontSize: Math.min(56, Math.max(12, Number(form.elements.subtitleSize.value) || 20)),
        outline: Math.min(6, Math.max(0, Number(form.elements.subtitleOutline.value) || 2)),
      };
      project.updatedAt = new Date().toISOString();
      saveProjects();
    }));
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      const data = new FormData(form);
      project.title = String(data.get('title')).trim() || '未命名创作';
      project.prompt = String(data.get('prompt')).trim();
      project.aspectRatio = String(data.get('aspectRatio'));
      project.audioUrl = String(data.get('audioUrl') || '').trim();
      project.narrationUrl = project.audioUrl;
      project.soundtrackUrl = String(data.get('soundtrackUrl') || '').trim();
      project.updatedAt = new Date().toISOString();
      saveProjects();
      showToast('项目已保存在本地。');
      renderProjectList();
    });
    dialogContent.querySelectorAll('[data-upload-audio]').forEach((button) => button.addEventListener('click', async () => {
      const url = await uploadArtifactFile('audio/*');
      if (url) { form.elements[button.dataset.uploadAudio].value = url; showToast('音频已上传，点“保存”生效。'); }
    }));
    dialogContent.querySelector('[data-delete-project]').addEventListener('click', () => {
      projects = projects.filter((item) => item.id !== project.id);
      saveProjects();
      renderProjectList();
      showToast('项目已删除。');
    });
    dialogContent.querySelector('[data-generate-board]').addEventListener('click', () => {
      if (project.storyboard?.length && !window.confirm('重新生成会覆盖当前分镜编辑，继续吗？')) return;
      project.title = String(new FormData(form).get('title')).trim() || '未命名创作';
      project.prompt = String(new FormData(form).get('prompt')).trim();
      project.aspectRatio = String(new FormData(form).get('aspectRatio'));
      project.audioUrl = String(new FormData(form).get('audioUrl') || '').trim();
      project.narrationUrl = project.audioUrl;
      project.soundtrackUrl = String(new FormData(form).get('soundtrackUrl') || '').trim();
      snapshotProject(project, '重新生成分镜前');
      project.storyboard = makeStoryboard(project.prompt);
      project.updatedAt = new Date().toISOString();
      saveProjects();
      openDirectorBoard(project.id);
    });
    dialogContent.querySelector('.framecraft-link')?.addEventListener('click', () => {
      project.title = String(new FormData(form).get('title')).trim() || '未命名创作';
      project.prompt = String(new FormData(form).get('prompt')).trim();
      project.aspectRatio = String(new FormData(form).get('aspectRatio'));
      project.audioUrl = String(new FormData(form).get('audioUrl') || '').trim();
      project.narrationUrl = project.audioUrl;
      project.soundtrackUrl = String(new FormData(form).get('soundtrackUrl') || '').trim();
      project.updatedAt = new Date().toISOString();
      saveProjects();
      try { localStorage.setItem('fc-import-project', JSON.stringify(project)); } catch {}
    });
    dialogContent.querySelector('[data-open-director]').addEventListener('click', () => {
      project.title = String(new FormData(form).get('title')).trim() || '未命名创作';
      project.prompt = String(new FormData(form).get('prompt')).trim();
      project.aspectRatio = String(new FormData(form).get('aspectRatio'));
      project.audioUrl = String(new FormData(form).get('audioUrl') || '').trim();
      project.narrationUrl = project.audioUrl;
      project.soundtrackUrl = String(new FormData(form).get('soundtrackUrl') || '').trim();
      saveProjects();
      openDirectorBoard(project.id);
    });
    dialogContent.querySelector('[data-project-versions]').addEventListener('click', () => openProjectVersions(project.id));
    dialogContent.querySelector('[data-ai-export]').addEventListener('click', () => {
      project.title = String(new FormData(form).get('title')).trim() || project.title;
      project.prompt = String(new FormData(form).get('prompt')).trim();
      project.aspectRatio = String(new FormData(form).get('aspectRatio'));
      exportAIEditorProject(project);
    });
    dialogContent.querySelector('[data-delivery]').addEventListener('click', () => openDelivery(project.id));
    dialogContent.querySelector('[data-publish-kit]').addEventListener('click', () => openPublishKit(project.id));
    dialogContent.querySelector('[data-export-unified]').addEventListener('click', () => {
      project.title = String(new FormData(form).get('title')).trim() || '未命名创作';
      project.prompt = String(new FormData(form).get('prompt')).trim();
      project.aspectRatio = String(new FormData(form).get('aspectRatio'));
      project.audioUrl = String(new FormData(form).get('audioUrl') || '').trim();
      project.narrationUrl = project.audioUrl;
      project.soundtrackUrl = String(new FormData(form).get('soundtrackUrl') || '').trim();
      const unified = toUnifiedProject(project);
      downloadJsonFile(unified, `${project.title.replace(/[^\w\u4e00-\u9fff-]+/g, '-').slice(0, 40) || 'libtv-project'}.project.json`);
      showToast(`已导出统一 project.json（${unified.shots.length} 镜），可用 studio.cli 转入 AI Editor。`);
    });
    dialogContent.querySelector('[data-load-project]').addEventListener('click', () => {
      promptField.value = project.prompt;
      setMode(project.mode);
      setModel(project.model, false);
      closeDialog();
      document.querySelector('#create').scrollIntoView({ behavior: 'smooth' });
      showToast('项目描述已载入创作区。');
    });
  });
}

function makeStoryboard(prompt) {
  const text = prompt.trim();
  const fragments = text
    ? text.split(/[。！？；;\n]+/).map((part) => part.trim()).filter(Boolean).slice(0, 6)
    : [];
  const beats = fragments.length ? fragments : ['建立故事的环境与氛围', '主体出场并开始行动', '用关键细节推进情绪', '收束画面并留下记忆点'];
  const shotSizes = ['远景', '中景', '近景', '特写', '中景', '全景'];
  const cameraMoves = ['缓慢推进', '跟随主体移动', '轻微横移', '停留在关键细节', '缓慢拉远', '平稳定镜'];
  return beats.map((beat, index) => ({
    id: newId(),
    scene: `段落 ${index + 1}`,
    visual: fragments.length ? `呈现：${beat}` : beat,
    shotSize: shotSizes[index % shotSizes.length],
    movement: cameraMoves[index % cameraMoves.length],
    seconds: index === 0 ? 4 : 3,
    note: '',
  }));
}

function createShot(index) {
  return { id: newId(), scene: `段落 ${index + 1}`, visual: '补充主体、动作、环境和画面重点。', shotSize: '中景', movement: '缓慢推进', seconds: 3, note: '' };
}

function storyboardMarkdown(project) {
  const rows = (project.storyboard || []).map((shot, index) => [
    `镜头 ${index + 1}`,
    shot.scene,
    `${Math.max(1, Number(shot.seconds) || 1)} 秒`,
    shot.shotSize,
    shot.movement,
    `${Number(shot.trimStart) || 0}s / ${shot.transition || 'cut'}`,
    shot.visual,
    shot.note || '',
  ].map((cell) => String(cell).replace(/[|\r\n]+/g, ' ')));
  return [
    `# ${project.title} · 分镜稿`,
    '',
    `- 画幅：${project.aspectRatio || '9:16'}`,
    `- 参考模型：${project.model}`,
    `- 总时长：${(project.storyboard || []).reduce((total, shot) => total + Math.max(1, Number(shot.seconds) || 1), 0)} 秒`,
    '- 说明：本稿由本地模板整理，需人工确认；不是 AI 生成结果。',
    '',
    '| 镜头 | 段落 | 时长 | 景别 | 运镜 | 入点 / 转场 | 画面描述 | 备注 / 字幕 |',
    '| --- | --- | ---: | --- | --- | --- | --- | --- |',
    ...rows.map((row) => `| ${row.join(' | ')} |`),
    '',
  ].join('\n');
}

function exportStoryboard(project) {
  const blob = new Blob([storyboardMarkdown(project)], { type: 'text/markdown;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `storyboard-${project.id}.md`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  showToast('分镜稿已导出为 Markdown。');
}

function srtTimestamp(seconds) {
  const totalMs = Math.max(0, Math.round(seconds * 1000));
  const h = Math.floor(totalMs / 3600000);
  const m = Math.floor((totalMs % 3600000) / 60000);
  const s = Math.floor((totalMs % 60000) / 1000);
  const ms = totalMs % 1000;
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')},${String(ms).padStart(3, '0')}`;
}

function edlTimecode(seconds, fps = 30) {
  const totalFrames = Math.max(0, Math.round(seconds * fps));
  const f = totalFrames % fps;
  const totalSeconds = Math.floor(totalFrames / fps);
  const s = totalSeconds % 60;
  const m = Math.floor(totalSeconds / 60) % 60;
  const h = Math.floor(totalSeconds / 3600);
  return [h, m, s, f].map((value) => String(value).padStart(2, '0')).join(':');
}

function projectToSRT(project) {
  let cursor = 0;
  let subtitleIndex = 1;
  const blocks = [];
  (project.storyboard || []).forEach((shot) => {
    const start = cursor;
    const duration = Math.min(30, Math.max(0.5, Number(shot.seconds) || 3));
    cursor += duration;
    const text = String(shot.note || '').trim();
    if (!text) return;
    blocks.push(`${subtitleIndex++}\n${srtTimestamp(start)} --> ${srtTimestamp(cursor)}\n${text}\n`);
  });
  return blocks.join('\n');
}

function projectToEDL(project, fps = 30) {
  let cursor = 0;
  const lines = [`TITLE: ${project.title || 'LibTV Project'}`, 'FCM: NON-DROP FRAME', ''];
  (project.storyboard || []).forEach((shot, index) => {
    const start = cursor;
    const duration = Math.min(30, Math.max(0.5, Number(shot.seconds) || 3));
    cursor += duration;
    const input = edlTimecode(start, fps);
    const output = edlTimecode(cursor, fps);
    const trimStart = Math.max(0, Number(shot.trimStart) || 0);
    const sourceIn = edlTimecode(trimStart, fps);
    const sourceOut = edlTimecode(trimStart + duration, fps);
    lines.push(`${String(index + 1).padStart(3, '0')}  AX       V     C        ${sourceIn} ${sourceOut} ${input} ${output}`);
    lines.push(`* FROM CLIP NAME: SHOT_${String(index + 1).padStart(2, '0')}${shot.scene ? `_${String(shot.scene).replace(/\s+/g, '_')}` : ''}`);
    if (shot.transition === 'fade') lines.push('* TRANSITION: FADE 00:00:00:06');
    if (shot.cameraPreset) lines.push(`* CAMERA: ${shot.cameraPreset.lens || ''} YAW ${shot.cameraPreset.yaw ?? 0} PITCH ${shot.cameraPreset.pitch ?? 0}`);
  });
  return lines.join('\n') + '\n';
}

function csvCell(value) {
  const text = String(value ?? '');
  return /[",\n\r]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

function projectToCSV(project) {
  const header = ['shot', 'scene', 'durationSec', 'trimStart', 'speed', 'look', 'kenBurns', 'transition', 'shotSize', 'cameraMove', 'visual', 'dialogueOrNote', 'imagePrompt', 'videoPrompt', 'status', 'cameraLens', 'cameraYaw', 'cameraPitch'];
  const rows = (project.storyboard || []).map((shot, index) => [
    index + 1, shot.scene || '', shot.seconds || 3, shot.trimStart || 0, shot.speed || 1, shot.look || 'none', shot.kenBurns || 'none', shot.transition || 'cut', shot.shotSize || '', shot.movement || '',
    shot.visual || '', shot.note || '', shot.imagePrompt || shot.visual || '',
    shot.videoPrompt || '', shot.reviewStatus || shot.status || 'draft',
    shot.cameraPreset?.lens || '', shot.cameraPreset?.yaw ?? '', shot.cameraPreset?.pitch ?? '',
  ]);
  return '﻿' + [header, ...rows].map((row) => row.map(csvCell).join(',')).join('\r\n');
}

function unifiedToLocalProject(data) {
  const now = new Date().toISOString();
  return {
    id: typeof data.id === 'string' ? data.id : newId(),
    title: String(data.title || '导入的统一项目').slice(0, 60),
    prompt: data.script?.sourceText || data.logline || '',
    mode: 'canvas', model: 'SD 2.5 Flash', status: '草稿',
    aspectRatio: ['9:16', '16:9', '1:1', '4:5'].includes(data.aspectRatio) ? data.aspectRatio : '9:16',
    createdAt: data.metadata?.createdAt || now, updatedAt: data.metadata?.updatedAt || now,
    audioUrl: data.metadata?.audioUrl || data.audioUrl || '',
    subtitleStyle: data.metadata?.subtitleStyle || data.subtitleStyle || {},
    narrationVolume: Number(data.metadata?.narrationVolume ?? data.narrationVolume ?? 1),
    musicVolume: Number(data.metadata?.musicVolume ?? data.musicVolume ?? 0.25),
    narrationFadeIn: Number(data.metadata?.narrationFadeIn ?? 0), narrationFadeOut: Number(data.metadata?.narrationFadeOut ?? 0),
    musicFadeIn: Number(data.metadata?.musicFadeIn ?? 0), musicFadeOut: Number(data.metadata?.musicFadeOut ?? 0),
    storyboard: (data.shots || []).map((shot, index) => ({
      id: shot.id || newId(), scene: shot.sceneId || `段落 ${index + 1}`,
      visual: shot.visual || shot.imagePrompt || '', shotSize: shot.shotSize || '',
      movement: shot.cameraMove || '', seconds: Number(shot.durationSec) || 3,
      trimStart: Number(shot.trimStart) || 0,
      transition: shot.transition || 'cut',
      speed: Math.min(4, Math.max(0.25, Number(shot.speed) || 1)),
    look: shot.look || 'none',
    kenBurns: shot.kenBurns || 'none',
      cameraPreset: shot.cameraPreset || null,
      note: shot.sfx || '', imagePrompt: shot.imagePrompt || '', videoPrompt: shot.videoPrompt || '',
      generatedImage: shot.generatedImage || '', imageUrl: shot.imageUrl || shot.generatedImage || '',
      imageVersions: shot.imageVersions || [], generationStatus: shot.generationStatus || '',
      generatedVideo: shot.generatedVideo || '', videoUrl: shot.videoUrl || shot.generatedVideo || '',
      videoVersions: shot.videoVersions || [],
      reviewStatus: ['approved', 'needs_refilm'].includes(shot.status) ? shot.status : 'draft',
      reviewNote: shot.reviewNote || '',
    })),
  };
}

function downloadTextFile(filename, text, type = 'text/plain;charset=utf-8') {
  const blob = new Blob([text], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url; link.download = filename; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function generationTaskDrafts(project, kind, onlyWithImage = false, onlyApproved = false) {
  return (project.storyboard || []).map((shot, index) => ({ shot, index })).filter(({ shot }) => {
    const hasImage = shot.generatedImage || shot.imageUrl;
    return (!onlyWithImage || hasImage) && (!onlyApproved || shot.reviewStatus === 'approved');
  }).map(({ shot, index }) => ({
    kind,
    status: 'pending_provider',
    payload: {
      projectId: project.id, shotId: shot.id || `shot-${index + 1}`, shotIndex: index + 1,
      prompt: shot.imagePrompt || shot.visual || '',
      videoPrompt: shot.videoPrompt || [shot.movement, shot.visual].filter(Boolean).join('；'),
    cameraPreset: shot.cameraPreset || null,
      aspectRatio: project.aspectRatio || '9:16',
      referenceIds: shot.referenceIds || [], provider: null,
      imageUrl: shot.generatedImage || shot.imageUrl || '',
      firstFrameUrl: shot.generatedImage || shot.imageUrl || '',
    },
  }));
}

function uploadArtifactFile(accept) {
  return new Promise((resolve) => {
    const picker = document.createElement('input');
    picker.type = 'file'; picker.accept = accept;
    picker.addEventListener('change', async () => {
      const file = picker.files?.[0];
      if (!file) return resolve('');
      try {
        showToast(`正在上传 ${file.name}…`);
        const response = await fetch(`/api/artifacts/upload?name=${encodeURIComponent(file.name)}`, {
          method: 'POST', headers: { 'Content-Type': file.type || 'application/octet-stream' }, body: file,
        });
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.error || 'upload failed');
        resolve(payload.artifactUrl);
      } catch (error) { showToast(`上传失败：${error.message}（需要本地 server.app）`); resolve(''); }
    });
    picker.click();
  });
}

let taskWatchTimer = null;
const taskWatchSeen = new Map();
function watchServerTasks() {
  if (location.protocol === 'file:' || taskWatchTimer) return;
  const tick = async () => {
    try {
      const response = await fetch('/api/tasks');
      if (!response.ok) throw new Error('tasks unavailable');
      const { tasks = [] } = await response.json();
      let finishedNow = 0;
      tasks.forEach((task) => {
        const before = taskWatchSeen.get(task.id);
        if (before && before !== task.status && ['completed', 'failed'].includes(task.status)) {
          finishedNow += 1;
          if (task.status === 'failed') showToast(`任务失败：${task.kind} · ${String(task.result?.error || '').slice(0, 80)}`);
          else if (task.kind === 'render.timeline') showToast(task.result?.draft ? '草稿成片已生成，可在交付检查预览。' : '正式成片已生成并回写到项目。');
        }
        taskWatchSeen.set(task.id, task.status);
      });
      if (finishedNow) await hydrateAppState();
      const active = tasks.some((task) => ['queued', 'running'].includes(task.status));
      taskWatchTimer = active ? setTimeout(tick, 3000) : null;
    } catch { taskWatchTimer = null; }
  };
  taskWatchTimer = setTimeout(tick, 500);
}

async function submitGenerationBatch(project, kind, button, onlyWithImage = false, onlyApproved = false) {
  const drafts = generationTaskDrafts(project, kind, onlyWithImage, onlyApproved);
  if (!drafts.length) { showToast(onlyApproved ? '还没有“已生成首帧且审阅通过”的镜头。' : onlyWithImage ? '还没有已生成首帧的镜头，请先批量出图。' : '先添加镜头或生成分镜草案。'); return; }
  if (!window.confirm(`将为 ${drafts.length} 个镜头创建${kind === 'image.generate' ? '图像' : '视频'}任务，Provider 未开通前保持 pending_provider。继续吗？`)) return;
  if (button) button.disabled = true;
  let failedAt = -1;
  for (let i = 0; i < drafts.length; i += 1) {
    try {
      const response = await fetch('/api/tasks', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(drafts[i]),
      });
      if (!response.ok) throw new Error('create failed');
    } catch { failedAt = i; break; }
  }
  if (failedAt >= 0) {
    const local = readLocalTasks();
    const timestamp = new Date().toISOString();
    drafts.slice(failedAt).forEach((draft) => local.unshift({
      id: `browser_${crypto.randomUUID()}`, ...draft, result: {}, cost: 0,
      created_at: timestamp, updated_at: timestamp,
    }));
    writeLocalTasks(local);
    showToast(`已写入浏览器任务队列：${drafts.length - failedAt} 个；连接本地服务后可统一管理。`);
  } else {
    showToast(`已创建 ${drafts.length} 个待配置 Provider 的任务，未产生生成结果。`);
  }
  if (button) button.disabled = false;
}

function openDirectorBoard(id) {
  const project = projects.find((item) => item.id === id);
  if (!project) return renderProjectList();
  if (!Array.isArray(project.storyboard)) project.storyboard = [];
  const attachedAssets = uploadedAssets.filter((asset) => (project.attachments || []).includes(asset.id));
  const assetOptions = attachedAssets.map((asset) => `<option value="${escapeHTML(asset.id)}">${escapeHTML(asset.name)}</option>`).join('');
  const totalSeconds = project.storyboard.reduce((total, shot) => total + Math.max(1, Number(shot.seconds) || 1), 0);
  const cards = project.storyboard.map((shot, index) => `
    <article class="shot-card" data-shot-card="${index}">
      <header class="shot-card-header"><div class="shot-number">${String(index + 1).padStart(2, '0')}</div><div class="shot-card-title"><strong>镜头 ${index + 1}</strong><span>${Math.max(1, Number(shot.seconds) || 1)} 秒</span></div><div class="shot-order"><button type="button" aria-label="上移镜头" data-move-shot="${index}" data-direction="-1" ${index === 0 ? 'disabled' : ''}>↑</button><button type="button" aria-label="下移镜头" data-move-shot="${index}" data-direction="1" ${index === project.storyboard.length - 1 ? 'disabled' : ''}>↓</button><button type="button" aria-label="复制镜头" data-duplicate-shot="${index}">⧉</button><button type="button" class="shot-delete" aria-label="删除镜头" data-delete-shot="${index}">×</button></div></header>
      ${shot.generatedImage ? `<a class="shot-generated-preview" href="${escapeHTML(shot.generatedImage)}" target="_blank" rel="noopener"><img src="${escapeHTML(shot.generatedImage)}" alt="镜头 ${index + 1} 生成图" loading="lazy"><span>当前版本 · 点击查看原图</span></a>` : ''}
      ${(shot.imageVersions || []).length > 1 ? `<label class="field-label shot-version-label">历史版本<select data-shot-image-version="${index}">${shot.imageVersions.slice().reverse().map((version, reverseIndex) => `<option value="${escapeHTML(version.url)}" ${version.url === shot.generatedImage ? 'selected' : ''}>v${shot.imageVersions.length - reverseIndex} · ${escapeHTML(String(version.createdAt || '').slice(0, 16).replace('T', ' '))}</option>`).join('')}</select></label>` : ''}
      ${shot.generatedVideo ? `<video class="shot-generated-video" controls preload="metadata" src="${escapeHTML(shot.generatedVideo)}"></video>` : ''}
      <div class="shot-fields">
        <label class="field-label">段落 / 情绪<input data-shot-index="${index}" data-shot-field="scene" maxlength="80" value="${escapeHTML(shot.scene || '')}" /></label>
        <label class="field-label">画面描述<textarea data-shot-index="${index}" data-shot-field="visual" rows="3" placeholder="主体、动作、环境、光线">${escapeHTML(shot.visual || '')}</textarea></label>
        <div class="shot-specs"><label class="field-label">素材入点（秒）<input data-shot-index="${index}" data-shot-field="trimStart" type="number" min="0" step="0.1" value="${Number(shot.trimStart) || 0}" /></label><label class="field-label">景别<select data-shot-index="${index}" data-shot-field="shotSize">${['大远景', '远景', '全景', '中景', '近景', '特写'].map((option) => `<option ${shot.shotSize === option ? 'selected' : ''}>${option}</option>`).join('')}</select></label><label class="field-label">时长（秒）<input data-shot-index="${index}" data-shot-field="seconds" type="number" min="1" max="30" value="${Math.min(30, Math.max(1, Number(shot.seconds) || 1))}" /></label></div>
        <label class="field-label">运镜<input data-shot-index="${index}" data-shot-field="movement" maxlength="80" value="${escapeHTML(shot.movement || '')}" placeholder="固定、推近、跟拍…" /></label>
        <label class="field-label">速度<input data-shot-index="${index}" data-shot-field="speed" type="number" min="0.25" max="4" step="0.25" value="${Number(shot.speed) || 1}" /></label><label class="field-label">图片运镜<select data-shot-index="${index}" data-shot-field="kenBurns"><option value="none" ${(shot.kenBurns || 'none') === 'none' ? 'selected' : ''}>静止</option><option value="zoom_in" ${shot.kenBurns === 'zoom_in' ? 'selected' : ''}>缓慢推近</option><option value="zoom_out" ${shot.kenBurns === 'zoom_out' ? 'selected' : ''}>缓慢拉远</option><option value="pan_left" ${shot.kenBurns === 'pan_left' ? 'selected' : ''}>向左平移</option><option value="pan_right" ${shot.kenBurns === 'pan_right' ? 'selected' : ''}>向右平移</option></select></label><label class="field-label">调色<select data-shot-index="${index}" data-shot-field="look"><option value="none" ${(shot.look || 'none') === 'none' ? 'selected' : ''}>原色</option><option value="cinematic" ${shot.look === 'cinematic' ? 'selected' : ''}>电影感</option><option value="warm" ${shot.look === 'warm' ? 'selected' : ''}>暖色</option><option value="cool" ${shot.look === 'cool' ? 'selected' : ''}>冷色</option><option value="mono" ${shot.look === 'mono' ? 'selected' : ''}>黑白</option></select></label><label class="field-label">转场<select data-shot-index="${index}" data-shot-field="transition"><option value="cut" ${(shot.transition || 'cut') === 'cut' ? 'selected' : ''}>硬切</option><option value="fade" ${shot.transition === 'fade' ? 'selected' : ''}>淡入淡出</option></select></label>
        <button class="secondary-action shot-camera-apply" type="button" data-apply-camera="${index}">${shot.cameraPreset ? `3D 已关联 · ${escapeHTML(shot.cameraPreset.lens)} · 点击更换` : '应用 3D 机位'}</button>
        <label class="field-label">参考素材<select data-shot-index="${index}" data-shot-field="assetId"><option value="">不关联素材</option>${shot.assetId && !attachedAssets.some((asset) => asset.id === shot.assetId) ? '<option value="" disabled>原素材不在此浏览器</option>' : ''}${assetOptions.replace(`value="${escapeHTML(shot.assetId || '')}"`, `value="${escapeHTML(shot.assetId || '')}" selected`)}</select></label>
        <label class="field-label">台词 / 旁白 / 字幕<input data-shot-index="${index}" data-shot-field="note" maxlength="160" value="${escapeHTML(shot.note || '')}" placeholder="填写后可导出 SRT；也可写制作备注" /></label>
        <div class="shot-review-row"><label class="field-label">审阅状态<select data-shot-index="${index}" data-shot-field="reviewStatus"><option value="draft" ${(!shot.reviewStatus || shot.reviewStatus === 'draft') ? 'selected' : ''}>待审阅</option><option value="approved" ${shot.reviewStatus === 'approved' ? 'selected' : ''}>通过</option><option value="needs_refilm" ${shot.reviewStatus === 'needs_refilm' ? 'selected' : ''}>需重拍</option></select></label><label class="field-label">审阅意见<input data-shot-index="${index}" data-shot-field="reviewNote" maxlength="200" value="${escapeHTML(shot.reviewNote || '')}" placeholder="穿帮、表演、连续性、修改建议" /></label></div>
      </div>
    </article>`).join('');
  const timeline = project.storyboard.map((shot, index) => `<div class="timeline-segment" data-timeline-segment="${index}" title="镜头 ${index + 1} · ${Math.max(1, Number(shot.seconds) || 1)} 秒"><span>${index + 1}</span></div>`).join('');
  showDialog(`${project.title} · 导演台`, `
    <div class="director-toolbar"><div><span class="dialog-lead">本地分镜草案 · 手动编辑后自动保存</span><span class="board-save-state" id="board-save-state">已保存</span><span class="board-review-summary" id="board-review-summary"></span></div><div class="director-actions"><button class="secondary-action" type="button" data-board-back>项目详情</button><button class="secondary-action" type="button" data-export-storyboard>导出分镜</button><button class="secondary-action" type="button" data-export-srt>导出 SRT</button><button class="secondary-action" type="button" data-export-edl>导出 EDL</button><label class="board-review-filter">审阅筛选<select id="board-review-filter"><option value="all">全部镜头</option><option value="draft">待审阅</option><option value="needs_refilm">需重拍</option><option value="approved">已通过</option></select></label><button class="secondary-action" type="button" data-approve-filter>当前筛选全部通过</button><button class="secondary-action" type="button" data-export-review>审阅报告</button><button class="secondary-action" type="button" data-export-render>渲染计划</button><button class="primary-action" type="button" data-render-mp4>渲染 MP4</button><button class="secondary-action" type="button" data-export-csv>导出 CSV</button><button class="secondary-action" type="button" data-batch-image>批量出图</button><button class="secondary-action" type="button" data-batch-video>批量视频</button><button class="secondary-action" type="button" data-image-to-video>已通过图生视频</button><label class="batch-duration">批量时长<input id="batch-duration" type="number" min="1" max="30" step="0.5" value="3" /><span>秒</span><button class="secondary-action" type="button" data-apply-duration>应用到全部</button></label><button class="primary-action" type="button" data-add-shot>＋ 添加镜头</button></div></div>
    <div class="board-config"><label class="field-label">画幅比例<select id="board-aspect"><option value="9:16" ${project.aspectRatio === '9:16' ? 'selected' : ''}>9:16 竖屏</option><option value="16:9" ${project.aspectRatio === '16:9' ? 'selected' : ''}>16:9 横屏</option><option value="1:1" ${project.aspectRatio === '1:1' ? 'selected' : ''}>1:1 方形</option><option value="4:5" ${project.aspectRatio === '4:5' ? 'selected' : ''}>4:5 竖版</option></select></label><div class="board-total"><span>镜头数</span><strong id="board-shot-count">${project.storyboard.length}</strong></div><div class="board-total"><span>预估时长</span><strong id="board-total-seconds">${totalSeconds}s</strong></div><span class="template-disclaimer">模板草案，不是 AI 生成</span></div>
    <div class="timeline-track" id="timeline-track">${timeline || '<span class="timeline-empty">添加镜头后显示时间线</span>'}</div>
    <div class="shot-list" id="shot-list">${cards || '<div class="empty-state"><span class="empty-icon">▤</span><strong>还没有分镜</strong><p>可从项目描述生成模板草案，也可以直接添加镜头。</p></div>'}</div>`, () => {
    const saveState = dialogContent.querySelector('#board-save-state');
    const persist = () => {
      project.updatedAt = new Date().toISOString();
      saveProjects();
      saveState.textContent = '已保存';
      updateBoardTotals(project);
    };
    dialogContent.querySelectorAll('[data-shot-field]').forEach((field) => {
      field.addEventListener('input', () => {
        const index = Number(field.dataset.shotIndex);
        const name = field.dataset.shotField;
        project.storyboard[index][name] = name === 'seconds' ? Math.min(30, Math.max(1, Number(field.value) || 1)) : name === 'trimStart' ? Math.max(0, Number(field.value) || 0) : name === 'speed' ? Math.min(4, Math.max(0.25, Number(field.value) || 1)) : field.value;
        if (name === 'seconds') {
          field.value = String(project.storyboard[index].seconds);
          field.closest('.shot-card').querySelector('.shot-card-title span').textContent = `${project.storyboard[index].seconds} 秒`;
        }
        saveState.textContent = '保存中…';
        persist();
      });
    });
    dialogContent.querySelectorAll('[data-shot-image-version]').forEach((select) => select.addEventListener('change', () => {
      const shot = project.storyboard[Number(select.dataset.shotImageVersion)];
      shot.generatedImage = select.value;
      shot.imageUrl = select.value;
      shot.generationStatus = 'image_ready';
      persist();
      openDirectorBoard(project.id);
      showToast('已切换镜头当前图片版本。');
    }));
    const reviewFilter = dialogContent.querySelector('#board-review-filter');
    const applyReviewFilter = () => {
      const mode = reviewFilter?.value || 'all';
      dialogContent.querySelectorAll('[data-shot-card]').forEach((card) => {
        const shot = project.storyboard[Number(card.dataset.shotCard)];
        const status = shot?.reviewStatus || 'draft';
        card.hidden = mode !== 'all' && status !== mode;
      });
    };
    reviewFilter?.addEventListener('change', applyReviewFilter);
    applyReviewFilter();
    dialogContent.querySelector('[data-approve-filter]')?.addEventListener('click', () => {
      const mode = reviewFilter?.value || 'all';
      let count = 0;
      project.storyboard.forEach((shot) => {
        const status = shot.reviewStatus || 'draft';
        if ((mode === 'all' || status === mode) && shot.reviewStatus !== 'approved') {
          shot.reviewStatus = 'approved';
          count += 1;
        }
      });
      persist();
      openDirectorBoard(project.id);
      showToast(`已将 ${count} 个镜头标记为通过。`);
    });
    dialogContent.querySelectorAll('[data-apply-camera]').forEach((button) => button.addEventListener('click', () => {
      let preset = null;
      try { preset = JSON.parse(localStorage.getItem('libtv-replica:previs-assign') || 'null'); } catch {}
      if (!preset) { showToast('请先在 3D-BOX 预演页点击“发送到分镜”。'); return; }
      const shot = project.storyboard[Number(button.dataset.applyCamera)];
      shot.cameraPreset = preset;
      shot.movement = `Yaw ${preset.yaw}° / Pitch ${preset.pitch}° / ${preset.lens}`;
      persist();
      openDirectorBoard(project.id);
      showToast(`镜头 ${Number(button.dataset.applyCamera) + 1} 已关联 3D 机位。`);
    }));
    dialogContent.querySelector('#board-aspect').addEventListener('change', (event) => { project.aspectRatio = event.target.value; persist(); });
    dialogContent.querySelector('[data-apply-duration]').addEventListener('click', () => {
      const seconds = Math.min(30, Math.max(0.5, Number(dialogContent.querySelector('#batch-duration').value) || 3));
      project.storyboard.forEach((shot) => { shot.seconds = seconds; });
      persist();
      openDirectorBoard(project.id);
      showToast(`已将全部镜头时长设为 ${seconds} 秒。`);
    });
    dialogContent.querySelector('[data-add-shot]').addEventListener('click', () => {
      project.storyboard.push(createShot(project.storyboard.length));
      persist();
      openDirectorBoard(project.id);
    });
    dialogContent.querySelector('[data-export-storyboard]').addEventListener('click', () => exportStoryboard(project));
    dialogContent.querySelector('[data-export-srt]').addEventListener('click', () => {
      downloadTextFile(`subtitles-${project.id}.srt`, projectToSRT(project), 'application/x-subrip;charset=utf-8');
      showToast('SRT 字幕已按分镜时间轴导出。');
    });
    dialogContent.querySelector('[data-export-edl]').addEventListener('click', () => {
      downloadTextFile(`timeline-${project.id}.edl`, projectToEDL(project), 'text/plain;charset=utf-8');
      showToast('EDL 时间线已导出，可进入支持 CMX3600 的剪辑软件。');
    });
    dialogContent.querySelector('[data-export-review]').addEventListener('click', () => {
      downloadTextFile(`review-${project.id}.md`, reviewReportMarkdown(project), 'text/markdown;charset=utf-8');
      showToast('审阅报告已导出。');
    });
    dialogContent.querySelector('[data-export-render]').addEventListener('click', async () => {
      try {
        const response = await fetch(`/api/render-plan/${encodeURIComponent(project.id)}`);
        if (!response.ok) throw new Error('render plan unavailable');
        const plan = await response.json();
        downloadJsonFile(plan, `render-plan-${project.id}.json`);
        showToast(plan.ready ? '渲染计划已导出，全部镜头素材就绪。' : `渲染计划已导出；缺 ${plan.missingShots.length} 个镜头素材。`);
      } catch { showToast('渲染计划需要本地 server.app 和已归档素材。'); }
    });
    dialogContent.querySelector('[data-render-mp4]').addEventListener('click', async (event) => {
      event.currentTarget.disabled = true;
      try {
        const button = event.currentTarget;
        saveProjects();
        await new Promise((resolve) => setTimeout(resolve, 300));
        let response = await fetch('/api/render', {
          method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ projectId: project.id }),
        });
        let payload = await response.json().catch(() => ({}));
        if (response.status === 409 && payload.unapprovedShots?.length) {
          if (window.confirm(`镜头 ${payload.unapprovedShots.join('、')} 尚未审阅通过，不能出正式成片。要先渲染草稿预览吗？`)) {
            response = await fetch('/api/render', {
              method: 'POST', headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ projectId: project.id, allowUnapproved: true }),
            });
            payload = await response.json().catch(() => ({}));
          } else { button.disabled = false; return; }
        }
        if (response.status === 409) {
          showToast(`缺素材：镜头 ${(payload.missingShots || []).join('、') || '-'}；音频 ${(payload.missingAudio || []).join('、') || '-'}`);
          button.disabled = false; return;
        }
        if (!response.ok) throw new Error('render unavailable');
        watchServerTasks();
        showToast(payload.draft ? '草稿渲染已入队，完成后在交付检查里预览。' : 'MP4 渲染任务已入队；完成后成片自动回写到项目。');
      } catch {
        showToast('渲染任务需要本地 server.app、FFmpeg 和已归档素材。');
        event.currentTarget.disabled = false;
      }
    });
    dialogContent.querySelector('[data-export-csv]').addEventListener('click', () => {
      downloadTextFile(`storyboard-${project.id}.csv`, projectToCSV(project), 'text/csv;charset=utf-8');
      showToast('分镜 CSV 已导出，可用 Excel 或 Sheets 打开。');
    });
    dialogContent.querySelector('[data-batch-image]').addEventListener('click', (event) => submitGenerationBatch(project, 'image.generate', event.currentTarget));
    dialogContent.querySelector('[data-batch-video]').addEventListener('click', (event) => submitGenerationBatch(project, 'video.generate', event.currentTarget));
    dialogContent.querySelector('[data-image-to-video]').addEventListener('click', (event) => submitGenerationBatch(project, 'video.generate', event.currentTarget, true, true));
    dialogContent.querySelector('[data-board-back]').addEventListener('click', () => openProject(project.id));
    dialogContent.querySelectorAll('[data-delete-shot]').forEach((button) => button.addEventListener('click', () => {
      project.storyboard.splice(Number(button.dataset.deleteShot), 1);
      persist();
      openDirectorBoard(project.id);
    }));
    dialogContent.querySelectorAll('[data-duplicate-shot]').forEach((button) => button.addEventListener('click', () => {
      const index = Number(button.dataset.duplicateShot);
      const source = project.storyboard[index];
      if (!source) return;
      const copy = JSON.parse(JSON.stringify(source));
      copy.id = newId();
      copy.scene = `${source.scene || `段落 ${index + 1}`} 副本`;
      project.storyboard.splice(index + 1, 0, copy);
      persist();
      openDirectorBoard(project.id);
      showToast(`已复制镜头 ${index + 1}。`);
    }));
    dialogContent.querySelectorAll('[data-move-shot]').forEach((button) => button.addEventListener('click', () => {
      const index = Number(button.dataset.moveShot);
      const target = index + Number(button.dataset.direction);
      if (target < 0 || target >= project.storyboard.length) return;
      [project.storyboard[index], project.storyboard[target]] = [project.storyboard[target], project.storyboard[index]];
      persist();
      openDirectorBoard(project.id);
    }));
  });
  dialog.classList.add('wide-dialog');
}

function reviewReportMarkdown(project) {
  const summary = reviewSummary(project);
  const labels = { approved: '✅ 通过', needs_refilm: '🔁 需重拍', draft: '⏳ 待审阅' };
  const rows = (project.storyboard || []).map((shot, index) => {
    const status = labels[shot.reviewStatus] || labels.draft;
    return [
      `镜头 ${String(index + 1).padStart(2, '0')}`,
      shot.scene || '', `${Number(shot.seconds) || 3}s`, status,
      shot.reviewNote || '', shot.generatedImage || '',
    ].map((cell) => String(cell).replace(/[|\r\n]+/g, ' '));
  });
  return [
    `# ${project.title} · 镜头审阅报告`, '',
    `- 导出时间：${new Date().toLocaleString('zh-CN')}`,
    `- 总镜头：${summary.total}`,
    `- 通过：${summary.approved}`,
    `- 需重拍：${summary.needsRefilm}`,
    `- 待审阅：${summary.draft}`, '',
    '| 镜头 | 段落 | 时长 | 状态 | 审阅意见 | 当前图片 |',
    '| --- | --- | ---: | --- | --- | --- |',
    ...rows.map((row) => `| ${row.join(' | ')} |`), '',
    '> 本报告由本地制作台生成；图片 URL 为本地 artifact 或远程 Provider 地址。',
  ].join('\n');
}

function reviewSummary(project) {
  const shots = project.storyboard || [];
  return {
    total: shots.length,
    approved: shots.filter((shot) => shot.reviewStatus === 'approved').length,
    needsRefilm: shots.filter((shot) => shot.reviewStatus === 'needs_refilm').length,
    draft: shots.filter((shot) => !shot.reviewStatus || shot.reviewStatus === 'draft').length,
  };
}

function updateBoardTotals(project) {
  const shots = project.storyboard || [];
  const seconds = shots.reduce((total, shot) => total + Math.max(1, Number(shot.seconds) || 1), 0);
  const count = dialogContent.querySelector('#board-shot-count');
  const duration = dialogContent.querySelector('#board-total-seconds');
  if (count) count.textContent = String(shots.length);
  if (duration) duration.textContent = `${seconds}s`;
  const review = reviewSummary(project);
  const reviewLabel = dialogContent.querySelector('#board-review-summary');
  if (reviewLabel) reviewLabel.textContent = `审阅 ${review.approved}/${review.total} 通过 · ${review.needsRefilm} 待重拍`;
  const track = dialogContent.querySelector('#timeline-track');
  if (!track) return;
  const total = Math.max(1, seconds);
  track.querySelectorAll('[data-timeline-segment]').forEach((segment, index) => {
    const shot = shots[index];
    if (!shot) return;
    segment.style.flexGrow = String(Math.max(1, Number(shot.seconds) || 1) / total * 100);
    segment.title = `镜头 ${index + 1} · ${Math.max(1, Number(shot.seconds) || 1)} 秒`;
    segment.querySelector('span').textContent = String(index + 1);
  });
}

function renderHistory() {
  const list = historyEntries.length ? historyEntries.map((entry, index) => `
    <button class="history-row" data-history-index="${index}" data-history-mode="${escapeHTML(entry.mode || 'canvas')}" data-history-search="${escapeHTML(`${entry.prompt || ''} ${entry.model || ''} ${(entry.attachmentNames || []).join(' ')}`.toLowerCase())}"><span class="history-mode">${entry.mode === 'chat' ? '✧' : '▦'}</span><span class="history-copy"><strong>${escapeHTML(entry.prompt || '空白创作')}</strong><small>${escapeHTML(entry.model)} · ${dateLabel(entry.createdAt)}${entry.attachmentNames?.length ? ` · ${entry.attachmentNames.length} 个附件` : ''}</small></span><span class="history-arrow">↗</span></button>`).join('') : '<div class="empty-state"><span class="empty-icon">◷</span><strong>暂无创作记录</strong><p>提交创作描述后，这里会保留本地记录。</p></div>';
  showDialog('创作记录', `<div class="asset-tools"><input id="history-search" type="search" placeholder="搜索提示词、模型或附件" aria-label="搜索创作记录" /><select id="history-mode" aria-label="创作模式"><option value="all">全部模式</option><option value="canvas">画布创作</option><option value="chat">对话创作</option></select></div><div class="history-list">${list}</div><div class="academy-empty history-filter-empty" hidden>没有匹配的创作记录。</div><div class="panel-footnote">最多保留最近 30 条 · 仅保存在本机</div>`, () => {
    const applyHistoryFilter = () => {
      const query = dialogContent.querySelector('#history-search').value.trim().toLowerCase();
      const mode = dialogContent.querySelector('#history-mode').value;
      let visible = 0;
      dialogContent.querySelectorAll('[data-history-index]').forEach((row) => {
        const show = (!query || row.dataset.historySearch.includes(query)) && (mode === 'all' || row.dataset.historyMode === mode);
        row.hidden = !show;
        if (show) visible += 1;
      });
      dialogContent.querySelector('.history-filter-empty').hidden = visible > 0 || !historyEntries.length;
    };
    dialogContent.querySelector('#history-search').addEventListener('input', applyHistoryFilter);
    dialogContent.querySelector('#history-mode').addEventListener('change', applyHistoryFilter);
    dialogContent.querySelectorAll('[data-history-index]').forEach((button) => button.addEventListener('click', () => {
      const entry = historyEntries[Number(button.dataset.historyIndex)];
      promptField.value = entry.prompt;
      setMode(entry.mode);
      setModel(entry.model, false);
      closeDialog();
      document.querySelector('#create').scrollIntoView({ behavior: 'smooth' });
    }));
  });
}

function setMode(mode) {
  selectedMode = mode;
  writeStore(storageKeys.mode, mode);
  document.querySelectorAll('[data-mode]').forEach((button) => {
    const selected = button.dataset.mode === mode;
    button.classList.toggle('selected', selected);
    button.setAttribute('aria-selected', String(selected));
  });
  promptField.placeholder = mode === 'chat'
    ? '告诉 Agent 你想创作什么，它会陪你一步步完成…'
    : '描述想法、上传参考图或输入 / 调用技能，让 Agent 帮你开始画布创作';
}

function setModel(model, notify = true) {
  selectedModel = model;
  writeStore(storageKeys.model, model);
  document.querySelectorAll('[data-model]').forEach((button) => button.classList.toggle('selected', button.dataset.model === model));
  if (notify) showToast(`已选择 ${model}`);
}

function readCustomSkills() {
  try { return JSON.parse(localStorage.getItem('libtv-replica:custom-skills') || '[]'); }
  catch { return []; }
}

function saveCustomSkills(items) {
  localStorage.setItem('libtv-replica:custom-skills', JSON.stringify(items));
}

function openSkillDetail(skill, custom = false) {
  const sections = (skill.sections || []).map((name) => `<li>${escapeHTML(name)}</li>`).join('');
  showDialog(skill.name, `
    <div class="skill-detail">
      <p>${escapeHTML(skill.description || '本地导入的 Markdown 技能。')}</p>
      <div class="skill-meta"><span>${escapeHTML(skill.category || 'custom')}</span><span>v${skill.version || 1}</span>${custom ? `<span>${(skill.versions || []).length} 个版本</span>` : ''}</div>
      ${sections ? `<h3>流程章节</h3><ul>${sections}</ul>` : ''}
      ${custom ? `<details><summary>查看导入的 SKILL.md</summary><pre>${escapeHTML(skill.markdown || '')}</pre></details>` : `<p class="academy-muted">来源：${escapeHTML(skill.path || 'skills/')}</p>`}
      <div class="dialog-actions"><button class="secondary-action" data-back-skills>返回技能中心</button><button class="primary-action" data-use-skill="${escapeHTML(skill.id)}">插入到创作输入</button></div>
    </div>`, () => {
    dialogContent.querySelector('[data-back-skills]').addEventListener('click', openSkills);
    dialogContent.querySelector('[data-use-skill]').addEventListener('click', () => {
      promptField.value = custom && skill.markdown
        ? `${skill.markdown.slice(0, 5000)}\n\n${promptField.value.trim()}`
        : `请使用「${skill.name}」技能完成任务。\n${skill.description || ''}\n\n${promptField.value.trim()}`;
      promptField.focus();
      closeDialog();
      showToast(`已插入「${skill.name}」。`);
    });
  });
}

function openSkills() {
  const builtin = (window.LIBTV_SKILL_CATALOG?.skills || []).map((skill) => ({ ...skill, builtin: true }));
  const custom = readCustomSkills().map((skill) => ({ ...skill, custom: true, category: 'custom' }));
  const all = [...custom, ...builtin];
  const templateItems = skillTemplates.map(([name, template], index) => `
    <button class="skill-row" data-skill-index="${index}"><span class="skill-icon">✧</span><span><strong>${escapeHTML(name)}</strong><small>${escapeHTML(template.slice(0, 35))}…</small></span><span class="history-arrow">＋</span></button>`).join('');

  showDialog('技能中心', `
    <div class="skill-center">
      <div class="panel-intro"><p>${all.length} 个技能包与 ${skillTemplates.length} 个快速模板。导入的 Markdown 保存在本机并保留版本记录。</p><div class="panel-actions"><button class="secondary-action" id="import-skill">导入 SKILL.md</button><button class="secondary-action" id="export-skills">导出技能备份</button></div></div>
      <input class="academy-search" id="skill-search" type="search" placeholder="搜索技能名称、用途或流程" />
      <div class="skill-catalog-grid" id="skill-catalog-grid">
        ${all.map((skill) => `<article class="skill-card" data-skill-id="${escapeHTML(skill.id)}" data-skill-search="${escapeHTML((skill.name + ' ' + (skill.description || '')).toLowerCase())}"><span>${escapeHTML(skill.custom ? 'CUSTOM v' + (skill.version || 1) : skill.category)}</span><h3>${escapeHTML(skill.name)}</h3><p>${escapeHTML((skill.description || '').slice(0, 120))}…</p></article>`).join('')}
      </div>
      <h3 class="skill-template-title">快速提示模板</h3>
      <div class="skill-list">${templateItems}</div>
      <input type="file" id="skill-file" accept=".md,text/markdown" hidden />
    </div>`, () => {
    const fileInput = dialogContent.querySelector('#skill-file');
    dialogContent.querySelector('#import-skill').addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', async () => {
      const file = fileInput.files?.[0];
      if (!file) return;
      const markdown = await file.text();
      const name = (markdown.match(/^name:\s*(.+)$/m)?.[1] || file.name.replace(/\.md$/i, '')).trim();
      const description = (markdown.match(/^description:\s*(.+)$/m)?.[1] || markdown.replace(/^---[\s\S]*?---/, '').trim().slice(0, 160)).trim();
      const items = readCustomSkills();
      const existing = items.find((item) => item.name === name);
      const version = (existing?.version || 0) + 1;
      const record = {
        id: existing?.id || `custom-${Date.now()}`, name, description, markdown, version,
        updatedAt: new Date().toISOString(),
        versions: [...(existing?.versions || []), { version, markdown, updatedAt: new Date().toISOString() }].slice(-10),
      };
      saveCustomSkills(existing ? items.map((item) => item.name === name ? record : item) : [record, ...items]);
      showToast(`已导入「${name}」v${version}。`);
      openSkills();
    });
    dialogContent.querySelector('#export-skills').addEventListener('click', () => {
      const blob = new Blob([JSON.stringify({ format: 'libtv-skills', version: 1, skills: readCustomSkills() }, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url; link.download = 'libtv-custom-skills.json'; link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
    const filterCards = () => {
      const query = dialogContent.querySelector('#skill-search').value.trim().toLowerCase();
      dialogContent.querySelectorAll('.skill-card').forEach((card) => { card.hidden = query && !card.dataset.skillSearch.includes(query); });
    };
    dialogContent.querySelector('#skill-search').addEventListener('input', filterCards);
    dialogContent.querySelectorAll('.skill-card').forEach((card) => card.addEventListener('click', () => {
      const skill = all.find((item) => item.id === card.dataset.skillId);
      if (skill) openSkillDetail(skill, Boolean(skill.custom));
    }));
    dialogContent.querySelectorAll('[data-skill-index]').forEach((button) => button.addEventListener('click', () => {
      const [name, template] = skillTemplates[Number(button.dataset.skillIndex)];
      promptField.value = `${template}${promptField.value.trim()}`;
      promptField.focus();
      closeDialog();
      showToast(`已插入「${name}」模板。`);
    }));
  });
}

async function exportBackup() {
  let backup = { format: 'libtv-replica-backup', version: 1, exportedAt: new Date().toISOString(), projects, history: historyEntries };
  try {
    const response = await fetch('/api/backup/export');
    if (response.ok) backup = await response.json();
  } catch {}
  const blob = new Blob([JSON.stringify(backup, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `libtv-local-backup-${new Date().toISOString().slice(0, 10)}.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  showToast('完整工作区备份已导出。');
}

async function importBackup(file) {
  try {
    if (file.size > 20 * 1024 * 1024) throw new Error('备份文件不能超过 20 MB');
    let backup = JSON.parse(await file.text());
    if (backup.schemaVersion === '1.0' && Array.isArray(backup.shots)) {
      const imported = unifiedToLocalProject(backup);
      backup = { format: 'libtv-replica-backup', version: 1, projects: [imported], history: [] };
    }
    if (backup.format === 'libtv-full-workspace') {
      try {
        const response = await fetch('/api/backup/import', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ backup }),
        });
        if (!response.ok) throw new Error('server restore unavailable');
      } catch { /* Static GitHub Pages mode: continue with browser-local restore. */ }
      const state = backup.state || {};
      backup = { format: 'libtv-replica-backup', version: 1,
        projects: Array.isArray(state.projects) ? state.projects : [],
        history: Array.isArray(state.history) ? state.history : [] };
    }
    if (backup.format !== 'libtv-replica-backup' || backup.version !== 1 || !Array.isArray(backup.projects)) {
      throw new Error('备份格式不匹配');
    }
    const merged = new Map(projects.map((project) => [project.id, project]));
    backup.projects.forEach((project) => {
      if (project && typeof project.id === 'string' && typeof project.title === 'string') {
        const now = new Date().toISOString();
        const allowedRatios = ['9:16', '16:9', '1:1', '4:5'];
        merged.set(project.id, {
          mode: 'canvas', model: 'SD 2.5 Flash', prompt: '', status: '草稿', attachments: [], aspectRatio: '9:16', storyboard: [],
          createdAt: now, updatedAt: now, ...project,
          prompt: typeof project.prompt === 'string' ? project.prompt : '',
          attachments: Array.isArray(project.attachments) ? project.attachments : [],
          aspectRatio: allowedRatios.includes(project.aspectRatio) ? project.aspectRatio : '9:16',
          storyboard: Array.isArray(project.storyboard) ? project.storyboard.filter((shot) => shot && typeof shot === 'object').map((shot, index) => ({ ...createShot(index), ...shot, id: typeof shot.id === 'string' ? shot.id : newId(), seconds: Math.min(30, Math.max(1, Number(shot.seconds) || 3)) })) : [],
        });
      }
    });
    projects = [...merged.values()].sort((a, b) => String(b.updatedAt).localeCompare(String(a.updatedAt)));
    if (Array.isArray(backup.history)) {
      const records = new Map(historyEntries.map((entry) => [entry.id, entry]));
      backup.history.forEach((entry) => {
        if (entry && typeof entry.id === 'string' && typeof entry.prompt === 'string') records.set(entry.id, { mode: 'canvas', model: 'SD 2.5 Flash', createdAt: new Date().toISOString(), ...entry });
      });
      historyEntries = [...records.values()].sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt))).slice(0, 30);
      saveHistory();
    }
    saveProjects();
    closeDialog();
    showToast(`备份已合并：${projects.length} 个项目。`);
    renderProjectList();
  } catch (error) {
    showToast(`无法导入备份：${error.message}`);
  }
}

function assessDelivery(project) {
  const shots = project.storyboard || [];
  const total = shots.length;
  const approved = shots.filter((shot) => shot.reviewStatus === 'approved').length;
  const visuals = shots.filter((shot) => shot.generatedImage || shot.imageUrl || shot.generatedVideo).length;
  const subtitles = shots.filter((shot) => String(shot.note || '').trim()).length;
  const checks = [
    { id: 'storyboard', label: '分镜已建立', ok: total > 0 },
    { id: 'review', label: '全部镜头审阅通过', ok: total > 0 && approved === total, detail: `${approved}/${total}` },
    { id: 'visuals', label: '每镜都有图片或视频', ok: total > 0 && visuals === total, detail: `${visuals}/${total}` },
    { id: 'subtitles', label: '至少一镜有台词/字幕', ok: subtitles > 0, detail: `${subtitles} 镜` },
    { id: 'audio', label: '旁白或 BGM 已配置', ok: Boolean(project.narrationUrl || project.audioUrl || project.soundtrackUrl) },
    { id: 'render', label: '正式成片已渲染', ok: Boolean(project.finalVideo), detail: project.finalVideo ? '已回写' : '' },
    { id: 'publish', label: '泰国发布包已保存', ok: Boolean(project.publishKit) },
    { id: 'rights', label: '权利与肖像确认', ok: Boolean(project.publishKit?.checks?.rights) },
  ];
  const passed = checks.filter((check) => check.ok).length;
  return { score: Math.round((passed / checks.length) * 100), checks, blockers: checks.filter((check) => !check.ok).map((check) => check.label) };
}

function openDelivery(id) {
  const project = projects.find((item) => item.id === id);
  if (!project) return;
  const assessment = assessDelivery(project);
  const renderVersions = project.renderVersions || [];
  const versionPanel = renderVersions.length ? `<section class="render-versions"><h3>渲染版本</h3>${renderVersions.slice().reverse().map((version) => `<article><div><strong>${version.draft ? '草稿预览' : '正式成片'} · ${Number(version.durationSec || 0).toFixed(1)}s</strong><small>${dateLabel(version.createdAt)} · ${escapeHTML(version.taskId || '')}</small></div><a class="secondary-action" href="${escapeHTML(version.url)}" target="_blank" rel="noopener">播放</a><button class="secondary-action" data-select-render="${escapeHTML(version.url)}">设为当前成片</button></article>`).join('')}</section>` : '';
  showDialog('交付检查', `
    <div class="delivery-report">
      <div class="delivery-score"><strong>${assessment.score}</strong><span>% 准备完成</span></div>
      ${project.finalVideo ? `<video class="shot-generated-video" controls preload="metadata" src="${escapeHTML(project.finalVideo)}"></video><p><a class="secondary-action" href="${escapeHTML(project.finalVideo)}" download>下载成片 MP4</a></p>` : project.draftVideo ? `<video class="shot-generated-video" controls preload="metadata" src="${escapeHTML(project.draftVideo)}"></video><p><small>草稿预览（含未审阅镜头）</small></p>` : ''}
      ${versionPanel}
      <div class="delivery-checks">${assessment.checks.map((check) => `<p class="${check.ok ? 'ok' : 'pending'}"><span>${check.ok ? '✓' : '○'}</span>${check.label}${check.detail ? `<small>${check.detail}</small>` : ''}</p>`).join('')}</div>
      ${assessment.blockers.length ? `<div class="delivery-blockers"><h3>待补齐</h3><ul>${assessment.blockers.map((label) => `<li>${label}</li>`).join('')}</ul></div>` : '<div class="delivery-ready">可以进入最终渲染与发布。</div>'}
      <div class="dialog-actions"><button class="secondary-action" data-export-delivery>导出检查报告</button><button class="primary-action" data-close-dialog>关闭</button></div>
    </div>`, () => {
    dialogContent.querySelectorAll('[data-select-render]').forEach((button) => button.addEventListener('click', () => {
      project.finalVideo = button.dataset.selectRender;
      project.updatedAt = new Date().toISOString();
      saveProjects();
      showToast('已切换当前成片版本。');
      openDelivery(id);
    }));
    dialogContent.querySelector('[data-close-dialog]')?.addEventListener('click', closeDialog);
    dialogContent.querySelector('[data-export-delivery]')?.addEventListener('click', () => {
      const text = [`# ${project.title} · 交付检查`, '', `准备度：${assessment.score}%`, '',
        ...assessment.checks.map((check) => `- [${check.ok ? 'x' : ' '}] ${check.label}${check.detail ? `（${check.detail}）` : ''}`),
        '', '## 阻断项', ...(assessment.blockers.length ? assessment.blockers.map((label) => `- ${label}`) : ['- 无'])].join('\n');
      downloadTextFile(`delivery-${project.id}.md`, text, 'text/markdown;charset=utf-8');
      showToast('交付检查报告已导出。');
    });
  });
}

function buildPublishKit(project) {
  const saved = project.publishKit || {};
  return {
    title: saved.title || `${project.title} | AI Short Film`,
    caption: saved.caption || 'สร้างด้วย LibTV · เรื่องสั้น AI บรรยายไทย',
    hashtags: saved.hashtags || '#LibTV #AIภาพยนตร์ #หนังสั้น #เที่ยวไทย #เยาวราช #Shorts',
    platforms: [
      { id: 'youtube', name: 'YouTube Shorts', spec: '1080×1920 · 9:16 · #Shorts' },
      { id: 'tiktok', name: 'TikTok', spec: '1080×1920 · 9:16 · 安全区/字幕检查' },
      { id: 'reels', name: 'Instagram Reels', spec: '1080×1920 · 9:16 · 封面与 CTA' },
    ],
    checks: saved.checks || { rights: false, subtitles: true, safeZone: false, cta: false },
  };
}

function parseCSVRows(text) {
  const rows = [];
  let row = [], value = '', quoted = false;
  const source = String(text || '').replace(/^﻿/, '');
  for (let i = 0; i < source.length; i += 1) {
    const char = source[i];
    if (quoted) {
      if (char === '"' && source[i + 1] === '"') { value += '"'; i += 1; }
      else if (char === '"') quoted = false;
      else value += char;
    } else if (char === '"') quoted = true;
    else if (char === ',') { row.push(value); value = ''; }
    else if (char === '\n') { row.push(value); rows.push(row); row = []; value = ''; }
    else if (char !== '\r') value += char;
  }
  if (value || row.length) { row.push(value); rows.push(row); }
  return rows.filter((cells) => cells.some((cell) => String(cell).trim()));
}

function parsePublishMetricsCSV(text) {
  const rows = parseCSVRows(text);
  if (rows.length < 2) return [];
  const header = rows[0].map((cell) => String(cell).trim().toLowerCase());
  const index = (name) => header.indexOf(name);
  return rows.slice(1).map((cells) => {
    const platform = String(cells[index('platform')] || 'other').trim().toLowerCase();
    return {
      platform: ['youtube', 'tiktok', 'reels'].includes(platform) ? platform : 'other',
      views: Number(cells[index('views')]) || 0,
      likes: Number(cells[index('likes')]) || 0,
      comments: Number(cells[index('comments')]) || 0,
      shares: Number(cells[index('shares')]) || 0,
      recordedAt: cells[index('recordedat')] || new Date().toISOString(),
    };
  });
}

function summarizePublishMetrics(records) {
  const totals = { views: 0, likes: 0, comments: 0, shares: 0 };
  const byPlatform = {};
  (records || []).forEach((record) => {
    const platform = record.platform || 'other';
    byPlatform[platform] = byPlatform[platform] || { views: 0, likes: 0, comments: 0, shares: 0, posts: 0 };
    byPlatform[platform].posts += 1;
    ['views', 'likes', 'comments', 'shares'].forEach((key) => {
      const value = Math.max(0, Number(record[key]) || 0);
      totals[key] += value;
      byPlatform[platform][key] += value;
    });
  });
  const interactions = totals.likes + totals.comments + totals.shares;
  return { ...totals, interactions, engagementRate: totals.views ? interactions / totals.views : 0, byPlatform };
}

function openPublishKit(id) {
  const project = projects.find((item) => item.id === id);
  if (!project) return;
  const kit = buildPublishKit(project);
  const metrics = summarizePublishMetrics(project.publishMetrics);
  const metricRows = (project.publishMetrics || []).slice(-8).reverse().map((record) => `<tr><td>${escapeHTML(record.platform)}</td><td>${Number(record.views || 0).toLocaleString()}</td><td>${Number(record.likes || 0).toLocaleString()}</td><td>${Number(record.comments || 0).toLocaleString()}</td><td>${Number(record.shares || 0).toLocaleString()}</td></tr>`).join('');
  const metricsPanel = `<section class="publish-metrics">
    <h3>数据复盘 <small>手动录入 · 未连接平台 OAuth</small></h3>
    <div class="metric-cards"><span>播放 <b>${metrics.views.toLocaleString()}</b></span><span>互动 <b>${metrics.interactions.toLocaleString()}</b></span><span>互动率 <b>${(metrics.engagementRate * 100).toFixed(1)}%</b></span></div>
    <form id="metric-form" class="metric-form">
      <select name="platform"><option value="youtube">YouTube Shorts</option><option value="tiktok">TikTok</option><option value="reels">Instagram Reels</option></select>
      <input name="views" type="number" min="0" placeholder="播放" />
      <input name="likes" type="number" min="0" placeholder="点赞" />
      <input name="comments" type="number" min="0" placeholder="评论" />
      <input name="shares" type="number" min="0" placeholder="分享" />
      <button type="submit" class="secondary-action">添加数据</button>
    </form>
    ${metricRows ? `<table><thead><tr><th>平台</th><th>播放</th><th>点赞</th><th>评论</th><th>分享</th></tr></thead><tbody>${metricRows}</tbody></table>` : '<p class="academy-muted">暂无数据记录。</p>'}
    <div class="metric-file-actions"><button class="secondary-action" data-import-metrics>导入数据 CSV</button><button class="secondary-action" data-export-metrics>导出数据 CSV</button><input type="file" id="metric-csv-file" accept=".csv,text/csv" hidden /></div>
  </section>`;
  showDialog('泰国平台发布包', `
    <div class="publish-kit">
      <p class="dialog-lead">用于 YouTube Shorts、TikTok 和 Instagram Reels 的发布前准备；不会自动上传或调用平台账号。</p>
      <label class="field-label">标题<input name="title" value="${escapeHTML(kit.title)}" maxlength="100" /></label>
      <label class="field-label">泰文文案<textarea name="caption" rows="3">${escapeHTML(kit.caption)}</textarea></label>
      <label class="field-label">话题标签<input name="hashtags" value="${escapeHTML(kit.hashtags)}" /></label>
      <div class="publish-platforms">${kit.platforms.map((platform) => `<article><strong>${platform.name}</strong><span>${platform.spec}</span></article>`).join('')}</div>
      <div class="publish-checks">
        ${[['rights', '素材、音乐、声音与肖像权已确认'], ['subtitles', '泰文字幕已校对'], ['safeZone', '标题/字幕避开平台 UI 安全区'], ['cta', '结尾 CTA 与封面已检查']].map(([key, label]) => `<label><input type="checkbox" data-publish-check="${key}" ${kit.checks[key] ? 'checked' : ''} /> ${label}</label>`).join('')}
      </div>
      ${metricsPanel}
      <div class="dialog-actions spread"><div><button class="secondary-action" data-export-publish>导出发布文本</button><button class="secondary-action" data-download-package>下载发布包 ZIP</button></div><div><button class="secondary-action" data-copy-publish>复制文案</button><button class="primary-action" data-save-publish>保存发布包</button></div></div>
    </div>`, () => {
    const readKit = () => ({
      title: dialogContent.querySelector('[name="title"]').value.trim(),
      caption: dialogContent.querySelector('[name="caption"]').value.trim(),
      hashtags: dialogContent.querySelector('[name="hashtags"]').value.trim(),
      checks: Object.fromEntries([...dialogContent.querySelectorAll('[data-publish-check]')].map((box) => [box.dataset.publishCheck, box.checked])),
    });
    dialogContent.querySelector('[data-save-publish]').addEventListener('click', () => {
      project.publishKit = readKit();
      project.updatedAt = new Date().toISOString();
      saveProjects();
      showToast('发布包已保存在项目中。');
    });
    const text = () => {
      const value = readKit();
      return `${value.title}\n\n${value.caption}\n\n${value.hashtags}`;
    };
    dialogContent.querySelector('[data-copy-publish]').addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(text()); showToast('标题、文案和标签已复制。'); }
      catch { showToast('浏览器未允许剪贴板，请使用导出发布文本。'); }
    });
    dialogContent.querySelector('[data-download-package]').addEventListener('click', async () => {
      project.publishKit = readKit();
      project.updatedAt = new Date().toISOString();
      saveProjects();
      await syncAppState('projects', projects);
      try {
        const response = await fetch(`/api/publish-package/${encodeURIComponent(project.id)}`);
        if (response.status === 409) {
          const payload = await response.json();
          const labels = { 'final video not rendered': '正式成片未渲染', 'final video file missing': '成片文件缺失',
            'publish kit not saved': '发布包未保存', 'rights confirmation not checked': '未勾选权利与肖像确认' };
          showToast(`还不能打包：${payload.blockers.map((item) => labels[item] || item).join('、')}`);
          return;
        }
        if (!response.ok) throw new Error('package failed');
        const url = URL.createObjectURL(await response.blob());
        const link = document.createElement('a');
        link.href = url; link.download = `publish-${project.id}.zip`; link.click();
        setTimeout(() => URL.revokeObjectURL(url), 5000);
        showToast('发布包已下载：成片 MP4、SRT、封面、文案和清单。');
      } catch { showToast('发布包 ZIP 需要本地 server.app 和已渲染的成片。'); }
    });
    dialogContent.querySelector('[data-export-publish]').addEventListener('click', () => {
      downloadTextFile(`publish-${project.id}.txt`, text(), 'text/plain;charset=utf-8');
      showToast('发布文本已导出。');
    });
    dialogContent.querySelector('#metric-form')?.addEventListener('submit', (event) => {
      event.preventDefault();
      project.publishKit = readKit();
      const values = Object.fromEntries(new FormData(event.currentTarget).entries());
      const record = {
        platform: values.platform,
        views: Number(values.views) || 0, likes: Number(values.likes) || 0,
        comments: Number(values.comments) || 0, shares: Number(values.shares) || 0,
        recordedAt: new Date().toISOString(),
      };
      project.publishMetrics = [...(project.publishMetrics || []), record];
      project.updatedAt = new Date().toISOString();
      saveProjects();
      showToast('发布数据已记录。');
      openPublishKit(id);
    });
    const metricFile = dialogContent.querySelector('#metric-csv-file');
    dialogContent.querySelector('[data-import-metrics]')?.addEventListener('click', () => metricFile?.click());
    metricFile?.addEventListener('change', async () => {
      const file = metricFile.files?.[0];
      if (!file) return;
      const imported = parsePublishMetricsCSV(await file.text());
      if (!imported.length) { showToast('CSV 中没有可导入的数据行。'); return; }
      project.publishKit = readKit();
      project.publishMetrics = [...(project.publishMetrics || []), ...imported];
      saveProjects();
      showToast(`已导入 ${imported.length} 条平台数据。`);
      openPublishKit(id);
    });
    dialogContent.querySelector('[data-export-metrics]')?.addEventListener('click', () => {
      const header = ['platform', 'views', 'likes', 'comments', 'shares', 'recordedAt'];
      const rows = (project.publishMetrics || []).map((record) => header.map((key) => csvCell(record[key])));
      downloadTextFile(`publish-metrics-${project.id}.csv`, '﻿' + [header, ...rows].map((row) => row.join(',')).join('\r\n'), 'text/csv;charset=utf-8');
      showToast('发布数据 CSV 已导出。');
    });
  });
}

function openLogin() {
  showDialog('注册 / 登录', `<div class="empty-state feature-empty"><span class="empty-icon">◉</span><strong>账号区域待授权</strong><p>真实登录和账号页面需要授权账号后再复刻。当前版本只保留公开首页和无需登录的本地演示。</p><button class="secondary-action" data-close-dialog>返回首页</button></div>`, () => {
    dialogContent.querySelector('[data-close-dialog]')?.addEventListener('click', closeDialog);
  });
}

function syncProfileButton() {
  document.querySelectorAll('.login-button').forEach((button) => { button.textContent = '注册/登录'; });
}

function workDate(value) {
  if (!value) return 0;
  const cn = String(value).match(/(\d{4})年(\d{1,2})月(\d{1,2})日/);
  if (cn) return new Date(Number(cn[1]), Number(cn[2]) - 1, Number(cn[3])).getTime();
  const parsed = Date.parse(value);
  return Number.isNaN(parsed) ? 0 : parsed;
}

function openAuthorWorks(author) {
  const list = works.filter((work) => work.author === author);
  const totalLikes = list.reduce((sum, work) => sum + (Number(work.likes) || 0), 0);
  showDialog(`作者 · ${author}`, `
    <div class="author-panel">
      <div class="author-profile"><span class="author-avatar">${escapeHTML(author.slice(0, 1))}</span><div><h3>${escapeHTML(author)}</h3><p>${list.length} 个公开作品 · ${totalLikes.toLocaleString()} 点赞</p></div></div>
      <input class="academy-search author-work-search" type="search" placeholder="搜索作者作品" aria-label="搜索作者作品" />
      <div class="author-grid">${list.map((work) => `
        <article data-author-search="${escapeHTML(`${work.title} ${(work.tags || []).join(' ')} ${work.summary || ''}`.toLowerCase())}"><img src="${escapeHTML(work.image)}" alt="${escapeHTML(work.title)}" loading="lazy" /><h4>${escapeHTML(work.title)}</h4><span>${Number(work.likes).toLocaleString()} 点赞</span><button data-author-work="${escapeHTML(work.title)}">查看作品</button></article>`).join('')}</div>
      <div class="academy-empty author-empty" hidden>没有匹配的作品。</div>
    </div>`, () => {
    const search = dialogContent.querySelector('.author-work-search');
    search?.addEventListener('input', () => {
      const query = search.value.trim().toLowerCase();
      let visible = 0;
      dialogContent.querySelectorAll('[data-author-search]').forEach((card) => {
        card.hidden = Boolean(query) && !card.dataset.authorSearch.includes(query);
        if (!card.hidden) visible += 1;
      });
      dialogContent.querySelector('.author-empty').hidden = visible > 0;
    });
    dialogContent.querySelectorAll('[data-author-work]').forEach((button) => button.addEventListener('click', () => openWorkDetails(button.dataset.authorWork)));
  });
}

function openVideoDialog(title, url, poster = '') {
  showDialog(title || '作品播放', `
    <div class="video-play-dialog">
      <video controls autoplay preload="metadata" ${poster ? `poster="${escapeHTML(poster)}"` : ''} src="${escapeHTML(url)}"></video>
      <p>若视频加载缓慢，可使用作品详情中的官方活动链接查看；公开视频由 LibTV CDN 提供。</p><a class="secondary-action" href="${escapeHTML(url)}" target="_blank" rel="noopener noreferrer">在新标签页打开 / 下载 ↗</a>
    </div>`);
}

function openWorkDetails(title) {
  const work = works.find((item) => item.title === title);
  if (!work) return;
  const media = work.videoUrl
    ? `<video controls preload="metadata" poster="${escapeHTML(work.image)}" src="${escapeHTML(work.videoUrl)}"></video>`
    : `<img src="${escapeHTML(work.image)}" alt="${escapeHTML(work.title)}" />`;
  const related = works.filter((item) => item.title !== work.title && (item.author === work.author || (item.tags || []).some((tag) => (work.tags || []).includes(tag)))).slice(0, 4);
  const relatedHtml = related.length ? `<section class="related-works"><h3>相关作品</h3><div>${related.map((item) => `<button data-related-work="${escapeHTML(item.title)}"><img src="${escapeHTML(item.image)}" alt="" loading="lazy" /><span>${escapeHTML(item.title)}</span></button>`).join('')}</div></section>` : '';
  showDialog('作品详情', `
    <div class="work-detail">${media}<div class="work-detail-copy"><span class="section-kicker">${work.officialAward ? 'LIBTV AWARD WORK' : 'LIBTV COMMUNITY'}</span><h3>${escapeHTML(work.title)}</h3><p>创作者：<button class="inline-author" data-detail-author="${escapeHTML(work.author)}">${escapeHTML(work.author)}</button></p>${work.publishedAt ? `<p>发布时间：${escapeHTML(String(work.publishedAt).slice(0, 16))}</p>` : ''}${work.summary ? `<p>${escapeHTML(work.summary)}</p>` : ''}<p>${work.officialAward ? `来自活动 ${escapeHTML(work.sourceEvent)} 的公开获奖作品；封面、作者与点赞数来自公开活动记录，分镜和生成记录尚未取得。` : work.communityFeed ? '来自公开社区 Feed 的作品快照，可播放公开视频；创作过程和工程节点尚未取得。' : '这是一条来自首页公开精选区的参考作品。本地版本尚未取得该作品的分镜或生成记录。'}</p>${(work.tags || []).length ? `<div class="work-detail-tags">${work.tags.slice(0, 6).map((tag) => `<span>${escapeHTML(tag)}</span>`).join('')}</div>` : ''}${work.officialAward ? `<a class="secondary-action" href="https://www.liblib.tv/activity/${encodeURIComponent(work.sourceEvent)}" target="_blank" rel="noopener noreferrer">查看官方活动 ↗</a>` : ''}<button class="primary-action" data-remix="${escapeHTML(work.title)}">在本地项目中参考</button></div></div>${relatedHtml}`, () => {
    dialogContent.querySelector('[data-detail-author]')?.addEventListener('click', () => openAuthorWorks(work.author));
    dialogContent.querySelectorAll('[data-related-work]').forEach((button) => button.addEventListener('click', () => openWorkDetails(button.dataset.relatedWork)));
    dialogContent.querySelector('[data-remix]').addEventListener('click', () => {
      const project = createProject({ prompt: `参考作品《${work.title}》的视觉方向，创作一个原创短片。`, mode: 'canvas', model: selectedModel });
      project.referenceTitle = work.title;
      saveProjects();
      closeDialog();
      openProject(project.id);
    });
  });
}

function renderAttachmentTray() {
  if (!pendingUploads.length) {
    attachmentTray.innerHTML = '';
    return;
  }
  attachmentTray.innerHTML = pendingUploads.map((item) => `
    <div class="attachment-item"><span class="attachment-preview">${item.type.startsWith('image/') ? `<img src="${escapeHTML(item.url)}" alt="" />` : item.type.startsWith('video/') ? '▶' : '♫'}</span><span class="attachment-name">${escapeHTML(item.name)}</span><button type="button" aria-label="移除 ${escapeHTML(item.name)}" data-remove-attachment="${escapeHTML(item.id)}">×</button></div>`).join('');
  attachmentTray.querySelectorAll('[data-remove-attachment]').forEach((button) => button.addEventListener('click', () => {
    const removed = pendingUploads.find((item) => item.id === button.dataset.removeAttachment);
    if (removed) URL.revokeObjectURL(removed.url);
    pendingUploads = pendingUploads.filter((item) => item.id !== button.dataset.removeAttachment);
    renderAttachmentTray();
  }));
}

function openAssetLibrary() {
  const list = uploadedAssets.length ? uploadedAssets.map((item) => `
    <article class="asset-row" data-asset-kind="${escapeHTML((item.type || 'file').split('/')[0])}" data-asset-search="${escapeHTML(`${item.name} ${item.type} ${(item.tags || []).join(' ')}`.toLowerCase())}"><input type="checkbox" data-asset-select="${escapeHTML(item.id)}" aria-label="Select asset" /><span class="asset-preview">${item.type.startsWith('image/') ? `<img src="${escapeHTML(item.url)}" alt="" />` : item.type.startsWith('video/') ? '▶' : '♫'}</span><span class="asset-copy"><strong>${escapeHTML(item.name)}</strong><small>${escapeHTML(item.type || '文件')} · ${Math.max(1, Math.round(item.size / 1024))} KB · ${escapeHTML(String(item.id).slice(0, 10))} · ${dateLabel(item.createdAt)}</small></span><button class="secondary-action" data-edit-asset="${escapeHTML(item.id)}">编辑</button><button class="secondary-action" data-use-asset="${escapeHTML(item.id)}">附加</button><button class="danger-icon" aria-label="删除素材" data-delete-asset="${escapeHTML(item.id)}">×</button></article>`).join('') : '<div class="empty-state"><span class="empty-icon">▧</span><strong>素材库是空的</strong><p>从创作区上传图片、视频或音频，它们会保存在当前设备。</p></div>';
  const totalBytes = uploadedAssets.reduce((sum, item) => sum + (Number(item.size) || 0), 0);
  const storageSummary = `${uploadedAssets.length} 个 · ${(totalBytes / 1024 / 1024).toFixed(1)} MB（IndexedDB）`;
  showDialog('素材库', `<div class="panel-intro"><p>素材保存在当前浏览器的本地数据库中。<span class="asset-storage-summary">${storageSummary}</span></p><button class="primary-action" data-add-asset>＋ 上传素材</button></div><div class="asset-tools"><input id="asset-search" type="search" placeholder="搜索素材名称或类型" aria-label="搜索素材" /><select id="asset-type" aria-label="素材类型"><option value="all">全部类型</option><option value="image">图片</option><option value="video">视频</option><option value="audio">音频</option></select></div><div class="asset-batch-bar"><button class="secondary-action" data-select-all-assets>全选当前</button><button class="secondary-action" data-batch-attach>批量附加</button><button class="danger-action" data-batch-delete>批量删除</button></div><div class="asset-list">${list}</div><div class="academy-empty asset-filter-empty" hidden>没有匹配的素材。</div>`, () => {
    dialogContent.querySelector('[data-add-asset]').addEventListener('click', () => { closeDialog(); filePicker.click(); });
    const applyAssetFilter = () => {
      const query = dialogContent.querySelector('#asset-search').value.trim().toLowerCase();
      const kind = dialogContent.querySelector('#asset-type').value;
      let visible = 0;
      dialogContent.querySelectorAll('[data-asset-search]').forEach((row) => {
        const show = (!query || row.dataset.assetSearch.includes(query)) && (kind === 'all' || row.dataset.assetKind === kind);
        row.hidden = !show;
        if (show) visible += 1;
      });
      dialogContent.querySelector('.asset-filter-empty').hidden = visible > 0 || !uploadedAssets.length;
    };
    dialogContent.querySelector('#asset-search').addEventListener('input', applyAssetFilter);
    dialogContent.querySelector('#asset-type').addEventListener('change', applyAssetFilter);
    const selectedAssets = () => [...dialogContent.querySelectorAll('[data-asset-select]:checked')].map((box) => box.dataset.assetSelect);
    dialogContent.querySelector('[data-select-all-assets]').addEventListener('click', () => {
      const visibleBoxes = [...dialogContent.querySelectorAll('[data-asset-select]')].filter((box) => !box.closest('.asset-row').hidden);
      const shouldCheck = visibleBoxes.some((box) => !box.checked);
      visibleBoxes.forEach((box) => { box.checked = shouldCheck; });
    });
    dialogContent.querySelector('[data-batch-attach]').addEventListener('click', () => {
      const ids = selectedAssets();
      if (!ids.length) { showToast('先选择素材。'); return; }
      ids.forEach((id) => {
        const asset = uploadedAssets.find((item) => item.id === id);
        if (asset && !pendingUploads.some((item) => item.id === id)) pendingUploads.push(asset);
      });
      renderAttachmentTray();
      closeDialog();
      document.querySelector('#create').scrollIntoView({ behavior: 'smooth' });
      showToast(`已批量附加 ${ids.length} 个素材。`);
    });
    dialogContent.querySelector('[data-batch-delete]').addEventListener('click', async () => {
      const ids = selectedAssets();
      if (!ids.length) { showToast('先选择素材。'); return; }
      if (!window.confirm(`确定删除选中的 ${ids.length} 个素材？`)) return;
      for (const id of ids) await deleteStoredAsset(id);
      uploadedAssets = uploadedAssets.filter((item) => !ids.includes(item.id));
      pendingUploads = pendingUploads.filter((item) => !ids.includes(item.id));
      openAssetLibrary();
      showToast(`已删除 ${ids.length} 个素材。`);
    });
    dialogContent.querySelectorAll('[data-edit-asset]').forEach((button) => button.addEventListener('click', async () => {
      const asset = uploadedAssets.find((item) => item.id === button.dataset.editAsset);
      if (!asset) return;
      const name = window.prompt('素材名称', asset.name);
      if (name === null) return;
      const tags = window.prompt('标签（用逗号分隔）', (asset.tags || []).join(', '));
      if (tags === null) return;
      asset.name = String(name).trim() || asset.name;
      asset.tags = tags.split(/[,，]/).map((tag) => tag.trim()).filter(Boolean);
      await storeAsset(asset);
      syncAssetMetadata(asset);
      const pending = pendingUploads.find((item) => item.id === asset.id);
      if (pending) { pending.name = asset.name; pending.tags = asset.tags; renderAttachmentTray(); }
      openAssetLibrary();
      showToast('素材信息已更新。');
    }));
    dialogContent.querySelectorAll('[data-use-asset]').forEach((button) => button.addEventListener('click', () => {
      const asset = uploadedAssets.find((item) => item.id === button.dataset.useAsset);
      if (asset && !pendingUploads.some((item) => item.id === asset.id)) pendingUploads.push(asset);
      renderAttachmentTray();
      closeDialog();
      document.querySelector('#create').scrollIntoView({ behavior: 'smooth' });
      showToast('素材已附加到当前创作。');
    }));
    dialogContent.querySelectorAll('[data-delete-asset]').forEach((button) => button.addEventListener('click', async () => {
      await deleteStoredAsset(button.dataset.deleteAsset);
      uploadedAssets = uploadedAssets.filter((item) => item.id !== button.dataset.deleteAsset);
      pendingUploads = pendingUploads.filter((item) => item.id !== button.dataset.deleteAsset);
      openAssetLibrary();
    }));
  });
}

let assetDbPromise;
function openAssetDB() {
  if (!('indexedDB' in window)) return Promise.reject(new Error('IndexedDB unavailable'));
  if (assetDbPromise) return assetDbPromise;
  assetDbPromise = new Promise((resolve, reject) => {
    const request = indexedDB.open('libtv-replica-assets', 1);
    request.onupgradeneeded = () => request.result.createObjectStore('uploads', { keyPath: 'id' });
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
  return assetDbPromise;
}

async function storeAsset(file) {
  const asset = { id: newId(), name: file.name, type: file.type, size: file.size, blob: file, createdAt: new Date().toISOString() };
  try {
    const db = await openAssetDB();
    await new Promise((resolve, reject) => {
      const transaction = db.transaction('uploads', 'readwrite');
      transaction.objectStore('uploads').put(asset);
      transaction.oncomplete = resolve;
      transaction.onerror = () => reject(transaction.error);
    });
  } catch {
    asset.temporary = true;
  }
  asset.url = URL.createObjectURL(file);
  uploadedAssets.unshift(asset);
  syncAssetMetadata(asset);
  return asset;
}

async function loadStoredAssets() {
  try {
    const db = await openAssetDB();
    const records = await new Promise((resolve, reject) => {
      const request = db.transaction('uploads', 'readonly').objectStore('uploads').getAll();
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
    uploadedAssets = records.sort((a, b) => b.createdAt.localeCompare(a.createdAt)).map((item) => ({ ...item, url: URL.createObjectURL(item.blob) }));
  } catch {
    uploadedAssets = [];
  }
}

async function deleteStoredAsset(id) {
  if (location.protocol !== 'file:') fetch(`/api/assets/${encodeURIComponent(id)}`, { method: 'DELETE' }).catch(() => {});
  const asset = uploadedAssets.find((item) => item.id === id);
  if (asset?.url) URL.revokeObjectURL(asset.url);
  try {
    const db = await openAssetDB();
    await new Promise((resolve, reject) => {
      const transaction = db.transaction('uploads', 'readwrite');
      transaction.objectStore('uploads').delete(id);
      transaction.oncomplete = resolve;
      transaction.onerror = () => reject(transaction.error);
    });
  } catch { /* The temporary in-memory asset is removed below. */ }
}

function openMoreMenu() {
  showDialog('更多功能', `
    <p class="dialog-lead">选择工具后会作为当前草稿的创作类型保存。</p>
    <div class="tool-grid">
      <button class="tool-tile" data-tool-model="视频生成"><span>▶</span><strong>视频生成</strong><small>选择创作类型</small></button>
      <button class="tool-tile" data-tool-model="图片生成"><span>▧</span><strong>图片生成</strong><small>选择创作类型</small></button>
      <button class="tool-tile" data-tool-model="音频生成"><span>♫</span><strong>音频生成</strong><small>选择创作类型</small></button>
      <button class="tool-tile" data-tool-model="剧本生成"><span>▤</span><strong>剧本生成</strong><small>选择创作类型</small></button>
      <button class="tool-tile" data-tool-model="智能剪辑"><span>✂</span><strong>智能剪辑</strong><small>选择创作类型</small></button>
      <button class="tool-tile" data-view-in-dialog="assets"><span>▧</span><strong>素材库</strong><small>管理本地上传</small></button>
      <button class="tool-tile" data-view-in-dialog="3d"><span>◇</span><strong>3D-BOX</strong><small>打开 3D 工作区</small></button>
      <button class="tool-tile" data-action-in-dialog="history"><span>◷</span><strong>创作记录</strong><small>查看本地历史</small></button>
      <button class="tool-tile" data-action-in-dialog="skills"><span>✧</span><strong>技能模板</strong><small>插入创作提示</small></button>
      <button class="tool-tile" data-action-in-dialog="projects"><span>▱</span><strong>我的项目</strong><small>管理本地草稿</small></button>
    </div>`, () => {
    dialogContent.querySelectorAll('[data-tool-model]').forEach((button) => button.addEventListener('click', () => { setModel(button.dataset.toolModel); closeDialog(); }));
    dialogContent.querySelector('[data-view-in-dialog="assets"]').addEventListener('click', openAssetLibrary);
    dialogContent.querySelector('[data-view-in-dialog="3d"]').addEventListener('click', () => openInfoView('3d'));
    dialogContent.querySelectorAll('[data-action-in-dialog]').forEach((button) => button.addEventListener('click', () => runAction(button.dataset.actionInDialog)));
  });
}

function runAction(action) {
  const publicRoutes = { academy: '/academy', challenge: '/activity', desktop: '/desktop', updates: '/feature-updates', plugins: '/plugin', '3d': '/3d-box' };
  if (action === 'create') { navigatePublicPage('home'); return; }
  if (publicRoutes[action]) { navigatePublicPage(action); return; }
  if (action === 'mobile') { navigatePublicPage('mobile'); return; }
  if (action === 'projects') return renderProjectList();
  if (action === 'history') return renderHistory();
  if (action === 'assets') return openAssetLibrary();
  if (action === 'tasks') return openTaskCenter();
  if (action === 'skills') return openSkills();
  if (action === 'tools') return openMoreMenu();
  if (action === 'login') return openLogin();
  if (action === 'upload') return filePicker.click();
  if (['enterprise', 'credits', 'membership'].includes(action)) return openInfoView(action);
  if (action === 'featured') { navigatePublicPage('home'); document.querySelector('[data-filter="viral"]')?.click(); document.querySelector('#community')?.scrollIntoView({ behavior: 'smooth' }); return; }
}

const publicPages = {
  activity: {
    title: '挑战赛', subtitle: '参与创作活动，让好故事与好作品被更多人看见。',
    cards: [
      ['2026火山引擎原动力大会 · LibTV 独家论坛','预报名','全新创作体验 ×「抓马」计划，现场揭晓'],
      ['LibTV × VOGUE 影像合伙人计划','进行中','🦋让想象入镜，让万物出片 | 十万现金&百万积分'],
      ['LibTV 手机出大片挑战赛','进行中','💰20万元现金池 | 200万+积分算力 等你来拿'],
      ['LibTV「首届手机AI黑客松」','预报名','一场围绕酒精、想象力与AI独立创作的午夜实验'],
      ['拿手好戏，现在开课！｜LibTV 教学教程内容征集活动','进行中','把你的创作绝活分享给更多人'],
      ['LibTV「抓马剧场」正式开场！','预报名','🐎让好故事成为千里马 | 爆款最高30万元激励'],
      ['好作品，亮画布｜LibTV 宝藏画布发现计划','已颁奖','🎨 点击文档查看获奖作品 | 6.8万元现金&19万积分'],
      ['抖音商城 × LibTV｜双十一毛茸茸节AI创作大赛','已颁奖','🧸 毛茸茸的奇妙世界 | 十万现金&百万积分'],
      ['第八届海南岛国际电影节 · AI电影展','评审中','HIIFF·AIFLIMGALA ｜ 即刻投稿，共赴影像新生↗'],
      ['LibTV × 蜜雪冰城 | 百变雪王杯AI创意大赛','已颁奖','❄️ 多重福利加码 | 百变雪王，由你定义'],
      ['LibTV「X小时之后」AI短片黑客松','已颁奖','🎬 大咖云集，500,000+现金奖池等你来拿！'],
      ['LibTV × 王者荣耀｜王者无界剧场计划','已颁奖','👑 150万现金奖池｜英雄故事，值得加冕'],
      ['LibTV × 北京电影学院文学系｜「一场戏的诞生」','已颁奖','💡灯光就位，好戏开场 ｜8万+奖池等你挑战'],
      ['LibTV「AI重制那头牛」大赛','已颁奖','🤪 越抽象，越有戏｜5 万+奖池等你来整活'],
      ['LibTV × 游可爱｜瓦漫节·无畏契约觉醒计划','已颁奖','🚀 多重福利加码｜积分、现金、官方周边、赛事门票'],
      ['LibTV Skill 导演大师赛','已颁奖','🥇 13万现金＋70万积分，等你的 Skill 一战封神'],
      ['高德 × LibTV × 阿里云｜走，我们扫街去','已颁奖','🏆 15万丰厚奖池｜高德扫街榜活动来袭！'],
      ['LibTVC｜广告“导演”请就位！','已颁奖','🎬 价值10万+奖池已就位，只等你的 Action'],
      ['LibTV × 优酷 AI 漫剧「精卫计划」','已颁奖','千万算力+百万现金激励+非遗认证｜奖池拉满🔥'],
      ['LibTV大乱斗｜vol.2《AI，想象和尖叫》','已颁奖','这一轮用 AI 释放脑洞，解锁丰厚算力'],
    ],
  },
  academy: {
    title: '学院', subtitle: '从基础操作到创作实战，学习 LibTV 的影像创作工具。',
    course: 'LibTV x 黄白丨LibTV 的第一门 AI 课', courseDescription: '官方出品打破信息差，覆盖平台功能、智能工作流、短剧、广告、MV 等实战场景。干货技法结合真实案例，并提供开源画布与社群跟练。',
    tutorials: [
      ['「基础功能」画布与节点','15 min','画布，文本、图片、视频、音频节点'],['「热点速看」MAGI-2 功能介绍','10 min','MAGI-2 模型能力'],['「实用工具」LibTV 1.5 独家功能','12 min','剧本原创与改编、导演执导、角色造型室、创意片头、3D-BOX'],['「热点速看」Seedream 5.5 功能介绍','10 min','Seedream 5.5 模型能力'],['「热点速看」Kling 4.0 功能介绍','10 min','Kling 4.0 模型能力及 LibTV 1.5 工作流'],['「热点速看」Seedance 功能介绍','10 min','Seedance 2.5、真人素材和提示词优化'],['「实用工具」斜杠快捷功能','7 min','故事板、剧情推演、多机位、设定图、人像调节'],['「实用工具」图片节点功能','15 min','全景、多角度、打光、九宫格、图像编辑、标注、分镜组'],['「实用工具」视频节点功能','10 min','视频高清、片段重拍、智能续写、逐帧拉片、动作捕捉、音视频分离'],['「实用工具」音频节点功能','5 min','音频截取、变速、切分、音色克隆'],['「基础功能」工作流','10 min','工作流、打组、资产管理、智能引用'],['「进阶辅助」图像生成器','7 min','标记、风格、聚焦、摄像机控制'],['「进阶辅助」视频生成器','5 min','视频主体库、运镜预设'],['「进阶辅助」脚本节点','12 min','批量产出分镜和视频'],['「进阶辅助」3D导演台','15 min','角色模型、相机机位、多视角截图、运动轨迹、Blender 插件'],
    ],
  },
  plugin: { title: 'LibTV Plugin，让你的 Agent 开始创作', subtitle: '借助 LibTV Plugin 自动化生成视频或图像。连接账户后，可让 Agent 协助生成图片、视频和整理创作素材。',
    features: ['全模型调用生成','多资产管理提案','可控多场景生成'], agents: ['OpenAI','Claude','Claude Code','OpenClaw','Hermes','CodeBuddy','Plugin'] },
  'feature-updates': { title: '版本更新记录', subtitle: '暂无版本更新记录。' },
  desktop: { title: 'LibTV 桌面端，让创作在桌面延续', subtitle: '你熟悉的影视创作，原样搬上桌面。节点连线、图像视频生成、剪辑配音，在网页端怎么用，桌面端就怎么用。', features: [['灵感搜索','一句话描述风格、构图、运镜，从全球专业影视库精准搜索。'],['素材直连','直连本地 / NAS 素材文件夹，改动实时同步，团队同源。'],['软件调用','Agent 调度影视工业级工具，联动飞书文档与群聊。'],['本地模型','一键部署 H3 到本机，生成不耗积分。'],['智能剪辑','AI 自动加字幕、去水词，专业导出一步到位。']] },
  mobile: { title: 'LibTV 移动端', subtitle: '无限画布，装进口袋，灵感来了，随时创作！', features: [['随时创作','手机随手创作，让灵感随时落地。'],['新用户福利','安装并登录最新版可领取 400 积分。']] },
  '3d-box': { title: 'LibTV 3D-BOX · 你的专业影视空间', subtitle: 'Agent 轻松搭景，精准调度站位，手绘轨迹实现大片级运镜。', features: [['场景搭建','用 Agent 描述场景与空间需求，快速规划影视空间。'],['镜头调度','精准调度角色站位，编辑相机与运动轨迹。'],['画幅设置','支持 16:9 等常见画幅与生成工作流。']] },
};

const activityIds = [74,78,77,79,75,76,73,72,68,67,61,62,60,59,56,55,53,52,51,50];
const activityDetailMeta = {
  74:['预报名','2026.12.17 - 2026.12.18'],78:['进行中','2026.12.02 - 2026.12.20'],77:['进行中','2026.11.30 - 2027.01.03'],79:['预报名','2026.11.30 - 2026.12.15'],
  75:['进行中','2026.11.20 - 2026.12.13'],76:['预报名','2026.11.20 - 2026.12.31'],73:['已颁奖','2026.11.02 - 2026.11.22'],72:['已颁奖','2026.10.22 - 2026.11.15'],
  68:['评审中','2026.10.19 - 2026.12.07'],67:['已颁奖','2026.10.15 - 2026.10.26'],61:['已颁奖','2026.09.27 - 2026.09.30'],62:['已颁奖','2026.09.21 - 2026.11.22'],
  60:['已颁奖','2026.08.24 - 2026.09.22'],59:['已颁奖','2026.08.18 - 2026.08.26'],56:['已颁奖','2026.07.31 - 2026.08.31'],55:['已颁奖','2026.07.23 - 2026.08.13'],
  53:['已颁奖','2026.07.15 - 2026.08.15'],52:['已颁奖','2026.06.10 - 2026.07.08'],51:['已颁奖','2026.05.26 - 2026.06.30'],50:['已颁奖','2026.05.18 - 2026.06.01'],
};
const activityWinnerSamples = {
  72:['带你闯入毛茸茸的世界','双十一毛茸茸节 AI 创作大赛 - 金奖','assets/winner-1.webp'],67:['未命名的画作','百变雪王杯 AI 创意大赛 - 金奖','assets/winner-2.webp'],
  61:['抵达之前 From Begin To Begin','LibTV「X小时之后」AI短片黑客松 - 金奖','assets/winner-3.webp'],62:['孙尚香 英雄CG《孤海回声》','王者无界剧场计划 - 一等奖'],
  60:['俺给土地爷办五保','一场戏的诞生 - 妙趣新声奖','assets/winner-5.webp'],59:['牛来-雪山决战之巅','AI重制那头牛大赛 - 特等奖','assets/winner-6.webp'],
  56:['[墨武] 无畏契约手游新套装!','无畏契约觉醒计划 - 瓦漫金奖','assets/winner-7.webp'],53:['72小时极限创作《老爸的沙茶面》','走，我们扫街去 - 一城一味','assets/winner-8.webp'],
  52:['艺术馆惊魂夜','广告导演请就位 - 创意TVC','assets/winner-9.webp'],51:['大龙凤Trailer｜龙船漂移','AI漫剧精卫计划 - S+级项目','assets/winner-10.webp'],50:['《Wrong Room》','大乱斗 vol.2 - 最佳画风','assets/winner-11.webp'],
};

function renderActivityDetail(id) {
  const index = activityIds.indexOf(Number(id));
  const item = publicPages.activity.cards[index];
  if (!item) return '<section class="updates-empty"><h2>未找到该活动</h2><button class="secondary-action" data-event-back>返回挑战赛</button></section>';
  const [title,status,reward] = item;
  const [state,date] = activityDetailMeta[id] || [status,'活动时间待确认'];
  const sample = activityWinnerSamples[id];
  const winners = window.LIBTV_ACTIVITY_AWARDS?.[id] || [];
  const image = 'assets/campaign-' + String(index + 1).padStart(2,'0') + '.webp';
  const content = window.LIBTV_ACTIVITY_CONTENT?.[id];
  let rules = '';
  if (content?.markdown) {
    rules = `<details class="event-rules"><summary><strong>活动规则全文</strong><span>${content.chars || content.markdown.length} 字 · 点击展开</span></summary><div class="academy-article-content">${renderAcademyMarkdown(content.markdown)}</div><a class="secondary-action" href="${escapeHTML(content.sourceUrl)}" target="_blank" rel="noopener noreferrer">查看官方活动页 ↗</a></details>`;
  }
  let awards = '';
  if (state === '已颁奖') {
    awards = '<section class="event-results"><div class="section-title-row"><h2>获奖作品</h2><span>' + winners.length + ' 个作品</span></div>';
    awards += winners.length ? '<div class="event-awards-grid">' + winners.map((work,index) => {
      const imageUrl = work.coverUrl ? work.coverUrl + (work.coverUrl.includes('?') ? '&' : '?') + 'x-oss-process=image%2Fresize%2Cw_560%2Cm_lfit%2Fformat%2Cwebp' : image;
      const badge = work.likes >= 1000000 ? '全网点赞100万+' : work.likes >= 300000 ? '全网点赞30万+' : work.likes >= 100000 ? '全网点赞10万+' : '';
      const play = work.videoUrl ? `<button class="award-play" data-award-video="${escapeHTML(work.videoUrl)}" data-award-cover="${escapeHTML(imageUrl)}" data-award-title="${escapeHTML(work.name)}" aria-label="播放 ${escapeHTML(work.name)}">▶</button>` : '';
      return '<article class="award-card"><div class="award-cover"><img src="' + escapeHTML(imageUrl) + '" alt="' + escapeHTML(work.name) + '" loading="lazy" /><span>' + String(index+1).padStart(2,'0') + '</span>' + play + '</div><div class="award-copy"><h3>' + escapeHTML(work.name) + '</h3><p>' + escapeHTML(work.author) + '</p>' + (badge ? '<small>' + badge + '</small>' : '') + '</div></article>';
    }).join('') + '</div>' : '<div class="event-results-empty">暂无获奖作品</div>';
    awards += '</section>';
  } else if (state === '评审中') {
    awards = '<section class="event-results"><div class="event-results-empty">评审进行中，获奖作品结果尚未公布</div></section>';
  }
  return '<button class="public-back" data-event-back>‹ <span>返回</span></button><article class="event-detail"><div class="event-cover"><img src="' + image + '" alt="' + escapeHTML(title) + '" /><span class="event-status">' + escapeHTML(state) + '</span></div><div class="event-detail-copy"><h1>' + escapeHTML(title) + '</h1><div class="event-facts"><span>活动时间：' + escapeHTML(date) + '</span><span class="event-status-text">' + escapeHTML(state) + '</span></div><p class="event-reward">' + escapeHTML(reward) + '</p><div class="event-actions"><button class="desktop-download" data-event-create>登录后报名 / 创作</button><a class="secondary-action" href="https://www.liblib.tv/activity/' + encodeURIComponent(id) + '" target="_blank" rel="noopener noreferrer">官方规则与报名 ↗</a></div><p class="event-sync-note">本地保存的是公开状态快照；报名资格和实时状态以官方活动页为准。</p></div></article>' + rules + awards;
}

function renderAcademyInline(source) {
  const links = [];
  const tokenized = String(source).replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, (_match, label, href) => {
    let safeHref = '#';
    try { if (new URL(href).protocol === 'https:') safeHref = href; } catch {}
    const token = `ACADEMYLINK${links.length}TOKEN`;
    links.push(`<a href="${escapeHTML(safeHref)}" target="_blank" rel="noopener noreferrer">${escapeHTML(label)}</a>`);
    return token;
  });
  return escapeHTML(tokenized)
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*([^*]+)\*/g, '<em>$1</em>')
    .replace(/ACADEMYLINK(\d+)TOKEN/g, (_match, index) => links[Number(index)] || '');
}

function renderAcademyMarkdown(markdown) {
  const media = [];
  const hold = (type, url) => {
    let safeUrl = '';
    try {
      const parsed = new URL(url);
      if (parsed.protocol === 'https:' && (parsed.hostname.endsWith('.liblib.cloud') || parsed.hostname.endsWith('.liblib.art'))) safeUrl = parsed.href;
    } catch {}
    if (!safeUrl) return '';
    const token = `ACADEMYMEDIA${media.length}TOKEN`;
    media.push({ type, url: safeUrl });
    return `\n\n${token}\n\n`;
  };
  const normalized = String(markdown || '')
    .replace(/<video\b[^>]*src=["']([^"']+)["'][^>]*>[\s\S]*?<\/video>/gi, (_match, url) => hold('video', url))
    .replace(/<img\b[^>]*src=["']([^"']+)["'][^>]*\/?>/gi, (_match, url) => hold('image', url))
    .replace(/<\/?p\b[^>]*>/gi, '\n\n');
  const blocks = [];
  let paragraph = [];
  let list = '';
  const flushParagraph = () => {
    if (paragraph.length) blocks.push(`<p>${paragraph.map(renderAcademyInline).join('<br>')}</p>`);
    paragraph = [];
  };
  const flushList = () => { if (list) blocks.push(`</${list}>`); list = ''; };
  for (const rawLine of normalized.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line) { flushParagraph(); flushList(); continue; }
    const mediaMatch = line.match(/^ACADEMYMEDIA(\d+)TOKEN$/);
    if (mediaMatch) {
      flushParagraph(); flushList();
      const item = media[Number(mediaMatch[1])];
      if (item?.type === 'image') blocks.push(`<figure class="academy-media"><img src="${escapeHTML(item.url)}" alt="学院教程配图" loading="lazy"></figure>`);
      if (item?.type === 'video') blocks.push(`<figure class="academy-media"><video src="${escapeHTML(item.url)}" controls preload="metadata"></video></figure>`);
      continue;
    }
    const heading = line.match(/^(#{1,4})\s+(.+)$/);
    if (heading) {
      flushParagraph(); flushList();
      const level = Math.min(4, heading[1].length + 1);
      blocks.push(`<h${level}>${renderAcademyInline(heading[2])}</h${level}>`);
      continue;
    }
    if (/^[-*_]{3,}$/.test(line)) { flushParagraph(); flushList(); blocks.push('<hr>'); continue; }
    const quote = line.match(/^>\s?(.*)$/);
    if (quote) { flushParagraph(); flushList(); blocks.push(`<blockquote>${renderAcademyInline(quote[1])}</blockquote>`); continue; }
    const bullet = line.match(/^[-*]\s+(.+)$/);
    const ordered = line.match(/^\d+[.)、]\s+(.+)$/);
    if (bullet || ordered) {
      flushParagraph();
      const needed = ordered ? 'ol' : 'ul';
      if (list !== needed) { flushList(); blocks.push(`<${needed}>`); list = needed; }
      blocks.push(`<li>${renderAcademyInline((ordered || bullet)[1])}</li>`);
      continue;
    }
    flushList(); paragraph.push(line);
  }
  flushParagraph(); flushList();
  return blocks.join('');
}

function readAcademyProgress() {
  try { return JSON.parse(localStorage.getItem('libtv-replica:academy-progress-v1') || '{}'); }
  catch { return {}; }
}

function renderAcademyArticle(articleId) {
  const article = window.LIBTV_ACADEMY_ARTICLES?.find((item) => item.articleId === articleId);
  if (!article) return '<section class="updates-empty"><h2>未找到该教程</h2><button class="secondary-action" data-article-back>返回学院</button></section>';
  const tags = (article.tags || []).map((tag) => `<span>${escapeHTML(tag)}</span>`).join('');
  const done = Boolean(readAcademyProgress()[articleId]?.done);
  const mediaUrls = [...new Set([...String(article.contentMd || '').matchAll(/<(?:img|video)\b[^>]*src=["']([^"']+)["']/gi)].map((m) => m[1]))].slice(0, 8);
  const materials = mediaUrls.length
    ? mediaUrls.map((url, index) => `<a href="${escapeHTML(url)}" target="_blank" rel="noopener noreferrer">素材 ${String(index + 1).padStart(2, '0')} ↗</a>`).join('')
    : '<span class="academy-muted">本文没有可单独打开的媒体素材。</span>';
  return `<button class="public-back" data-article-back>‹ <span>返回学院</span></button>
    <article class="academy-article">
      <header class="academy-article-header"><span class="public-eyebrow">LIBTV ACADEMY · 公开教程</span><h1>${escapeHTML(article.title)}</h1><p>${escapeHTML(article.summary || '')}</p><div class="academy-article-meta"><span>阅读约 ${Number(article.readingMinutes) || 0} 分钟</span><span>访客可读</span><span>${done ? '已完成 ✓' : '学习中'}</span></div><div class="academy-article-tags">${tags}</div></header>
      <div class="academy-article-content">${renderAcademyMarkdown(article.contentMd)}</div>
      <section class="academy-practice">
        <div class="academy-practice-card"><span class="public-eyebrow">PROGRESS</span><h3>学习进度</h3><p>完成阅读后保存到本机，下次继续学习。</p><button data-complete-article="${escapeHTML(articleId)}" ${done ? 'disabled' : ''}>${done ? '已完成 ✓' : '标记为已读完'}</button></div>
        <div class="academy-practice-card"><span class="public-eyebrow">MATERIALS</span><h3>素材包 · ${mediaUrls.length}</h3><p>打开教程中的公开配图与视频，按课程步骤练习。</p><div class="academy-material-links">${materials}</div></div>
        <div class="academy-practice-card"><span class="public-eyebrow">AI PRACTICE</span><h3>AI 跟练</h3><p>把课程提示词带入本地制作台，按“剧本 → 资产 → 分镜 → 生成 → 剪辑”逐步验收。</p><button class="academy-practice-link" data-start-practice="${escapeHTML(articleId)}">开始跟练</button><a class="academy-practice-link secondary-practice-link" href="libtv-studio/index.html?course=${encodeURIComponent(article.title)}">打开画布 ↗</a></div>
      </section>
      <footer class="academy-article-footer"><button class="secondary-action" data-article-back>返回学院教程</button></footer>
    </article>`;
}

function updatePageMeta(title, description, image = '') {
  const fullTitle = title && !String(title).startsWith('LibTV') ? `${title} · LibTV` : (title || 'LibTV - 专业视频创作工具');
  document.title = fullTitle;
  const set = (selector, attribute, value) => {
    const element = document.querySelector(selector);
    if (element && value) element.setAttribute(attribute, value);
  };
  set('meta[name="description"]', 'content', description);
  set('meta[property="og:title"]', 'content', fullTitle);
  set('meta[property="og:description"]', 'content', description);
  set('meta[name="twitter:title"]', 'content', fullTitle);
  set('meta[name="twitter:description"]', 'content', description);
  if (image) {
    const absoluteImage = new URL(image, document.baseURI).href;
    set('meta[property="og:image"]', 'content', absoluteImage);
    set('meta[name="twitter:image"]', 'content', absoluteImage);
  }
}

function navigatePublicPage(page, push = true, activityId = null, academyArticleId = null, replace = false) {
  const routes = { home: '/', activity: '/activity', academy: '/academy', challenge: '/activity', plugin: '/plugin', plugins: '/plugin', desktop: '/desktop', mobile: '/mobile', updates: '/feature-updates', 'feature-updates': '/feature-updates', '3d': '/3d-box', '3d-box': '/3d-box' };
  const knownPage = ['activity-detail', 'academy-article'].includes(page) || Object.hasOwn(routes, page);
  const canonical = !knownPage ? 'not-found' : page === 'challenge' ? 'activity' : page === 'plugins' ? 'plugin' : page === 'updates' ? 'feature-updates' : page === '3d' ? '3d-box' : page;
  const path = page === 'activity-detail' ? '/activity/' + activityId : page === 'academy-article' ? '/academy/article/' + academyArticleId : routes[page] || '/';
  const currentPath = currentAppPath();
  if (push && currentPath !== path) history.pushState({ page: canonical }, '', appUrl(path));
  else if (replace && currentPath !== path) history.replaceState({ page: canonical }, '', appUrl(path));
  const main = document.querySelector('main');
  let outlet = document.querySelector('#public-page');
  if (!outlet) { outlet = document.createElement('main'); outlet.id = 'public-page'; outlet.className = 'public-page'; document.body.insertBefore(outlet, document.querySelector('.red-packet')); }
  const home = canonical === 'home' || (knownPage && path === '/');
  document.body.classList.toggle('public-route', !home);
  main.hidden = !home;
  outlet.hidden = home;
  document.querySelector('#launch-overlay')?.classList.add('dismissed');
  document.querySelectorAll('[data-view]').forEach((button) => button.classList.toggle('active', button.dataset.view === canonical || ((canonical === 'activity' || canonical === 'activity-detail') && button.dataset.view === 'challenge') || (canonical === 'academy-article' && button.dataset.view === 'academy') || (canonical === 'plugin' && button.dataset.view === 'plugins')));
  if (home) { updatePageMeta('LibTV - 专业视频创作工具', 'LibTV 公开页面与一体化 AI 影视制作工作台复刻：活动、学院、精选、分镜、素材、任务和本地渲染。', 'assets/campaign-01.webp'); window.scrollTo({ top: 0, behavior: 'smooth' }); return; }
  const pageData = publicPages[canonical] || publicPages.home;
  outlet.innerHTML = canonical === 'not-found'
    ? '<section class="not-found-panel"><span>404</span><h1>页面不存在</h1><p>地址可能已变更，或该公开页面尚未收录。</p><button class="primary-action" data-not-found-home>返回首页</button></section>'
    : canonical === 'activity-detail' ? renderActivityDetail(activityId) : canonical === 'academy-article' ? renderAcademyArticle(academyArticleId) : renderPublicPage(canonical, pageData);
  let metaTitle = canonical === 'not-found' ? '页面不存在 · 404' : (pageData?.title || 'LibTV');
  let metaDescription = canonical === 'not-found' ? '页面不存在或地址已变更。' : (pageData?.subtitle || 'LibTV 公开活动与创作内容。');
  let metaImage = '';
  if (canonical === 'activity-detail') {
    const activityIndex = activityIds.indexOf(Number(activityId));
    metaTitle = publicPages.activity.cards[activityIndex]?.[0] || '活动详情';
    metaDescription = publicPages.activity.cards[activityIndex]?.[2] || 'LibTV 活动规则、作品与获奖信息。';
    if (activityIndex >= 0) metaImage = `assets/campaign-${String(activityIndex + 1).padStart(2, '0')}.webp`;
  } else if (canonical === 'academy-article') {
    const article = window.LIBTV_ACADEMY_ARTICLES?.find((item) => item.articleId === academyArticleId);
    metaTitle = article?.title || '学院教程';
    metaDescription = article?.summary || 'LibTV 公开学院教程。';
    metaImage = article?.cover || '';
  }
  updatePageMeta(metaTitle, metaDescription, metaImage);
  window.scrollTo({ top: 0, behavior: 'smooth' });
  outlet.querySelector('[data-not-found-home]')?.addEventListener('click', () => navigatePublicPage('home'));
  outlet.querySelectorAll('[data-public-action="login-required"]').forEach((button) => button.addEventListener('click', openLogin));
  outlet.querySelectorAll('[data-public-action="download-not-installed"]').forEach((button) => button.addEventListener('click', () => showToast('本地复刻不提供原站安装包下载。')));
  outlet.querySelectorAll('[data-activity-id]').forEach((button) => button.addEventListener('click', (event) => { event.stopPropagation(); navigatePublicPage('activity-detail', true, Number(button.dataset.activityId)); }));
  outlet.querySelectorAll('.activity-card').forEach((card) => {
    card.style.cursor = 'pointer';
    card.tabIndex = 0;
    card.setAttribute('role', 'button');
    card.addEventListener('click', () => card.querySelector('[data-activity-id]')?.click());
    card.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); card.querySelector('[data-activity-id]')?.click(); }
    });
  });
  outlet.querySelectorAll('[data-tutorial-id]').forEach((button) => button.addEventListener('click', (event) => { event.stopPropagation(); navigatePublicPage('academy-article', true, null, button.dataset.tutorialId); }));
  outlet.querySelectorAll('.tutorial-card').forEach((card) => {
    card.style.cursor = 'pointer';
    card.addEventListener('click', () => card.querySelector('[data-tutorial-id]')?.click());
  });
  outlet.querySelectorAll('[data-award-video]').forEach((button) => button.addEventListener('click', () => openVideoDialog(button.dataset.awardTitle, button.dataset.awardVideo, button.dataset.awardCover)));
  outlet.querySelector('[data-event-back]')?.addEventListener('click', () => navigatePublicPage('challenge'));
  outlet.querySelectorAll('[data-article-back]').forEach((button) => button.addEventListener('click', () => navigatePublicPage('academy', false, null, null, true)));
  outlet.querySelectorAll('[data-complete-article]').forEach((button) => button.addEventListener('click', () => {
    const progress = readAcademyProgress();
    progress[button.dataset.completeArticle] = { done: true, completedAt: new Date().toISOString() };
    try { localStorage.setItem('libtv-replica:academy-progress-v1', JSON.stringify(progress)); } catch {}
    fetch('/api/academy/progress', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ articleId: button.dataset.completeArticle, done: true }) }).catch(() => {});
    button.textContent = '已完成 ✓';
    button.disabled = true;
    showToast('学习进度已保存到本机。');
  }));
  outlet.querySelector('[data-event-create]')?.addEventListener('click', openLogin);
  outlet.querySelectorAll('[data-course-tab]').forEach((button) => button.addEventListener('click', () => {
    outlet.querySelectorAll('[data-course-tab]').forEach((tab) => tab.classList.toggle('selected', tab === button));
    showToast(button.dataset.courseTab === 'mine' ? '我的课程需要登录授权后查看。' : button.dataset.courseTab === 'highlights' ? '显示 LibTV 亮点功能。' : '当前显示公开课程广场。');
  }));
  outlet.querySelectorAll('[data-start-practice]').forEach((button) => button.addEventListener('click', () => openPracticeChecklist(button.dataset.startPractice, button.closest('.academy-article')?.querySelector('h1')?.textContent || '课程')));
  if (canonical === 'academy') setupAcademyTools(outlet);
  if (canonical === 'activity') setupActivityTools(outlet);
  if (canonical === '3d-box') setup3DPrevis(outlet);
  if (canonical === 'plugin') setupPluginCenter(outlet);
  if (canonical === 'desktop') setupDesktopCenter(outlet);
  if (canonical === 'mobile') setupMobileStatus(outlet);
  outlet.querySelector('[data-public-back]')?.addEventListener('click', () => navigatePublicPage('home'));
  outlet.querySelectorAll('[data-agent-choice]').forEach((button) => button.addEventListener('click', () => {
    outlet.querySelectorAll('[data-agent-choice]').forEach((item) => item.classList.toggle('selected', item === button));
  }));
  outlet.querySelector('[data-copy-plugin]')?.addEventListener('click', async () => {
    const text = outlet.querySelector('.plugin-steps pre')?.textContent || '';
    try { await navigator.clipboard.writeText(text); showToast('安装说明已复制。'); }
    catch { showToast('请手动选择并复制安装说明。'); }
  });
}

function setup3DPrevis(root) {
  if (root.dataset.previsReady === '1') return;
  root.dataset.previsReady = '1';
  const panel = document.createElement('section');
  panel.className = 'previs-panel';
  panel.innerHTML = `
    <div class="section-title-row"><h2>轻量机位预演</h2><span>本地保存 · 无需模型</span></div>
    <div class="previs-stage"><div class="previs-grid"></div><div class="previs-actor" id="previs-actor">角色 A</div><div class="previs-camera" id="previs-camera">CAM</div></div>
    <div class="previs-controls">
      <label>角色 X <input id="previs-x" type="range" min="15" max="75" value="42" /></label>
      <label>机位 Yaw <input id="previs-yaw" type="range" min="-180" max="180" value="25" /></label>
      <label>俯仰 Pitch <input id="previs-pitch" type="range" min="-45" max="45" value="8" /></label>
      <label>镜头 <select id="previs-lens"><option>24mm</option><option selected>35mm</option><option>50mm</option><option>85mm</option></select></label>
    </div>
    <div class="previs-actions"><button class="primary-action" data-previs-save>保存机位</button><button class="secondary-action" data-previs-capture>拍摄当前机位</button><button class="secondary-action" data-previs-export>导出机位 JSON</button><button class="primary-action" data-previs-send>发送到分镜</button></div>
    <div class="previs-captures"><h3>机位快照</h3><div class="previs-capture-list"></div></div>`;
  root.appendChild(panel);
  const actor = panel.querySelector('#previs-actor');
  const camera = panel.querySelector('#previs-camera');
  const state = () => ({
    characterX: Number(panel.querySelector('#previs-x').value),
    yaw: Number(panel.querySelector('#previs-yaw').value),
    pitch: Number(panel.querySelector('#previs-pitch').value),
    lens: panel.querySelector('#previs-lens').value,
  });
  const update = () => {
    const value = state();
    actor.style.left = `${value.characterX}%`;
    camera.style.left = `${Math.max(8, Math.min(88, value.characterX + 18))}%`;
    camera.style.transform = `translateX(-50%) rotate(${-value.yaw / 8}deg)`;
    panel.querySelector('.previs-stage').style.setProperty('--pitch', `${value.pitch}deg`);
  };
  panel.querySelectorAll('input,select').forEach((input) => input.addEventListener('input', update));
  const captureKey = 'libtv-replica:previs-captures';
  const readCaptures = () => { try { return JSON.parse(localStorage.getItem(captureKey) || '[]'); } catch { return []; } };
  let captures = readCaptures();
  const renderCaptures = () => {
    const list = panel.querySelector('.previs-capture-list');
    list.innerHTML = captures.length ? captures.map((shot, index) => `<article><b>CAM ${String(index + 1).padStart(2, '0')}</b><span>${escapeHTML(shot.lens)} · Yaw ${shot.yaw}° · Pitch ${shot.pitch}°</span><button data-capture-delete="${escapeHTML(shot.id)}">删除</button></article>`).join('') : '<p class="academy-muted">暂无快照。</p>';
    list.querySelectorAll('[data-capture-delete]').forEach((button) => button.addEventListener('click', () => {
      captures = captures.filter((shot) => shot.id !== button.dataset.captureDelete);
      localStorage.setItem(captureKey, JSON.stringify(captures));
      renderCaptures();
    }));
  };
  panel.querySelector('[data-previs-save]').addEventListener('click', () => {
    localStorage.setItem('libtv-replica:previs', JSON.stringify({ ...state(), savedAt: new Date().toISOString() }));
    showToast('机位已保存到本机。');
  });
  panel.querySelector('[data-previs-capture]').addEventListener('click', () => {
    captures = [...captures, { ...state(), id: newId(), capturedAt: new Date().toISOString() }].slice(-12);
    localStorage.setItem(captureKey, JSON.stringify(captures));
    renderCaptures();
    showToast('已拍摄机位快照。');
  });
  panel.querySelector('[data-previs-export]').addEventListener('click', () => downloadJsonFile({ schema: 'libtv-previs/v1', current: state(), captures }, 'camera-previs.json'));
  panel.querySelector('[data-previs-send]').addEventListener('click', () => {
    localStorage.setItem('libtv-replica:previs-assign', JSON.stringify({ ...state(), sentAt: new Date().toISOString() }));
    showToast('机位已发送，可在导演台对应镜头点击“应用 3D 机位”。');
  });
  update();
  renderCaptures();
}

function setupPluginCenter(root) {
  if (root.dataset.pluginReady === '1') return;
  root.dataset.pluginReady = '1';
  const panel = document.createElement('section');
  panel.className = 'plugin-local-panel';
  panel.innerHTML = `<h2>本地 Agent 连接</h2><p>检测本机 AI Editor 桥接与技能目录；官方插件授权和市场安装仍需 LibTV 账号。</p><div class="plugin-status-row"><span id="plugin-bridge-status">AI Editor：检测中…</span><button class="secondary-action" data-plugin-check>重新检测</button></div><div class="plugin-endpoint"><code>POST /api/integrations/ai-editor/import · /export</code></div>`;
  root.appendChild(panel);
  const check = async () => {
    const label = panel.querySelector('#plugin-bridge-status');
    try {
      const response = await fetch('/api/integrations/ai-editor');
      const status = await response.json();
      label.textContent = status.connected ? `AI Editor：已连接 · ${status.tools} tools` : 'AI Editor：未连接（文件导入/导出仍可用）';
      label.classList.toggle('connected', Boolean(status.connected));
    } catch { label.textContent = 'AI Editor：需启动本地 server.app'; }
  };
  panel.querySelector('[data-plugin-check]').addEventListener('click', check);
  check();
}

function setupMobileStatus(root) {
  if (root.dataset.mobileStatusReady === '1') return;
  root.dataset.mobileStatusReady = '1';
  const panel = document.createElement('section');
  panel.className = 'plugin-local-panel mobile-status-panel';
  panel.innerHTML = '<h2>移动下载状态</h2><p>2026-12-11 核验：官方 /mobile 公开页返回 404，首页入口未提供可核验的安装包或二维码。本页保留此前公开产品介绍，不生成虚构下载码。</p><a class="secondary-action" href="https://www.liblib.tv/" target="_blank" rel="noopener noreferrer">前往官方首页核对 ↗</a>';
  root.appendChild(panel);
}

function setupDesktopCenter(root) {
  if (root.dataset.desktopReady === '1') return;
  root.dataset.desktopReady = '1';
  const panel = document.createElement('section');
  panel.className = 'desktop-local-panel';
  panel.innerHTML = `<h2>本地 / NAS 素材读取</h2><p>使用 Chrome / Edge 的目录授权读取当前会话中的视频、图片和音频；文件不会上传。</p><button class="primary-action" data-pick-directory>选择本地素材目录</button><div class="desktop-file-list"></div>`;
  const releasePanel = document.createElement('section');
  releasePanel.className = 'desktop-release-panel';
  root.appendChild(releasePanel);
  const renderReleases = (manifest) => {
    const targets = manifest?.targets || [];
    releasePanel.innerHTML = `<h2>官方稳定版安装包</h2><p>版本 ${escapeHTML(targets[0]?.release?.version || '1.1.0')} · 直接从 LibTV 官方 CDN 下载；SHA-256 可用于校验安装包。</p><div class="desktop-release-grid">${targets.map((target) => {
      const release = target.release || {};
      const download = release.download || {};
      const platform = target.platform === 'windows' ? 'Windows' : 'macOS';
      const arch = target.architecture === 'arm64' ? 'Apple Silicon' : target.architecture === 'x64' ? (target.platform === 'windows' ? 'x64' : 'Intel') : target.architecture;
      const mb = Number(download.sizeBytes || 0) / 1024 / 1024;
      return `<article><strong>${platform} ${arch}</strong><span>v${escapeHTML(release.version || '')}${mb ? ` · ${mb.toFixed(0)} MB` : ''}</span><a class="primary-action" href="${escapeHTML(download.url || '')}" target="_blank" rel="noopener noreferrer">下载 ${platform} 版</a><details><summary>SHA-256</summary><code>${escapeHTML(download.sha256 || '')}</code></details></article>`;
    }).join('')}</div>`;
  };
  renderReleases(window.LIBTV_DESKTOP_RELEASES);
  fetch('/api/desktop/releases').then((response) => response.ok ? response.json() : null).then((manifest) => { if (manifest?.targets?.length) renderReleases(manifest); }).catch(() => {});
  root.appendChild(panel);
  panel.querySelector('[data-pick-directory]').addEventListener('click', async () => {
    if (!window.showDirectoryPicker) { showToast('当前浏览器不支持目录选择，请使用 Chrome 或 Edge。'); return; }
    try {
      const handle = await window.showDirectoryPicker({ mode: 'read' });
      const files = [];
      for await (const entry of handle.values()) {
        if (entry.kind !== 'file') continue;
        const file = await entry.getFile();
        if (/^(video|image|audio)\//.test(file.type)) files.push(file);
      }
      const list = panel.querySelector('.desktop-file-list');
      list.innerHTML = files.length ? files.slice(0, 40).map((file, index) => `<article><span>${escapeHTML(file.name)}</span><small>${(file.size / 1024 / 1024).toFixed(1)} MB</small><button data-local-file="${index}">预览</button></article>`).join('') : '<p class="academy-muted">目录中没有可识别的媒体文件。</p>';
      list.querySelectorAll('[data-local-file]').forEach((button) => button.addEventListener('click', () => {
        const file = files[Number(button.dataset.localFile)];
        const url = URL.createObjectURL(file);
        openVideoDialog(file.name, url);
      }));
    } catch (error) { if (error.name !== 'AbortError') showToast('目录读取失败，请检查浏览器授权。'); }
  });
}

function setupActivityTools(root) {
  const search = root.querySelector('#activity-search');
  const status = root.querySelector('#activity-status');
  const cards = [...root.querySelectorAll('.activity-card')];
  if (!search || !status) return;
  const apply = () => {
    const query = search.value.trim().toLowerCase();
    const state = status.value;
    let visible = 0;
    cards.forEach((card) => {
      const statusText = card.querySelector('.activity-art span')?.textContent || '';
      const matchesQuery = !query || card.textContent.toLowerCase().includes(query);
      const matchesStatus = state === 'all' || statusText.includes(state);
      card.hidden = !(matchesQuery && matchesStatus);
      if (!card.hidden) visible += 1;
    });
    let empty = root.querySelector('.activity-filter-empty');
    if (!visible) {
      if (!empty) {
        empty = document.createElement('div');
        empty.className = 'academy-empty activity-filter-empty';
        empty.textContent = '没有匹配的活动。';
        root.querySelector('.activity-grid')?.after(empty);
      }
      empty.hidden = false;
    } else if (empty) empty.hidden = true;
  };
  search.addEventListener('input', apply);
  status.addEventListener('change', apply);
}

function readPracticeState(articleId) {
  try {
    const all = JSON.parse(localStorage.getItem('libtv-replica:practice-v1') || '{}');
    return Array.isArray(all[articleId]) ? all[articleId] : [];
  } catch { return []; }
}

function openPracticeChecklist(articleId, title) {
  const steps = ['阅读课程并记录关键功能', '新建或打开一个创作项目', '整理剧本、角色与参考素材', '完成至少一个分镜或节点练习', '保存结果并检查镜头/素材', '写下复盘与下一次修改目标'];
  const saved = readPracticeState(articleId);
  const render = () => {
    const state = readPracticeState(articleId);
    const done = state.filter(Boolean).length;
    showDialog(`跟练 · ${title}`, `
      <div class="practice-checklist">
        <div class="practice-progress"><b>${done}/${steps.length}</b><span>已完成步骤</span></div>
        ${steps.map((label, index) => `<label><input type="checkbox" data-practice-step="${index}" ${state[index] ? 'checked' : ''} /> ${label}</label>`).join('')}
        <div class="dialog-actions"><button class="secondary-action" data-close-practice>关闭</button><button class="primary-action" data-open-practice-canvas>打开本地画布</button></div>
      </div>`, () => {
      const save = () => {
        const all = JSON.parse(localStorage.getItem('libtv-replica:practice-v1') || '{}');
        all[articleId] = steps.map((_, index) => dialogContent.querySelector(`[data-practice-step="${index}"]`).checked);
        localStorage.setItem('libtv-replica:practice-v1', JSON.stringify(all));
      };
      dialogContent.querySelectorAll('[data-practice-step]').forEach((box) => box.addEventListener('change', () => {
        save();
        const allDone = [...dialogContent.querySelectorAll('[data-practice-step]')].every((item) => item.checked);
        if (allDone) showToast('跟练步骤已全部完成。');
        else openPracticeChecklist(articleId, title);
      }));
      dialogContent.querySelector('[data-close-practice]').addEventListener('click', closeDialog);
      dialogContent.querySelector('[data-open-practice-canvas]').addEventListener('click', () => {
        location.href = `libtv-studio/index.html?course=${encodeURIComponent(title)}`;
      });
    });
  };
  render();
}

function setupAcademyTools(root) {
  const grid = root.querySelector('.tutorial-grid');
  const tabs = root.querySelector('.public-tabs');
  if (!grid || !tabs || root.dataset.academyReady === '1') return;
  root.dataset.academyReady = '1';

  tabs.insertAdjacentHTML('beforeend', '<button data-course-tab="highlights">亮点功能</button>');
  const tools = document.createElement('div');
  tools.className = 'academy-tools';
  const categories = ['全部', '基础教程', '视频功能', '图片功能', '音频功能', '文字功能'];
  tools.innerHTML = `
    <input class="academy-search" type="search" placeholder="搜索教程、模型或功能" aria-label="搜索学院教程" />
    <div class="academy-categories">${categories.map((name, i) => `<button class="${i === 0 ? 'selected' : ''}" data-academy-category="${name}">${name}</button>`).join('')}</div>
    <span class="academy-progress-summary"></span>`;
  tabs.after(tools);

  const articles = window.LIBTV_ACADEMY_ARTICLES || [];
  const cards = [...grid.querySelectorAll('.tutorial-card')];
  cards.forEach((card, index) => {
    const article = articles[index] || {};
    const haystack = [article.title, article.summary, ...(article.tags || []), article.contentMd || ''].join(' ').toLowerCase();
    card.dataset.search = haystack;
    card.dataset.tags = (article.tags || []).join('|');
    if (readAcademyProgress()[article.articleId]?.done) {
      card.classList.add('completed');
      const badge = document.createElement('span');
      badge.className = 'academy-done-badge';
      badge.textContent = '已完成 ✓';
      card.prepend(badge);
    }
    const practice = readPracticeState(article.articleId);
    const practiceCount = practice.filter(Boolean).length;
    if (practiceCount) {
      const practiceBadge = document.createElement('span');
      practiceBadge.className = 'academy-practice-badge';
      practiceBadge.textContent = `跟练 ${practiceCount}/6`;
      card.prepend(practiceBadge);
    }
  });

  const empty = document.createElement('div');
  empty.className = 'academy-empty';
  empty.hidden = true;
  empty.textContent = '没有找到匹配的教程，换个关键词或分类试试。';
  grid.after(empty);

  const highlights = document.createElement('section');
  highlights.className = 'academy-highlights';
  highlights.hidden = true;
  const featureItems = [
    ['剧本与导演', '原创/改编、分镜拆解与镜头调度'],
    ['角色造型室', '三视图、妆造、服装与一致性锁定'],
    ['3D-BOX 导演台', '空间预演、机位、运动轨迹与多视角'],
    ['分镜生成器', '批量分镜图、视频生成器组与失败重拍'],
    ['智能剪辑', '字幕、节奏、混音与工程导出'],
    ['音频与音色', '配音、声音克隆、音乐、音效与变速'],
  ];
  highlights.innerHTML = featureItems.map(([title, desc], i) => `<article><span>0${i + 1}</span><h3>${title}</h3><p>${desc}</p></article>`).join('');
  grid.after(highlights);

  const mine = document.createElement('div');
  mine.className = 'academy-mine';
  mine.hidden = true;
  mine.innerHTML = '<h3>我的课程</h3><p>登录后查看已购课程、学习进度、练习素材和跟练记录。</p><button type="button">登录查看</button>';
  grid.after(mine);
  mine.querySelector('button').addEventListener('click', openLogin);

  let category = '全部';
  let query = '';
  const applyFilters = () => {
    let visible = 0;
    cards.forEach((card) => {
      const matchQuery = !query || card.dataset.search.includes(query);
      const matchCategory = category === '全部' || (card.dataset.tags || '').includes(category);
      const show = matchQuery && matchCategory;
      card.hidden = !show;
      if (show) visible += 1;
    });
    empty.hidden = visible > 0;
  };
  tools.querySelector('.academy-search').addEventListener('input', (event) => {
    query = event.target.value.trim().toLowerCase();
    applyFilters();
  });
  tools.querySelectorAll('[data-academy-category]').forEach((button) => {
    button.addEventListener('click', () => {
      category = button.dataset.academyCategory;
      tools.querySelectorAll('[data-academy-category]').forEach((item) => item.classList.toggle('selected', item === button));
      applyFilters();
    });
  });

  const doneCount = articles.filter((article) => readAcademyProgress()[article.articleId]?.done).length;
  const practiceDoneCount = articles.filter((article) => {
    const state = readPracticeState(article.articleId);
    return state.length === 6 && state.every(Boolean);
  }).length;
  const progressSummary = tools.querySelector('.academy-progress-summary');
  if (progressSummary) progressSummary.textContent = `已读 ${doneCount} / ${articles.length} · 跟练 ${practiceDoneCount} / ${articles.length}`;

  root.querySelectorAll('[data-course-tab]').forEach((button) => {
    button.addEventListener('click', () => {
      const mode = button.dataset.courseTab;
      const square = mode === 'square';
      const isHighlights = mode === 'highlights';
      tools.hidden = !square;
      grid.hidden = !square;
      empty.hidden = true;
      highlights.hidden = !isHighlights;
      mine.hidden = mode !== 'mine';
      if (square) applyFilters();
    });
  });
}

function renderPublicPage(page, data) {
  const back = '<button class="public-back" data-public-back>‹ <span>返回首页</span></button>';
  if (page === 'activity') return `${back}<section class="public-hero"><span class="public-eyebrow">LIBTV COMMUNITY</span><h1>${data.title}</h1><p>${data.subtitle}</p></section><div class="activity-tools"><input id="activity-search" type="search" placeholder="搜索活动名称或奖励" aria-label="搜索活动" /><select id="activity-status" aria-label="活动状态"><option value="all">全部状态</option><option value="预报名">预报名</option><option value="进行中">进行中</option><option value="评审中">评审中</option><option value="已颁奖">已颁奖</option></select></div><div class="activity-grid">${data.cards.map(([title,status,description],index) => `<article class="activity-card"><div class="activity-art"><img src="assets/campaign-${String(index+1).padStart(2,'0')}.webp" alt="${escapeHTML(title)}" loading="lazy" /><span>${escapeHTML(status)}</span></div><div class="activity-copy"><h2>${escapeHTML(title)}</h2><p>${escapeHTML(description)}</p><button data-activity-id="${activityIds[index]}">查看活动 <b>↗</b></button></div></article>`).join('')}</div>`;
  if (page === 'academy') {
    const articles = window.LIBTV_ACADEMY_ARTICLES || [];
    return `${back}<section class="public-hero"><span class="public-eyebrow">LIBTV ACADEMY</span><h1>${data.title}</h1><p>${data.subtitle}</p></section><div class="academy-course"><div class="academy-course-art"><img src="assets/feature-01.webp" alt="LibTV 的第一门 AI 课" /></div><div class="academy-course-copy"><span class="public-eyebrow">官方课程</span><h2>${escapeHTML(data.course)}</h2><p>${escapeHTML(data.courseDescription)}</p><strong>¥39 起</strong><button data-public-action="login-required">立即购买</button></div></div><div class="public-tabs"><button class="selected" data-course-tab="square">课程广场</button><button data-course-tab="mine">我的课程</button></div><div class="tutorial-grid">${articles.map((article,index) => `<article class="tutorial-card"><img src="assets/tutorial-${String(index+1).padStart(2,'0')}.webp" alt="${escapeHTML(article.title)}" loading="lazy" /><div><small>阅读 ${Number(article.readingMinutes) || 0} min</small><h3>${escapeHTML(article.title)}</h3><p>${escapeHTML(article.summary || '')}</p><button data-tutorial-id="${escapeHTML(article.articleId)}">阅读教程 ↗</button></div></article>`).join('')}</div>`;
  }
  if (page === 'plugin') return `${back}<section class="public-hero plugin-hero"><span class="public-eyebrow">LIBTV PLUGIN</span><h1>${data.title}</h1><p>${data.subtitle}</p><a class="public-guide" href="https://resonate.feishu.cn/" target="_blank" rel="noreferrer">查看使用指南 ↗</a></section><section class="plugin-setup"><h2>选择你使用的 Agent</h2><div class="agent-options">${data.agents.map((agent,index) => `<button class="agent-option ${index===0?'selected':''}" data-agent-choice>${escapeHTML(agent)}</button>`).join('')}</div><div class="plugin-steps"><article><b>1</b><h3>复制并发送给你的 Agent</h3><p>让你的 Agent 为你安装好 Plugin。</p><pre>帮我安装 LibTV Plugin，让我可以在这里创作影像。\n1. 添加插件目录：codex plugin marketplace add https://github.com/liblib-ai/marketplace.git --ref main\n2. 安装插件：codex plugin add libtv@libtv\n3. 新建任务后完成 LibTV 账户授权。</pre><button data-copy-plugin>复制安装说明</button></article><article><b>2</b><h3>连接账户，开始创作</h3><p>账户授权完成后，让 Agent 帮你生成图片、视频，或整理创作素材。此处只展示公开说明，不会启动安装或授权。</p></article></div><h2>看看 LibTV Plugin 能做什么</h2><div class="plugin-features">${data.features.map((item,index) => `<article><span>0${index+1}</span><h3>${escapeHTML(item)}</h3></article>`).join('')}</div></section>`;
  if (page === 'feature-updates') return `${back}<section class="public-hero"><span class="public-eyebrow">RELEASE NOTES</span><h1>${data.title}</h1><p>${data.subtitle}</p></section><div class="updates-empty"><span>✦</span><h2>暂无版本更新记录</h2></div>`;
  if (page === '3d-box') return `${back}<section class="public-hero box-hero"><span class="public-eyebrow">LIBTV 3D-BOX</span><h1>${data.title}</h1><p>${data.subtitle}</p></section><section class="box-workspace"><div class="box-create-panel"><div class="box-preview"><span class="box-grid-mark">▦</span><strong>LibTV 3D-BOX</strong><small>专业影视空间</small></div><div class="box-prompt"><label for="box-description">描述你的场景</label><textarea id="box-description" placeholder="描述空间、主体与镜头运动"></textarea><div class="box-controls"><label>画幅比例 <select><option>16:9</option><option>9:16</option><option>1:1</option></select></label><label>模式 <select><option>自动</option></select></label><button class="desktop-download" data-public-action="login-required">生成</button></div></div></div><div class="box-my"><h2>我的 3D-BOX</h2><div><span>▦</span><p>登录后查看和管理你的 3D-BOX 项目</p><button class="secondary-action" data-public-action="login-required">登录后查看你的 3D-BOX</button></div></div></section>`;
  return `${back}<section class="public-hero desktop-hero"><span class="public-eyebrow">LIBTV STUDIO</span><h1>${escapeHTML(data.title)}</h1><p>${escapeHTML(data.subtitle)}</p><button class="desktop-download" data-public-action="download-not-installed">下载 MacOS 版 LibTV</button><small>安装登录最新版，立刻领取 600 积分奖励</small></section><section class="desktop-features"><h2>从灵感到交付，覆盖专业创作全链路</h2><p>充分发挥桌面端的性能和生态优势，带来优于 LibTV 网页端的创作体验。</p><div class="desktop-feature-grid">${data.features.map(([title,desc],i) => `<article><img src="assets/desktop-0${i+1}.webp" alt="${escapeHTML(title)}" loading="lazy" /><h3>${escapeHTML(title)}</h3><p>${escapeHTML(desc)}</p></article>`).join('')}</div><button class="desktop-download secondary-download" data-public-action="download-not-installed">开始你的本地影视创作</button></section>`;
}

function readLocalOrders() {
  try { return JSON.parse(localStorage.getItem('libtv-replica:orders-v1') || '[]'); }
  catch { return []; }
}

function writeLocalOrders(orders) {
  localStorage.setItem('libtv-replica:orders-v1', JSON.stringify(orders.slice(0, 50)));
}

async function openCommerceView(view) {
  const titles = { membership: '开通会员', credits: '积分超市', enterprise: '企业采购' };
  showDialog(titles[view] || '本地商业化', '<div class="commerce-loading">正在读取本地商品、配额与订单…</div>');
  let catalog = null;
  let orders = [];
  let commerceConnected = false;
  try {
    const [catalogResponse, ordersResponse] = await Promise.all([
      fetch('/api/commerce/catalog'), fetch('/api/commerce/orders'),
    ]);
    if (catalogResponse.ok) catalog = await catalogResponse.json();
    if (ordersResponse.ok) {
      orders = (await ordersResponse.json()).orders || [];
      commerceConnected = true;
    }
  } catch {}
  if (!commerceConnected) orders = readLocalOrders();
  if (!catalog) {
    catalog = {
      paymentEnabled: false, currency: 'CNY',
      memberships: [{ id: 'creator-monthly', name: '创作者月卡', price: 39, period: 'month', credits: 3000 }],
      credits: [{ id: 'credits-100', name: '100 积分', price: 9, credits: 100 }],
      enterprise: { features: ['团队空间', '统一配额', '发票与采购', '专属支持'] },
    };
  }
  const memberships = catalog.memberships || [];
  const creditPacks = catalog.credits || [];
  const orderRows = orders.length ? orders.slice(0, 6).map((order) => `
    <tr><td>${escapeHTML(order.item_id)}</td><td>¥${Number(order.amount)}</td><td>${escapeHTML(order.status)}</td><td>${escapeHTML(String(order.created_at || '').slice(0, 16).replace('T', ' '))}</td></tr>`).join('')
    : '<tr><td colspan="4">暂无本地订单</td></tr>';
  const cards = view === 'enterprise' ? `
    <div class="commerce-enterprise">
      <p>团队空间、统一配额、发票与采购、专属支持。当前表单只保存到本机，提交后接入企业 CRM。</p>
      <form id="enterprise-lead-form">
        <label>公司名称<input name="company" required placeholder="公司 / 团队名称" /></label>
        <label>联系人<input name="contact" required placeholder="姓名与联系方式" /></label>
        <label>需求<textarea name="needs" rows="3" placeholder="团队规模、模型用量、部署与发票需求"></textarea></label>
        <button type="submit" class="primary-action">保存采购线索</button>
      </form>
    </div>` : `
    <div class="commerce-summary"><span>本地演示配额：<b>100 积分</b></span><span>支付状态：<b>待开通</b></span></div>
    <div class="commerce-grid">
      ${(view === 'membership' ? memberships : creditPacks).map((item) => `
        <article class="commerce-card">
          <h3>${escapeHTML(item.name)}</h3>
          <strong>¥${item.price}<small>${item.period === 'year' ? '/年' : item.period === 'month' ? '/月' : ''}</small></strong>
          <p>${item.credits ? `${item.credits.toLocaleString()} 积分` : '按项目用量计费'}</p>
          <button data-buy-item="${escapeHTML(item.id)}">创建订单</button>
        </article>`).join('')}
    </div>
    <section class="commerce-orders"><h3>最近订单</h3><table><thead><tr><th>项目</th><th>金额</th><th>状态</th><th>创建时间</th></tr></thead><tbody>${orderRows}</tbody></table></section>`;
  showDialog(titles[view], `
    <div class="commerce-panel">
      <div class="panel-intro"><p>会员、积分、订单和配额的本地数据模型已就绪；真实支付、发票和发货等待商户服务接入。订单保存在${commerceConnected ? 'SQLite' : '当前浏览器'}。</p><span class="local-badge">LOCAL · NO PAYMENT</span></div>
      ${cards}
      <div class="dialog-actions"><button class="secondary-action" data-close-dialog>关闭</button></div>
    </div>`, () => {
    dialogContent.querySelector('[data-close-dialog]')?.addEventListener('click', closeDialog);
    dialogContent.querySelectorAll('[data-buy-item]').forEach((button) => button.addEventListener('click', async () => {
      button.disabled = true;
      const item = [...memberships, ...creditPacks].find((entry) => entry.id === button.dataset.buyItem);
      try {
        const response = await fetch('/api/commerce/orders', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ itemId: button.dataset.buyItem }),
        });
        if (!response.ok) throw new Error('order failed');
        const result = await response.json();
        showToast(`订单 ${result.order.id} 已创建，等待支付服务接入。`);
      } catch {
        const timestamp = new Date().toISOString();
        const local = readLocalOrders();
        const order = {
          id: `browser_${crypto.randomUUID()}`, item_id: button.dataset.buyItem,
          amount: Number(item?.price || 0), currency: catalog.currency || 'CNY',
          status: 'pending_payment', created_at: timestamp,
        };
        local.unshift(order);
        writeLocalOrders(local);
        showToast(`本地订单 ${order.id} 已保存，等待支付服务接入。`);
      }
      openCommerceView(view);
    }));
    dialogContent.querySelector('#enterprise-lead-form')?.addEventListener('submit', (event) => {
      event.preventDefault();
      const values = Object.fromEntries(new FormData(event.currentTarget).entries());
      let leads = [];
      try { leads = JSON.parse(localStorage.getItem('libtv-replica:enterprise-leads') || '[]'); } catch {}
      leads.push({ ...values, createdAt: new Date().toISOString() });
      localStorage.setItem('libtv-replica:enterprise-leads', JSON.stringify(leads));
      showToast('采购线索已保存到本机，待接入 CRM。');
      closeDialog();
    });
  });
}

const notificationKey = 'libtv-replica:notifications-v1';
const taskStatusKey = 'libtv-replica:task-status-cache';

function readNotifications() {
  try { return JSON.parse(localStorage.getItem(notificationKey) || '[]'); } catch { return []; }
}

function updateNotificationBadge() {
  const unread = readNotifications().filter((item) => !item.read).length;
  const badge = document.querySelector('#notification-count');
  if (!badge) return;
  badge.textContent = String(unread);
  badge.hidden = unread === 0;
}

function pushNotification(title, body, taskId = '') {
  const items = [{ id: newId(), title, body, taskId, read: false, createdAt: new Date().toISOString() }, ...readNotifications()].slice(0, 30);
  localStorage.setItem(notificationKey, JSON.stringify(items));
  updateNotificationBadge();
}

function openNotifications() {
  const items = readNotifications();
  const rows = items.length ? items.map((item) => `<article class="notification-row ${item.read ? 'read' : 'unread'}" data-notification-task="${escapeHTML(item.taskId)}"><strong>${escapeHTML(item.title)}</strong><p>${escapeHTML(item.body)}</p><small>${dateLabel(item.createdAt)}</small></article>`).join('') : '<div class="academy-empty">暂无通知。</div>';
  showDialog('通知中心', `<div class="notification-list">${rows}</div><div class="dialog-actions spread"><button class="secondary-action" data-read-notifications>全部标为已读</button><button class="primary-action" data-close-notifications>关闭</button></div>`, () => {
    dialogContent.querySelector('[data-close-notifications]').addEventListener('click', closeDialog);
    dialogContent.querySelector('[data-read-notifications]').addEventListener('click', () => {
      localStorage.setItem(notificationKey, JSON.stringify(readNotifications().map((item) => ({ ...item, read: true }))));
      updateNotificationBadge();
      openNotifications();
    });
    dialogContent.querySelectorAll('[data-notification-task]').forEach((row) => row.addEventListener('click', () => {
      if (row.dataset.notificationTask) { closeDialog(); openTaskCenter(); }
    }));
  });
}

async function pollTaskNotifications() {
  if (location.protocol === 'file:') return;
  try {
    const response = await fetch('/api/tasks');
    if (!response.ok) return;
    const tasks = (await response.json()).tasks || [];
    let cache = {};
    try { cache = JSON.parse(localStorage.getItem(taskStatusKey) || '{}'); } catch {}
    const next = {};
    tasks.forEach((task) => {
      next[task.id] = task.status;
      const previous = cache[task.id];
      if (previous && previous !== task.status && ['completed', 'failed'].includes(task.status)) {
        pushNotification(task.status === 'completed' ? '任务完成' : '任务失败', `${task.kind} · ${task.id}`, task.id);
      }
    });
    localStorage.setItem(taskStatusKey, JSON.stringify(next));
  } catch {}
}

let taskFilterState = { query: '', status: 'all' };

async function openTaskCenter() {
  showDialog('任务中心', '<div class="commerce-loading">正在读取本地任务队列…</div>');
  let tasks = [];
  let errors = [];
  let usage = null;
  let providers = [];
  let connected = false;
  try {
    const [response, errorResponse, usageResponse, providerResponse] = await Promise.all([
      fetch('/api/tasks'), fetch('/api/client-errors'), fetch('/api/usage/summary'), fetch('/api/providers'),
    ]);
    if (response.ok) {
      connected = true;
      tasks = (await response.json()).tasks || [];
      if (errorResponse.ok) errors = (await errorResponse.json()).errors || [];
      if (usageResponse.ok) usage = await usageResponse.json();
      if (providerResponse.ok) providers = (await providerResponse.json()).providers || [];
    }
  } catch {}
  if (!connected) {
    tasks = readLocalTasks();
    errors = readLocalErrors();
    usage = localUsage(tasks);
  }

  const rows = tasks.length ? tasks.slice(0, 30).map((task) => {
    const result = task.result || {};
    const error = result.error ? `<p class="task-error">${escapeHTML(result.error)}</p>` : '';
    const audio = result.artifactUrl && /\.(wav|mp3|m4a)(\?|$)/i.test(result.artifactUrl) ? `<audio controls preload="none" src="${escapeHTML(result.artifactUrl)}"></audio>` : '';
    const video = result.artifactUrl && /\.mp4(\?|$)/i.test(result.artifactUrl) ? `<video controls preload="metadata" src="${escapeHTML(result.artifactUrl)}"></video>` : '';
    const archived = (result.artifacts || []).filter((item) => item.artifactUrl);
    const imageSources = archived.length ? archived.map((item) => item.artifactUrl) : (result.images || []);
    const images = Array.isArray(imageSources) && imageSources.length ? `<div class="task-images">${imageSources.slice(0, 4).map((url) => `<a href="${escapeHTML(url)}" target="_blank" rel="noopener"><img src="${escapeHTML(url)}" alt="生成结果" loading="lazy"></a>`).join('')}</div>` : '';
    const savable = archived.length ? archived : (result.artifactUrl ? [{ artifactUrl: result.artifactUrl }] : []);
    const saveButtons = savable.length ? `<div class="task-save-assets">${savable.map((item, index) => `<button class="secondary-action" data-save-generated="${escapeHTML(item.artifactUrl)}" data-name="${escapeHTML(`${task.id}-${index + 1}${item.artifactUrl.match(/\.[a-z0-9]+$/i)?.[0] || '.bin'}`)}">存入素材库 ${index + 1}</button>`).join('')}</div>` : '';
    const provider = task.payload?.provider ? `<small>${escapeHTML(task.payload.provider)}${task.payload.model ? ` · ${escapeHTML(task.payload.model)}` : ''}</small>` : '';
    const dispatch = connected && task.status === 'pending_provider' ? `<button class="secondary-action task-dispatch" data-dispatch-task="${escapeHTML(task.id)}">配置并分发</button>` : '';
    const retry = connected && task.status === 'failed' ? `<button class="secondary-action task-dispatch" data-task-action="retry" data-task-id="${escapeHTML(task.id)}">重试</button>` : '';
    const cancel = connected && ['queued', 'pending_provider'].includes(task.status) ? `<button class="secondary-action task-dispatch" data-task-action="cancel" data-task-id="${escapeHTML(task.id)}">取消</button>` : '';
    const cost = connected && ['completed', 'failed'].includes(task.status) ? `<button class="secondary-action task-dispatch" data-task-action="cost" data-task-id="${escapeHTML(task.id)}">成本 ${Number(task.cost || 0)}</button>` : '';
    return `<article class="task-row" data-task-status="${escapeHTML(task.status)}" data-task-search="${escapeHTML(`${task.kind} ${task.id} ${JSON.stringify(task.result || {})}`.toLowerCase())}">
      <div class="task-main"><strong>${escapeHTML(task.kind)}</strong><span class="task-status ${escapeHTML(task.status)}">${escapeHTML(task.status)}</span><small>${escapeHTML(task.id)} · ${escapeHTML(String(task.created_at || '').slice(0, 19).replace('T', ' '))}</small>${provider}${dispatch}${retry}${cancel}${cost}</div>
      ${error}${audio}${video}${images}${saveButtons}
    </article>`;
  }).join('') : '<div class="academy-empty">暂无任务。可在下方创建一条泰语 TTS 测试任务。</div>';

  const providerStrip = connected && providers.length ? `<div class="provider-status">${providers.map((provider) => `<span class="${provider.configured ? 'configured' : ''}" title="${escapeHTML(provider.note || provider.mode || '')}">${escapeHTML(provider.label)} · ${provider.configured ? '已配置' : '待开通'}</span>`).join('')}</div>` : '';
  const usageCards = usage ? `<div class="usage-summary">
    <span>总任务 <b>${usage.total}</b></span><span>完成 <b>${usage.completed}</b></span>
    <span>失败 <b>${usage.failed}</b></span><span>成功率 <b>${Math.round((usage.completionRate || 0) * 100)}%</b></span>
    <span>音频 <b>${usage.audioSeconds}s</b></span><span>成本 <b>${usage.totalCost} ${usage.currency}</b></span>
  </div>` : '';
  const errorLog = `<details class="error-log"><summary>前端错误日志 · ${errors.length} 条</summary>${errors.length ? errors.slice(0, 8).map((item) => `<p><time>${escapeHTML(String(item.created_at || '').slice(0, 19))}</time>${escapeHTML(item.message)}</p>`).join('') : '<p class="academy-muted">暂无错误记录。</p>'}</details>`;

  showDialog('任务中心', `
    <div class="task-center">
      <div class="panel-intro"><p>本地队列状态：<b>${connected ? 'SQLite 已连接' : '浏览器本地模式'}</b>。${connected ? '执行 <code>python -m server.worker --loop</code> 处理 queued 任务。' : '任务只保存在当前浏览器；运行 <code>python -m server.app</code> 与 worker 后可执行真实 TTS / Seed-VC。'}</p><button class="secondary-action" id="task-refresh">刷新</button></div>
      ${providerStrip}
      <div class="asset-tools task-filter-tools"><input id="task-search" type="search" placeholder="搜索任务 ID、类型或结果" aria-label="搜索任务" /><select id="task-status-filter" aria-label="任务状态"><option value="all">全部状态</option><option value="queued">queued</option><option value="running">running</option><option value="pending_provider">pending_provider</option><option value="completed">completed</option><option value="failed">failed</option><option value="cancelled">cancelled</option></select></div>
      ${usageCards}
      <form id="task-create-form" class="task-create">
        <input name="text" required placeholder="泰语旁白文本，例如：ประตูข้างหลัง แสงในฝ่ามือ" />
        <input name="voice" value="d20a0d6f" aria-label="Voice ID" />
        <select name="language"><option value="th">ไทย</option><option value="zh-CN">中文</option><option value="en">English</option></select>
        <button type="submit" class="primary-action">创建 TTS 任务</button>
      </form>
      <div class="task-list">${rows}</div>
      <div class="academy-empty task-filter-empty" hidden>没有匹配的任务。</div>
      ${errorLog}
      <div class="dialog-actions"><button class="secondary-action" data-close-dialog>关闭</button></div>
    </div>`, () => {
    dialogContent.querySelector('[data-close-dialog]')?.addEventListener('click', closeDialog);
    const applyTaskFilters = () => {
      const query = dialogContent.querySelector('#task-search').value.trim().toLowerCase();
      const status = dialogContent.querySelector('#task-status-filter').value;
      taskFilterState = { query, status };
      let visible = 0;
      dialogContent.querySelectorAll('[data-task-status]').forEach((row) => {
        const show = (!query || row.dataset.taskSearch.includes(query)) && (status === 'all' || row.dataset.taskStatus === status);
        row.hidden = !show;
        if (show) visible += 1;
      });
      dialogContent.querySelector('.task-filter-empty').hidden = visible > 0 || !tasks.length;
    };
    dialogContent.querySelector('#task-search').value = taskFilterState.query;
    dialogContent.querySelector('#task-status-filter').value = taskFilterState.status;
    dialogContent.querySelector('#task-search').addEventListener('input', applyTaskFilters);
    dialogContent.querySelector('#task-status-filter').addEventListener('change', applyTaskFilters);
    applyTaskFilters();
    dialogContent.querySelector('#task-refresh')?.addEventListener('click', openTaskCenter);
    dialogContent.querySelectorAll('[data-dispatch-task]').forEach((button) => button.addEventListener('click', async () => {
      button.disabled = true;
      try {
        const response = await fetch(`/api/tasks/${encodeURIComponent(button.dataset.dispatchTask)}/dispatch`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}',
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'dispatch failed');
        showToast('任务已分发为 queued；worker 将按 Provider 执行。');
        watchServerTasks();
        openTaskCenter();
      } catch (error) {
        showToast(`分发失败：${error.message}`);
        button.disabled = false;
      }
    }));
    dialogContent.querySelector('#task-create-form')?.addEventListener('submit', async (event) => {
      event.preventDefault();
      const values = Object.fromEntries(new FormData(event.currentTarget).entries());
      const payload = { text: values.text, voice: values.voice, language: values.language };
      try {
        const response = await fetch('/api/tasks', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ kind: 'tts.speak', payload }),
        });
        if (!response.ok) throw new Error('create failed');
        showToast('TTS 任务已进入队列，worker 启动后自动执行。');
      } catch {
        const timestamp = new Date().toISOString();
        const local = readLocalTasks();
        local.unshift({ id: `browser_${crypto.randomUUID()}`, kind: 'tts.speak', status: 'queued', payload, result: {}, cost: 0, created_at: timestamp, updated_at: timestamp });
        writeLocalTasks(local);
        showToast('任务已保存到当前浏览器；连接本地服务与 worker 后可执行。');
      }
      openTaskCenter();
    });
    dialogContent.querySelectorAll('[data-save-generated]').forEach((button) => button.addEventListener('click', async () => {
      try {
        const response = await fetch(button.dataset.saveGenerated);
        if (!response.ok) throw new Error('download failed');
        const blob = await response.blob();
        const file = new File([blob], button.dataset.name, { type: blob.type || 'image/png' });
        await storeAsset(file);
        showToast('生成图片已存入本地素材库。');
      } catch { showToast('图片保存失败，请检查本地 artifact 服务。'); }
    }));
    dialogContent.querySelectorAll('[data-task-action]').forEach((button) => button.addEventListener('click', async () => {
      const { taskAction, taskId } = button.dataset;
      try {
        let response;
        if (taskAction === 'cost') {
          const value = Number(window.prompt('输入该任务的成本（积分）', '0'));
          if (!Number.isFinite(value) || value < 0) return;
          response = await fetch(`/api/tasks/${encodeURIComponent(taskId)}`, {
            method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ cost: value }),
          });
        } else {
          response = await fetch(`/api/tasks/${encodeURIComponent(taskId)}/${taskAction}`, { method: 'POST', body: '{}' });
        }
        if (!response.ok) throw new Error('action failed');
        showToast(`任务操作已更新：${taskAction}`);
        if (taskAction === 'retry') watchServerTasks();
        openTaskCenter();
      } catch { showToast('任务操作失败，请检查状态与本地服务。'); }
    }));
    if (window.taskCenterTimer) clearInterval(window.taskCenterTimer);
    if (connected) window.taskCenterTimer = setInterval(() => {
      const form = dialogContent.querySelector('#task-create-form');
      const typing = form && form.contains(document.activeElement);
      if (dialog.open && dialogTitle.textContent === '任务中心' && !typing) openTaskCenter();
    }, 5000);
  });
}

function openInfoView(view) {
  if (view === 'assets') return openAssetLibrary();
  if (view === 'projects') return renderProjectList();
  if (view === 'history') return renderHistory();
  if (view === 'tasks') return openTaskCenter();
  if (['enterprise', 'credits', 'membership'].includes(view)) return openCommerceView(view);
  const views = {
    plugins: ['插件', '插件菜单入口已按匿名页面采集复刻。此本地版本没有加载 LibTV 插件或第三方账户。'],
    '3d': ['3D-BOX · MiniMax M4', '已观察到 3D-BOX 和 MiniMax M4 入口；具体工作区内容及生成流程尚未取得公开页面证据。'],
    academy: ['学院 · 名导亲授', '首页公开入口可见。课程列表与课程详情页面尚未采集；登录或购买要求出现时会留在待办，不继续进入。'],
    challenge: ['创作者挑战赛', '首页公开入口可见。活动列表和报名流程尚未采集；本地不提交报名。'],
    mobile: ['LibTV 移动端', '无限画布，装进口袋，灵感来了，随时创作！下载送 400 积分。'],
    desktop: ['LibTV 桌面端', '连接本地资产与工具，打造 AI 创作工作台。安装最新版送 600 积分。'],
    updates: ['版本更新记录 · v1.5.1', '侧栏显示当前公开版本号 v1.5.1；更新记录详情还未采集。'],
    enterprise: ['企业采购', '该入口可能需要联系或登录企业账户；本地只保留公开入口。'],
    credits: ['积分超市', '积分账户与兑换页面需要授权账号，当前先保留入口。'],
    membership: ['开通会员', '套餐购买、订单与支付需要授权账号，当前先保留入口。'],
  };
  const [title, description] = views[view] || views['3d'];
  showDialog(title, `<div class="empty-state feature-empty"><span class="empty-icon">${view === 'plugins' ? '⌘' : view === 'academy' ? '♧' : view === 'mobile' ? '▯' : view === 'desktop' ? '▱' : '◇'}</span><strong>${escapeHTML(title)}</strong><p>${escapeHTML(description)}</p><button class="secondary-action" data-close-dialog>返回首页</button></div>`);
  dialogContent.querySelector('[data-close-dialog]')?.addEventListener('click', closeDialog);
}

async function handleFileSelection(files) {
  const accepted = [...files].filter((file) => /^(image|video|audio)\//.test(file.type));
  const rejected = files.length - accepted.length;
  const oversized = accepted.filter((file) => file.size > 50 * 1024 * 1024);
  const valid = accepted.filter((file) => file.size <= 50 * 1024 * 1024);
  for (const file of valid) {
    if (uploadedAssets.some((item) => item.name === file.name && item.size === file.size)) {
      showToast(`${file.name} 已在素材库中。`);
      continue;
    }
    const asset = await storeAsset(file);
    pendingUploads.push(asset);
  }
  renderAttachmentTray();
  if (rejected || oversized.length) showToast(`已跳过 ${rejected + oversized.length} 个不支持或超过 50 MB 的文件。`);
  else if (valid.length) showToast(`已添加 ${valid.length} 个素材到本地素材库。`);
}

function submitCreation() {
  const text = promptField.value.trim();
  if (!text && !pendingUploads.length) {
    promptField.focus();
    showToast('先描述创作内容，或添加一个参考素材。');
    return;
  }
  const attachmentIds = pendingUploads.map((item) => item.id);
  const entry = { id: newId(), prompt: text, model: selectedModel, mode: selectedMode, createdAt: new Date().toISOString(), attachmentNames: pendingUploads.map((item) => item.name) };
  historyEntries.unshift(entry);
  historyEntries = historyEntries.slice(0, 30);
  saveHistory();

  if (selectedMode === 'chat') {
    showDialog('本地 Agent 对话', `
      <div class="chat-log">
        <div class="chat-message user-message"><span class="chat-label">你</span><p>${escapeHTML(text || '请先查看我添加的参考素材。')}</p></div>
        <div class="chat-message assistant-message"><span class="chat-label">本地演示 Agent</span><p>我已把这条需求保存到本地记录。当前版本没有连接语言模型服务；你可以继续补充人物、时长、视觉风格和镜头参考，再把整理好的描述保存为项目。</p><div class="chat-suggestions"><button data-suggestion="补充人物设定">补充人物设定</button><button data-suggestion="整理成分镜">整理成分镜</button><button data-suggestion="设置视频风格">设置视频风格</button></div></div>
      </div><div class="dialog-actions spread"><span class="local-badge">${escapeHTML(selectedModel)} · 本地记录</span><button class="primary-action" data-save-chat>保存为项目</button></div>`, () => {
      dialogContent.querySelectorAll('[data-suggestion]').forEach((button) => button.addEventListener('click', () => {
        promptField.value = `${text}${text ? '\n\n' : ''}${button.dataset.suggestion}：`;
        closeDialog();
        promptField.focus();
      }));
      dialogContent.querySelector('[data-save-chat]').addEventListener('click', () => {
        const project = createProject({ prompt: text, mode: 'chat', model: selectedModel, attachments: attachmentIds });
        closeDialog();
        openProject(project.id);
      });
    });
  } else {
    const project = createProject({ prompt: text, mode: selectedMode, model: selectedModel, attachments: attachmentIds });
    showDialog('创作草稿已保存', `
      <div class="creation-receipt"><span class="receipt-icon">✓</span><h3>${escapeHTML(project.title)}</h3><p>项目描述、模型选择${pendingUploads.length ? `和 ${pendingUploads.length} 个素材引用` : ''}已保存在本地。视频生成服务未连接，因此没有提交云端任务。</p><div class="receipt-facts"><span>${escapeHTML(selectedModel)}</span><span>画布创作</span><span>${dateLabel(project.createdAt)}</span></div><div class="dialog-actions"><button class="secondary-action" data-view-projects>查看项目</button><button class="primary-action" data-continue>继续创作</button></div></div>`, () => {
      dialogContent.querySelector('[data-view-projects]').addEventListener('click', renderProjectList);
      dialogContent.querySelector('[data-continue]').addEventListener('click', () => { closeDialog(); promptField.focus(); });
    });
  }
  pendingUploads = [];
  renderAttachmentTray();
}

document.querySelectorAll('[data-mode]').forEach((button) => button.addEventListener('click', () => setMode(button.dataset.mode)));
document.querySelectorAll('[data-model]').forEach((button) => button.addEventListener('click', () => setModel(button.dataset.model)));
document.querySelectorAll('[data-filter]').forEach((button) => button.addEventListener('click', () => {
  activeFilter = button.dataset.filter;
  visibleCount = 20;
  document.querySelectorAll('[data-filter]').forEach((tab) => tab.classList.toggle('active', tab === button));
  renderWorks();
}));

search.addEventListener('input', renderWorks);
document.querySelector('#refresh-feed')?.addEventListener('click', async (event) => {
  const button = event.currentTarget;
  button.disabled = true;
  try {
    const response = await fetch('/api/community/feed?page=1');
    if (!response.ok) throw new Error('feed unavailable');
    const payload = await response.json();
    const existing = new Set(works.map((work) => `${work.title}|${work.author}`));
    let added = 0;
    (payload.items || []).forEach((item) => {
      const work = communityEntryToWork(item);
      const key = `${work.title}|${work.author}`;
      if (existing.has(key)) return;
      existing.add(key);
      works.unshift(work);
      added += 1;
    });
    visibleCount = 20;
    renderWorks();
    showToast(added ? `已刷新精选，新增 ${added} 条公开作品。` : '精选已是最新。');
  } catch {
    showToast('实时刷新需要本地 server.app；当前显示离线快照。');
  } finally { button.disabled = false; }
});
document.querySelector('#showcase-sort')?.addEventListener('change', (event) => {
  activeSort = event.target.value;
  visibleCount = 20;
  renderWorks();
});
document.querySelector('[data-start]').addEventListener('click', submitCreation);
document.querySelector('[data-load-more]').addEventListener('click', () => {
  visibleCount = Math.min(works.length, visibleCount + 8);
  renderWorks();
  if (visibleCount >= works.length) showToast('已展示本地收集的全部精选作品。');
});
document.querySelector('[data-search-toggle]')?.addEventListener('click', () => {
  search.focus();
  document.querySelector('#showcase-title').scrollIntoView({ behavior: 'smooth', block: 'center' });
});
document.querySelector('[data-dismiss-promo]').addEventListener('click', () => {
  document.querySelector('.promo').remove();
  writeStore(storageKeys.promo, true);
});
document.querySelector('[data-action="upload"]').addEventListener('click', () => filePicker.click());
document.querySelector('[data-action="skills"]').addEventListener('click', openSkills);
document.querySelector('[data-action="tools"]')?.addEventListener('click', openMoreMenu);
document.querySelectorAll('[data-action="login"]').forEach((button) => button.addEventListener('click', openLogin));
document.querySelectorAll('[data-home-activity]').forEach((link) => link.addEventListener('click', (event) => {
  event.preventDefault();
  navigatePublicPage('activity-detail', true, Number(link.dataset.homeActivity));
}));
document.querySelectorAll('[data-view]').forEach((button) => button.addEventListener('click', (event) => {
  event.preventDefault();
  runAction(button.dataset.view);
}));
filePicker.addEventListener('change', async () => {
  await handleFileSelection(filePicker.files);
  filePicker.value = '';
});
backupPicker.addEventListener('change', async () => {
  if (backupPicker.files[0]) await importBackup(backupPicker.files[0]);
  backupPicker.value = '';
});
document.querySelector('[data-close-dialog]').addEventListener('click', closeDialog);
document.querySelector('[data-dismiss-packet]')?.addEventListener('click', () => document.querySelector('.red-packet')?.remove());
const launchOverlay = document.querySelector('#launch-overlay');
const closeLaunch = () => { launchOverlay?.classList.add('dismissed'); writeStore(storageKeys.launchDismissed, true); };
document.querySelector('[data-close-launch]')?.addEventListener('click', closeLaunch);
launchOverlay?.addEventListener('click', (event) => { if (event.target === launchOverlay) closeLaunch(); });
if (readStore(storageKeys.launchDismissed, false)) launchOverlay?.classList.add('dismissed');
dialog.addEventListener('click', (event) => { if (event.target === dialog) closeDialog(); });
dialog.addEventListener('close', () => { if (!dialog.open) dialogContent.innerHTML = ''; });
promptField.addEventListener('keydown', (event) => {
  if (event.key === '/' && !promptField.value && !dialog.open) {
    event.preventDefault();
    openSkills();
  }
});
function openCommandPalette() {
  const commands = [
    ['我的项目', () => renderProjectList()], ['素材库', () => openAssetLibrary()], ['任务中心', () => openTaskCenter()],
    ['技能中心', () => openSkills()], ['通知中心', () => openNotifications()], ['创作记录', () => renderHistory()],
    ['3D-BOX 机位预演', () => navigatePublicPage('3d-box')], ['插件中心', () => navigatePublicPage('plugin')],
    ['桌面素材', () => navigatePublicPage('desktop')], ['活动挑战赛', () => navigatePublicPage('activity')],
    ['LibTV 学院', () => navigatePublicPage('academy')], ['创作精选', () => { closeDialog(); document.querySelector('#community')?.scrollIntoView({ behavior: 'smooth' }); }],
  ];
  showDialog('命令面板', `<input class="command-search" type="search" placeholder="搜索命令或页面" aria-label="搜索命令" /><div class="command-list">${commands.map(([label], index) => `<button data-command-index="${index}">${label}<span>↗</span></button>`).join('')}</div>`, () => {
    const input = dialogContent.querySelector('.command-search');
    const filter = () => {
      const query = input.value.trim().toLowerCase();
      dialogContent.querySelectorAll('[data-command-index]').forEach((button) => { button.hidden = Boolean(query) && !button.textContent.toLowerCase().includes(query); });
    };
    input.addEventListener('input', filter);
    dialogContent.addEventListener('keydown', (event) => {
      if (event.isComposing || !['ArrowDown', 'ArrowUp', 'Enter'].includes(event.key)) return;
      const visible = [...dialogContent.querySelectorAll('[data-command-index]')].filter((button) => !button.hidden);
      if (!visible.length) return;
      const currentIndex = visible.indexOf(document.activeElement);
      if (event.key === 'Enter' && document.activeElement === input) {
        event.preventDefault();
        visible[0].click();
      } else if (event.key === 'ArrowDown') {
        event.preventDefault();
        visible[(currentIndex + 1) % visible.length].focus();
      } else if (event.key === 'ArrowUp') {
        event.preventDefault();
        visible[(currentIndex <= 0 ? visible.length : currentIndex) - 1].focus();
      }
    });
    input.focus();
    dialogContent.querySelectorAll('[data-command-index]').forEach((button) => button.addEventListener('click', () => {
      const command = commands[Number(button.dataset.commandIndex)];
      closeDialog();
      command[1]();
    }));
  });
}

document.addEventListener('keydown', (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault();
    if (!dialog.open) openCommandPalette();
    return;
  }
  if (event.key === '/' && !dialog.open && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) {
    event.preventDefault();
    openSkills();
  }
  if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') submitCreation();
});

window.addEventListener('popstate', () => {
  const routePath = currentAppPath();
  const reverse = { '/':'home','/activity':'activity','/academy':'academy','/plugin':'plugin','/desktop':'desktop','/mobile':'mobile','/feature-updates':'feature-updates','/3d-box':'3d-box' };
  const eventRoute = routePath.match(/^\/activity\/(\d+)$/);
  const academyArticleRoute = routePath.match(/^\/academy\/article\/([a-f0-9]{32})$/i);
  if (eventRoute) navigatePublicPage('activity-detail', false, Number(eventRoute[1]));
  else if (academyArticleRoute) navigatePublicPage('academy-article', false, null, academyArticleRoute[1]);
  else navigatePublicPage(reverse[routePath] || routePath, false);
});

if (readStore(storageKeys.promo, false)) document.querySelector('.promo').remove();
setMode(selectedMode);
setModel(selectedModel, false);
syncProfileButton();
const initialAppPath = currentAppPath();
if (initialAppPath !== '/') {
  const initialRoute = { '/activity':'activity','/academy':'academy','/plugin':'plugin','/desktop':'desktop','/mobile':'mobile','/feature-updates':'feature-updates','/3d-box':'3d-box' }[initialAppPath];
  const eventRoute = initialAppPath.match(/^\/activity\/(\d+)$/);
  const academyArticleRoute = initialAppPath.match(/^\/academy\/article\/([a-f0-9]{32})$/i);
  if (eventRoute) navigatePublicPage('activity-detail', false, Number(eventRoute[1]));
  else if (academyArticleRoute) navigatePublicPage('academy-article', false, null, academyArticleRoute[1]);
  else navigatePublicPage(initialRoute || initialAppPath, false);
}
renderWorks();
loadStoredAssets();
hydrateAppState().then(() => watchServerTasks());
updateNotificationBadge();
document.querySelector('#notification-button')?.addEventListener('click', openNotifications);
setInterval(pollTaskNotifications, 20000);
setTimeout(pollTaskNotifications, 3000);
