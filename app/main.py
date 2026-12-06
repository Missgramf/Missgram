<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,maximum-scale=1,user-scalable=no">
<title>Missgram</title>
<meta name="theme-color" content="#000000">
<style>
:root {
  --bg-main: #000000;
  --bg-panel: #1c1c1e;
  --bg-hover: #2c2c2e;
  --bg-input: #1c1c1e;
  --accent: #0a84ff;
  --text-main: #ffffff;
  --text-muted: #8e8e93;
  --border: #2c2c2e;
  --green: #32d74b;
}
* { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
body {
  margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  background: var(--bg-main); color: var(--text-main); height: 100dvh; overflow: hidden;
  display: flex; flex-direction: column;
}

/* --- ЭКРАНЫ --- */
.screen { display: none; flex-direction: column; height: 100%; width: 100%; position: absolute; inset: 0; background: var(--bg-main); z-index: 1; }
.screen.active { display: flex; }

/* --- АВТОРИЗАЦИЯ --- */
#screen-auth { z-index: 200; background: var(--bg-main); display: flex; justify-content: center; align-items: center; }
.auth-card { width: 100%; max-width: 400px; padding: 24px; text-align: center; }
.auth-card h1 { font-size: 28px; font-weight: 800; margin-bottom: 8px; background: linear-gradient(135deg, #fff, #8e8e93); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.auth-card p { color: var(--text-muted); font-size: 14px; margin-bottom: 24px; }
.auth-input { width: 100%; padding: 14px; background: var(--bg-panel); border: none; border-radius: 12px; color: #fff; font-size: 16px; margin-bottom: 12px; outline: none; }
.auth-btn { width: 100%; padding: 14px; background: var(--accent); border: none; border-radius: 12px; color: #fff; font-size: 16px; font-weight: 600; cursor: pointer; margin-top: 8px; }
.auth-toggle { display: block; margin-top: 16px; color: var(--accent); font-size: 14px; cursor: pointer; }

/* --- НИЖНЯЯ НАВИГАЦИЯ (Плавающая) --- */
.bottom-nav-container {
  position: fixed; bottom: 20px; left: 12px; right: 12px; z-index: 100;
  display: flex; justify-content: center; pointer-events: none;
}
.bottom-nav {
  background: rgba(30, 30, 32, 0.85); backdrop-filter: blur(20px); border-radius: 24px;
  display: flex; justify-content: space-around; align-items: center;
  width: 100%; max-width: 400px; height: 64px; pointer-events: auto;
  padding: 0 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.5);
}
.nav-item { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; color: var(--text-muted); font-size: 11px; font-weight: 500; cursor: pointer; position: relative; flex: 1; height: 100%; border-radius: 20px; }
.nav-item.active { color: var(--accent); }
.nav-item.active .nav-icon-bg { background: rgba(10, 132, 255, 0.15); }
.nav-icon-bg { width: 52px; height: 32px; border-radius: 16px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-bottom: 2px; transition: 0.2s; }
.nav-badge { position: absolute; top: 6px; right: 14px; background: var(--accent); color: #fff; font-size: 10px; padding: 1px 5px; border-radius: 10px; font-weight: bold; }
.nav-avatar { width: 24px; height: 24px; border-radius: 50%; object-fit: cover; }

/* --- ЭКРАН 1: СПИСОК ЧАТОВ --- */
#screen-chats .top-header { display: flex; align-items: center; justify-content: space-between; padding: 16px; padding-top: env(safe-area-inset-top, 16px); }
.header-title { font-size: 22px; font-weight: 700; margin-left: 10px;}
.header-btn { background: rgba(255,255,255,0.1); border: none; border-radius: 50%; width: 38px; height: 38px; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 18px; cursor: pointer; }
.search-container { padding: 0 16px 12px; }
.search-bar { background: var(--bg-hover); border-radius: 12px; padding: 10px 16px; display: flex; align-items: center; gap: 10px; color: var(--text-muted); }
.search-bar input { background: none; border: none; color: var(--text-main); font-size: 16px; outline: none; width: 100%; }
.tabs { display: flex; background: var(--bg-hover); border-radius: 20px; margin: 0 16px 12px; padding: 4px; }
.tab { flex: 1; text-align: center; padding: 8px 0; font-size: 14px; font-weight: 500; border-radius: 16px; color: var(--text-main); cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 6px; }
.tab.active { background: #2c3e50; color: #fff; }
.tab-badge { background: rgba(255,255,255,0.2); padding: 2px 6px; border-radius: 10px; font-size: 12px; }

.chat-list { flex: 1; overflow-y: auto; padding-bottom: 100px; }
.chat-item { display: flex; align-items: center; padding: 12px 16px; gap: 12px; cursor: pointer; }
.chat-avatar { width: 54px; height: 54px; border-radius: 50%; object-fit: cover; flex-shrink: 0; background: #333; display: flex; align-items: center; justify-content: center; font-size: 24px; }
.chat-content { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 4px; }
.chat-row-top { display: flex; justify-content: space-between; align-items: baseline; }
.chat-name { font-weight: 600; font-size: 16px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.chat-time { font-size: 12px; color: var(--text-muted); }
.chat-preview { font-size: 14px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.chat-badge { background: var(--accent); color: #fff; font-size: 12px; font-weight: bold; padding: 2px 8px; border-radius: 10px; min-width: 24px; text-align: center; }

.fab {
  position: fixed; bottom: 100px; right: 20px; width: 56px; height: 56px;
  background: var(--accent); border-radius: 50%; display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 28px; box-shadow: 0 4px 12px rgba(10, 132, 255, 0.4); cursor: pointer; z-index: 10;
}

/* --- ЭКРАН 2: ЧАТ --- */
#screen-chat .chat-header { display: flex; align-items: center; padding: 10px 16px; background: var(--bg-panel); gap: 12px; padding-top: env(safe-area-inset-top, 10px); z-index: 10; }
.back-btn { background: none; border: none; color: var(--accent); font-size: 24px; cursor: pointer; padding-right: 8px; }
.chat-header-info { flex: 1; display: flex; flex-direction: column; }
.chat-header-name { font-weight: 600; font-size: 16px; }
.chat-header-status { font-size: 13px; color: var(--text-muted); }

#messages { flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 8px; background-image: url('data:image/svg+xml;utf8,<svg width="200" height="200" xmlns="http://www.w3.org/2000/svg"><g fill="none" stroke="rgba(255,255,255,0.03)" stroke-width="1.5"><circle cx="30" cy="30" r="15"/><path d="M150 50 l20 20 -20 20z"/><rect x="100" y="150" width="30" height="30" rx="5"/></g></svg>'); }
.msg { max-width: 80%; padding: 8px 12px; border-radius: 16px; background: var(--bg-panel); color: #fff; font-size: 15px; align-self: flex-start; position: relative; animation: msgIn 0.2s; }
.msg.mine { align-self: flex-end; background: #2b5278; }
.msg .time { font-size: 11px; color: rgba(255,255,255,0.5); float: right; margin: 4px 0 -4px 8px; position: relative; top: 4px; }
@keyframes msgIn { from{opacity:0; transform:translateY(5px);} to{opacity:1; transform:translateY(0);} }

#composer { display: flex; padding: 12px 16px; background: var(--bg-main); gap: 10px; align-items: center; padding-bottom: env(safe-area-inset-bottom, 12px); border-top: 1px solid var(--border); }
#msg-input { flex: 1; background: var(--bg-input); border: none; padding: 12px 16px; border-radius: 20px; color: #fff; outline: none; font-size: 16px; }
.composer-btn { background: transparent; border: none; color: var(--text-muted); font-size: 24px; cursor: pointer; display: flex; align-items: center; justify-content: center; }
.mic { background: var(--green); color: #000; width: 44px; height: 44px; border-radius: 50%; font-size: 20px; }

/* --- ЭКРАН 3: ПРОФИЛЬ / НАСТРОЙКИ --- */
.profile-top { display: flex; justify-content: space-between; padding: 16px; padding-top: env(safe-area-inset-top, 16px); }
.profile-avatar-wrap { display: flex; flex-direction: column; align-items: center; margin-top: 10px; position: relative; }
.profile-avatar { width: 100px; height: 100px; border-radius: 50%; object-fit: cover; }
.profile-name { font-size: 24px; font-weight: 700; margin-top: 12px; }
.profile-status { color: var(--text-muted); font-size: 15px; margin-top: 4px; }
.profile-actions { display: flex; gap: 10px; margin: 20px 16px; }
.action-btn { flex: 1; background: var(--bg-panel); border: none; border-radius: 16px; padding: 14px 0; color: #fff; font-size: 13px; font-weight: 500; display: flex; flex-direction: column; align-items: center; gap: 8px; cursor: pointer; }
.action-btn span:first-child { font-size: 22px; }

.settings-list { padding: 16px; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; padding-bottom: 100px; }
.settings-group { background: var(--bg-panel); border-radius: 16px; overflow: hidden; }
.settings-item { display: flex; align-items: center; padding: 14px 16px; gap: 16px; border-bottom: 1px solid var(--border); cursor: pointer; }
.settings-item:last-child { border-bottom: none; }
.settings-icon { width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 16px; color: #fff; }
.settings-text { flex: 1; font-size: 16px; font-weight: 500; }
.settings-value { color: var(--text-muted); font-size: 15px; }
::-webkit-scrollbar { display: none; }
</style>
</head>
<body>

<!-- ЭКРАН АВТОРИЗАЦИИ -->
<div id="screen-auth" class="screen active">
  <div class="auth-card">
    <h1>Missgram</h1>
    <p>Войди, чтобы начать общение</p>
    <input class="auth-input" id="auth-user" placeholder="username">
    <input class="auth-input" id="auth-pass" type="password" placeholder="пароль">
    <button class="auth-btn" onclick="doAuth(false)">Войти</button>
    <a class="auth-toggle" onclick="doAuth(true)">Нет аккаунта? Зарегистрироваться</a>
  </div>
</div>

<!-- ЭКРАН 1: СПИСОК ЧАТОВ -->
<div id="screen-chats" class="screen">
  <div class="top-header">
    <div style="display:flex;align-items:center;">
      <img class="nav-avatar" id="top-avatar" src="" style="width:40px;height:40px;border:2px solid var(--accent);">
      <div class="header-title" id="top-name">Missgram</div>
    </div>
    <button class="header-btn" onclick="logout()">⎋</button>
  </div>

  <div class="search-container">
    <div class="search-bar">
      <span>🔍</span>
      <input id="search-input" placeholder="Search Chats" oninput="filterChats()">
    </div>
  </div>

  <div class="chat-list" id="chat-list"></div>
  <div class="fab" onclick="createChannel()">+</div>
</div>

<!-- ЭКРАН 2: ЧАТ -->
<div id="screen-chat" class="screen">
  <div class="chat-header">
    <button class="back-btn" onclick="showScreen('screen-chats')">←</button>
    <div class="chat-header-info">
      <div class="chat-header-name" id="chat-title">Чат</div>
      <div class="chat-header-status" id="chat-status">в сети</div>
    </div>
  </div>

  <div id="messages"></div>

  <div id="composer">
    <button class="composer-btn">📎</button>
    <input id="msg-input" placeholder="Message" onkeydown="if(event.key==='Enter') sendMessage()">
    <button class="composer-btn mic" onclick="sendMessage()">➤</button>
  </div>
</div>

<!-- ЭКРАН 3: ПРОФИЛЬ / НАСТРОЙКИ -->
<div id="screen-settings" class="screen">
  <div class="profile-top">
    <button class="header-btn" style="border-radius:12px;background:var(--bg-panel)">⛶</button>
    <div style="display:flex;gap:12px;">
      <button class="header-btn" style="border-radius:20px;background:var(--bg-panel)">⋮</button>
    </div>
  </div>

  <div style="overflow-y:auto; padding-bottom:100px;">
    <div class="profile-avatar-wrap">
      <img class="profile-avatar" id="profile-avatar" src="">
      <div class="profile-name" id="profile-name">username</div>
      <div class="profile-status" id="profile-username">@username</div>
    </div>

    <div class="profile-actions">
      <button class="action-btn"><span>🪙</span><span id="profile-stars">0 ⭐</span></button>
      <button class="action-btn"><span>💎</span><span id="profile-gram">0 TON</span></button>
      <button class="action-btn" onclick="logout()"><span>🚪</span><span>Выйти</span></button>
    </div>

    <div class="settings-list">
      <div class="settings-group">
        <div class="settings-item" onclick="alert('В разработке')">
          <div class="settings-icon" style="background:#0a84ff;">👤</div>
          <div class="settings-text">Аккаунт</div>
        </div>
        <div class="settings-item" onclick="alert('В разработке')">
          <div class="settings-icon" style="background:#ff9500;">💬</div>
          <div class="settings-text">Настройки чатов</div>
        </div>
        <div class="settings-item" onclick="alert('В разработке')">
          <div class="settings-icon" style="background:#32d74b;">🔑</div>
          <div class="settings-text">Приватность</div>
        </div>
        <div class="settings-item" onclick="alert('В разработке')">
          <div class="settings-icon" style="background:#ff3b30;">🔔</div>
          <div class="settings-text">Уведомления</div>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- НИЖНЯЯ НАВИГАЦИЯ -->
<div class="bottom-nav-container">
  <div class="bottom-nav">
    <div class="nav-item active" id="nav-chats" onclick="showScreen('screen-chats', this)">
      <div class="nav-icon-bg">💬<span class="nav-badge" id="nav-badge" style="display:none">0</span></div>
      <span>Chats</span>
    </div>
    <div class="nav-item" onclick="alert('Контакты в разработке')">
      <div class="nav-icon-bg">👤</div>
      <span>Contacts</span>
    </div>
    <div class="nav-item" id="nav-settings" onclick="showScreen('screen-settings', this); loadProfile()">
      <div class="nav-icon-bg">⚙️</div>
      <span>Settings</span>
    </div>
    <div class="nav-item" onclick="showScreen('screen-settings', document.getElementById('nav-settings')); loadProfile()">
      <img class="nav-avatar" id="nav-avatar" src="">
      <span>Profile</span>
    </div>
  </div>
</div>

<script>
let token = localStorage.getItem('token');
let me = null;
let currentChat = null;
let ws = null;
let allChats = [];
const userNames = new Map();

const DEFAULT_AVATAR = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect fill="#2c2c2e" width="40" height="40"/><circle cx="20" cy="15" r="7" fill="#0a84ff"/><path fill="#0a84ff" d="M6 36c0-7.7 6.3-14 14-14s14 6.3 14 14z"/></svg>');

async function api(path, opts={}) {
  opts.headers = {...(opts.headers||{}), 'Authorization':'Bearer ' + token};
  const r = await fetch(path, opts);
  if (!r.ok) { if(r.status===401){ logout(); } throw new Error(await r.text()); }
  return r.json();
}

function safeUrl(u) { return (u && u.startsWith('/static/uploads/')) ? u : DEFAULT_AVATAR; }
function escape(s) { return String(s||'').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }

// Авторизация
async function doAuth(isRegister) {
  const u = document.getElementById('auth-user').value.trim();
  const p = document.getElementById('auth-pass').value;
  if(!u || !p) return alert('Заполни все поля');
  try {
    if(isRegister) {
      await fetch('/api/register', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({username:u, password:p})});
    }
    const r = await fetch('/api/login', {method:'POST', headers:{'Content-Type':'application/x-www-form-urlencoded'}, body: new URLSearchParams({username:u, password:p})});
    if(!r.ok) throw new Error('Неверный логин или пароль');
    const data = await r.json();
    token = data.access_token;
    localStorage.setItem('token', token);
    init();
  } catch(e) { alert(e.message); }
}

function logout() {
  localStorage.removeItem('token');
  location.reload();
}

// Смена экранов
function showScreen(screenId, navElement) {
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
  document.getElementById(screenId).classList.add('active');
  
  if (navElement) {
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    navElement.classList.add('active');
  }
}

// Загрузка данных
async function init() {
  if(!token) { showScreen('screen-auth'); return; }
  try {
    me = await api('/api/me');
    userNames.set(me.id, me.username);
    document.getElementById('top-avatar').src = safeUrl(me.avatar_thumb_url);
    document.getElementById('nav-avatar').src = safeUrl(me.avatar_thumb_url);
    document.getElementById('profile-avatar').src = safeUrl(me.avatar_thumb_url);
    
    await loadChats();
    showScreen('screen-chats', document.getElementById('nav-chats'));
  } catch(e) { showScreen('screen-auth'); }
}

async function loadChats() {
  allChats = await api('/api/chats');
  renderChatList(allChats);
  if(allChats.length > 0) {
    document.getElementById('nav-badge').style.display = 'block';
    document.getElementById('nav-badge').textContent = allChats.length;
  }
}

function renderChatList(chats) {
  const el = document.getElementById('chat-list');
  el.innerHTML = '';
  chats.forEach(c => {
    const d = document.createElement('div');
    d.className = 'chat-item';
    let icon = c.is_channel ? '📢' : (c.is_group ? '👥' : '💬');
    d.innerHTML = `
      <div class="chat-avatar">${icon}</div>
      <div class="chat-content">
        <div class="chat-row-top">
          <div class="chat-name">${escape(c.title || 'Личный чат')}</div>
          <div class="chat-time">сейчас</div>
        </div>
        <div class="chat-row-top">
          <div class="chat-preview">Нажмите, чтобы открыть</div>
        </div>
      </div>
    `;
    d.onclick = () => openChat(c.id, c.title);
    el.appendChild(d);
  });
}

function filterChats() {
  const q = document.getElementById('search-input').value.toLowerCase();
  renderChatList(allChats.filter(c => (c.title||'').toLowerCase().includes(q)));
}

async function loadProfile() {
  if(!me) return;
  document.getElementById('profile-name').textContent = me.username;
  document.getElementById('profile-username').textContent = '@' + me.username;
  document.getElementById('profile-stars').textContent = (me.stars_balance || 0) + ' ⭐';
  document.getElementById('profile-gram').textContent = (me.gram_balance || 0).toFixed(2) + ' TON';
}

// ================= ЧАТ =================
async function openChat(chatId, title) {
  currentChat = chatId;
  document.getElementById('chat-title').textContent = title || 'Чат';
  showScreen('screen-chat');
  
  const msgBox = document.getElementById('messages');
  msgBox.innerHTML = ''; 

  const msgs = await api(`/api/chats/${chatId}/messages`);
  msgs.forEach(m => addMessage(m));

  if (ws) ws.close();
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  ws = new WebSocket(`${proto}://${location.host}/ws/${chatId}?token=${token}`);
  ws.onmessage = (e) => {
    const d = JSON.parse(e.data);
    if (d.type === 'message') addMessage(d);
  };
}

function addMessage(m) {
  if (document.getElementById('m-'+m.id)) return;
  const box = document.getElementById('messages');
  const el = document.createElement('div');
  el.className = 'msg ' + (m.sender_id === me.id ? 'mine' : '');
  el.id = 'm-'+m.id;
  
  let html = '';
  if (m.text) html += `<div>${escape(m.text)}</div>`;
  if (m.media_url) html += `<img src="${safeUrl(m.media_url)}" style="max-width:100%;border-radius:8px;margin-top:4px;">`;
  
  const time = new Date(m.created_at).toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'});
  html += `<span class="time">${time} ${m.sender_id === me.id ? '✓✓' : ''}</span>`;
  
  el.innerHTML = html;
  box.appendChild(el);
  box.scrollTop = box.scrollHeight;
}

async function sendMessage() {
  const inp = document.getElementById('msg-input');
  const text = inp.value.trim();
  if (!text) return;
  inp.value = '';
  await api(`/api/chats/${currentChat}/messages`, {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({text})
  });
}

async function createChannel() {
  const title = prompt('Название канала:');
  if (!title) return;
  await api('/api/channels', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title})});
  loadChats();
}

if (token) init();
</script>
</body>
</html>
