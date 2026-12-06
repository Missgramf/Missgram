<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Missgram</title>
<meta name="description" content="Missgram — мессенджер с каналами, NFT и Premium">
<meta name="theme-color" content="#5b8def">
<link rel="manifest" href="/static/manifest.webmanifest">
<style>
:root{
  --bg:#0f1420;--bg-grad:radial-gradient(1200px 800px at 20% 0%,#182238 0%,#0f1420 60%);
  --panel:#1a2130;--panel-2:#202a3d;--hover:#26324a;--active:#2f3f5c;
  --accent:#5b8def;--accent-2:#6a9bff;--accent-soft:rgba(91,141,239,.15);
  --text:#e8ecf4;--text-dim:#8b96ad;--border:rgba(255,255,255,.06);
  --shadow:0 8px 32px rgba(0,0,0,.35);--radius:14px;
}
[data-theme="light"]{
  --bg:#f5f7fb;--bg-grad:radial-gradient(1200px 800px at 20% 0%,#e8edf8 0%,#f5f7fb 60%);
  --panel:#fff;--panel-2:#eef1f8;--hover:#e8ecf4;--active:#dde3f0;
  --text:#1a1f2e;--text-dim:#6b7280;--border:rgba(0,0,0,.08);
  --accent:#4f7fe8;--accent-2:#3a6bd6;--accent-soft:rgba(79,127,232,.12);
  --shadow:0 8px 32px rgba(0,0,0,.1);
}
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;
  background:var(--bg-grad);color:var(--text);display:grid;
  grid-template-columns:300px 1fr;overflow:hidden;font-size:15px;line-height:1.5}
::-webkit-scrollbar{width:8px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:rgba(255,255,255,.08);border-radius:8px}
::-webkit-scrollbar-thumb:hover{background:rgba(255,255,255,.16)}

/* SIDEBAR */
aside{background:var(--panel);border-right:1px solid var(--border);
  overflow-y:auto;padding-bottom:16px;backdrop-filter:blur(20px)}
#me-btn{display:flex;align-items:center;gap:10px;padding:12px 16px;
  cursor:pointer;border-bottom:1px solid var(--border);transition:background .15s}
#me-btn:hover{background:var(--hover)}
#me-btn .name{font-size:14px;font-weight:600;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}
aside h3{margin:20px 20px 8px;font-size:11px;font-weight:600;letter-spacing:.08em;
  color:var(--text-dim);text-transform:uppercase}
.chat-section-header{display:flex;align-items:center;justify-content:space-between;
  padding-right:12px}
.chat-section-header h3{margin:20px 20px 8px}
.chat-section-header button{padding:4px 10px;border-radius:8px;
  border:1px solid var(--border);background:var(--panel-2);color:var(--text);
  cursor:pointer;font-size:12px;transition:background .15s}
.chat-section-header button:hover{background:var(--hover)}
.user-item{display:flex;align-items:center;gap:10px;padding:10px 16px;
  cursor:pointer;transition:background .15s;border-left:3px solid transparent}
.user-item:hover{background:var(--hover)}
.user-item.active{background:var(--active);border-left-color:var(--accent)}
.user-item .name{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:14px}
.user-item .name .sub{font-size:11px;color:var(--text-dim);font-weight:400}

/* MAIN */
main{display:flex;flex-direction:column;background:var(--bg);position:relative;
  overflow:hidden;min-width:0}
#header{display:flex;align-items:center;gap:12px;padding:16px 24px;
  background:var(--panel);border-bottom:1px solid var(--border);
  font-weight:600;font-size:15px;backdrop-filter:blur(20px)}
#header .title-wrap{flex:1;min-width:0}
#header .title-wrap>div:first-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#header .chat-sub{font-size:12px;color:var(--text-dim);font-weight:400;margin-top:2px}
#header button{background:transparent;border:1px solid var(--border);color:var(--text);
  border-radius:10px;cursor:pointer;transition:background .15s;flex-shrink:0}
#header button:hover{background:var(--hover)}
#bell-btn,#search-btn,#theme-toggle{width:36px;height:36px;font-size:16px;
  display:flex;align-items:center;justify-content:center;position:relative}
#bell-badge{position:absolute;top:-4px;right:-4px;min-width:18px;height:18px;
  padding:0 5px;background:#ff5858;color:#fff;border-radius:10px;
  font-size:10px;font-weight:700;display:none;align-items:center;
  justify-content:center;box-shadow:0 2px 6px rgba(255,88,88,.5)}
#bell-badge.show{display:flex}
#channel-settings-btn{margin-left:auto;padding:4px 10px;font-size:12px;display:none}
#channel-settings-btn.show{display:inline-block}
#menu-btn{display:none!important}

#search-bar{display:none;padding:10px 16px;background:var(--panel);
  border-bottom:1px solid var(--border)}
#search-bar.show{display:flex;gap:8px;align-items:center}
#search-bar input{flex:1;padding:10px 14px;border-radius:10px;
  border:1px solid var(--border);background:var(--bg);color:var(--text);
  font-size:14px;outline:none}
#search-results{display:none;max-height:40vh;overflow-y:auto;
  background:var(--panel);border-bottom:1px solid var(--border)}
#search-results.show{display:block}
.search-result{padding:10px 16px;border-bottom:1px solid var(--border);cursor:pointer}
.search-result:hover{background:var(--hover)}
.search-result .meta{font-size:11px;color:var(--text-dim);margin-bottom:2px}

#pinned-banner{display:none;padding:8px 16px;background:var(--panel-2);
  border-bottom:1px solid var(--border);font-size:13px;cursor:pointer}
#pinned-banner.show{display:block}
#typing-bar{padding:0 24px;font-size:12px;color:var(--accent-2);height:22px;
  background:var(--panel);display:flex;align-items:center;gap:6px;transition:opacity .2s}
.dots{display:inline-flex;gap:3px}
.dots span{width:4px;height:4px;border-radius:50%;background:var(--accent-2);
  animation:bounce 1.2s infinite}
.dots span:nth-child(2){animation-delay:.15s}
.dots span:nth-child(3){animation-delay:.3s}
@keyframes bounce{0%,60%,100%{transform:translateY(0);opacity:.5}30%{transform:translateY(-4px);opacity:1}}
@keyframes spin{to{transform:rotate(360deg)}}

#messages{flex:1;overflow-y:auto;padding:20px 24px;display:flex;flex-direction:column;gap:10px}
.msg{max-width:70%;padding:10px 14px;border-radius:var(--radius);background:var(--panel-2);
  position:relative;animation:msgIn .25s ease-out;box-shadow:0 2px 8px rgba(0,0,0,.15)}
.msg.mine{align-self:flex-end;background:linear-gradient(135deg,#4f7fe8,#6a9bff);
  box-shadow:0 4px 14px rgba(91,141,239,.25)}
@keyframes msgIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.msg .meta{font-size:11px;opacity:.55;margin-bottom:3px;font-weight:500;
  display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.msg .text{word-wrap:break-word;white-space:pre-wrap}
.msg .edited-mark{font-size:10px;opacity:.6;margin-left:4px}
.msg .read-mark{font-size:11px;margin-left:6px;color:#a0ffd0}
.msg img.media{max-width:100%;max-height:320px;border-radius:10px;
  display:block;margin-top:8px;cursor:zoom-in;transition:transform .2s,opacity .3s;opacity:0}
.msg img.media.loaded{opacity:1}
.msg img.media:hover{transform:scale(1.015)}
.reply-quote{font-size:12px;color:var(--accent-2);border-left:2px solid var(--accent);
  padding-left:8px;margin-bottom:4px;cursor:pointer}
.msg .reactions{display:flex;gap:4px;margin-top:8px;flex-wrap:wrap}
.reaction{background:rgba(0,0,0,.25);padding:3px 9px;border-radius:12px;
  font-size:13px;cursor:pointer;user-select:none;border:1px solid transparent;
  transition:all .15s}
.reaction:hover{background:rgba(0,0,0,.4);transform:scale(1.05)}
.reaction.mine{border-color:rgba(255,255,255,.4);background:rgba(255,255,255,.15)}
.msg .msg-action{position:absolute;top:4px;right:4px;background:var(--panel);
  border:none;border-radius:6px;cursor:pointer;opacity:0;transition:opacity .15s;
  font-size:14px;padding:4px;z-index:2}
.msg:hover .msg-action{opacity:1}
.msg .msg-action.react{right:4px;top:auto;bottom:-30px;width:26px;height:26px;
  border-radius:50%;border:1px solid var(--border);color:var(--text-dim);
  background:var(--panel-2);font-size:16px;display:flex;align-items:center;
  justify-content:center}
.msg .msg-action.react:hover{color:var(--text);background:var(--hover)}
.msg .msg-actions-row{position:absolute;top:4px;right:4px;display:flex;gap:2px;
  opacity:0;transition:opacity .15s}
.msg:hover .msg-actions-row{opacity:1}
.msg .msg-actions-row button{background:var(--panel);border:none;border-radius:6px;
  cursor:pointer;font-size:13px;padding:3px 5px}

/* badges */
.verified{display:inline-flex;align-items:center;justify-content:center;
  width:15px;height:15px;border-radius:50%;font-size:10px;font-weight:900;
  color:#fff;vertical-align:middle;margin-left:4px;line-height:1;
  transform:translateY(-1px);position:relative}
.verified.hold{background:linear-gradient(135deg,#8b96ad,#aab4c9)}
.verified.major{background:linear-gradient(135deg,#f0c040,#ffd966);
  box-shadow:0 1px 6px rgba(240,192,64,.5)}
.verified.telegram{background:linear-gradient(135deg,#229ED9,#1a7fb3);
  box-shadow:0 1px 6px rgba(34,158,217,.5)}
.verified.creator{background:linear-gradient(135deg,#229ED9,#ffd966);
  box-shadow:0 1px 8px rgba(255,217,102,.6)}
.verified.creator::after{content:"👑";position:absolute;top:-6px;right:-6px;font-size:9px}
.verified.chat{border-radius:4px;transform:rotate(45deg) translateY(-1px)}
.verified.chat span{transform:rotate(-45deg)}
.premium-badge{display:inline-flex;align-items:center;justify-content:center;
  padding:1px 7px;border-radius:8px;font-size:10px;font-weight:700;
  letter-spacing:.03em;background:linear-gradient(135deg,#ffd966,#f0a020);
  color:#4a2e00;margin-left:6px;box-shadow:0 1px 4px rgba(240,160,32,.4);
  vertical-align:middle;line-height:1.4}
.premium-badge::before{content:"⭐";margin-right:3px;font-size:9px}
.emoji-status{margin-left:6px;font-size:14px;vertical-align:middle}
.scam-badge{display:inline-flex;align-items:center;justify-content:center;
  padding:1px 7px;border-radius:6px;font-size:10px;font-weight:800;
  letter-spacing:.05em;background:linear-gradient(135deg,#ff4d4d,#cc0000);
  color:#fff;margin-left:6px;vertical-align:middle;
  box-shadow:0 2px 6px rgba(255,77,77,.4);text-transform:uppercase;line-height:1.4}
.scam-badge::before{content:"🚩";margin-right:3px;font-size:9px}
.worn-nft{display:inline-flex;align-items:center;justify-content:center;
  width:18px;height:18px;border-radius:5px;background:rgba(167,139,250,.2);
  border:1px solid rgba(167,139,250,.4);margin-left:5px;vertical-align:middle;
  overflow:hidden}
.worn-nft img{width:100%;height:100%;object-fit:cover}
.name-ocean{background:linear-gradient(135deg,#4facfe,#00f2fe);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;font-weight:600}
.name-sunset{background:linear-gradient(135deg,#fa709a,#fee140);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;font-weight:600}
.name-forest{background:linear-gradient(135deg,#43e97b,#38f9d7);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;font-weight:600}
.name-neon{background:linear-gradient(135deg,#f857a6,#ff5858);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;font-weight:600}
.name-candy{background:linear-gradient(135deg,#a18cd1,#fbc2eb);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;font-weight:600}
.name-gold{background:linear-gradient(135deg,#f7971e,#ffd200);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;font-weight:600}

/* avatars */
.avatar{width:32px;height:32px;border-radius:50%;object-fit:cover;
  background:var(--panel-2);flex-shrink:0;border:1px solid var(--border)}
.avatar.sm{width:22px;height:22px}
.avatar.lg{width:96px;height:96px}
.avatar-wrap{position:relative;display:inline-block;flex-shrink:0}
.avatar-wrap.premium::before{content:"";position:absolute;inset:-3px;border-radius:50%;
  background:conic-gradient(from 0deg,#ffd966,#f0a020,#ffd966,#f0a020,#ffd966);
  animation:spin 4s linear infinite;z-index:-1}
.online-dot{position:absolute;bottom:0;right:0;width:10px;height:10px;
  border-radius:50%;background:#6ee7a7;border:2px solid var(--panel)}

/* composer */
#reply-indicator{display:none;padding:8px 16px;background:var(--panel-2);
  border-top:1px solid var(--border);font-size:13px;align-items:center;
  justify-content:space-between}
#reply-indicator.show{display:flex}
#reply-indicator button{background:none;border:none;color:var(--text-dim);
  cursor:pointer;font-size:16px}
#composer{display:flex;gap:10px;padding:14px 20px;background:var(--panel);
  border-top:1px solid var(--border);align-items:center}
#composer input[type=text]{flex:1;padding:12px 16px;border-radius:12px;
  border:1px solid var(--border);background:var(--bg);color:var(--text);
  font-size:15px;outline:none;transition:border-color .15s,box-shadow .15s;min-width:0}
#composer input[type=text]:focus{border-color:var(--accent);
  box-shadow:0 0 0 3px var(--accent-soft)}
#composer label.attach{cursor:pointer;font-size:22px;padding:6px;
  border-radius:10px;transition:background .15s}
#composer label.attach:hover{background:var(--hover)}
#composer input[type=file]{display:none}
#composer button{padding:12px 22px;border:none;border-radius:12px;
  background:var(--accent);color:#fff;font-weight:600;cursor:pointer;
  transition:background .15s,transform .1s}
#composer button:hover{background:var(--accent-2)}
#composer button:active{transform:scale(.97)}
#voice-btn{background:transparent;border:1px solid var(--border);color:var(--text);
  width:42px;height:42px;border-radius:50%;cursor:pointer;font-size:18px;
  display:flex;align-items:center;justify-content:center;transition:all .15s}
#voice-btn:hover{background:var(--hover)}
#voice-btn.recording{background:rgba(255,77,77,.2);border-color:#ff4d4d;
  color:#ff4d4d;animation:pulse 1s infinite}
@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.05)}}

#emoji-panel{display:none;position:absolute;bottom:70px;right:20px;
  width:320px;max-height:280px;overflow-y:auto;background:var(--panel);
  border:1px solid var(--border);border-radius:14px;padding:10px;
  grid-template-columns:repeat(7,1fr);gap:4px;z-index:30;box-shadow:var(--shadow)}
#emoji-panel.show{display:grid}

#upload-preview{display:none;padding:10px 20px;background:var(--panel);
  border-top:1px solid var(--border);align-items:center;gap:14px;animation:msgIn .2s}
#upload-preview.show{display:flex}
#upload-preview img{height:56px;border-radius:8px;border:1px solid var(--border)}
#upload-preview button{padding:6px 12px;background:rgba(255,80,80,.15);
  border:1px solid rgba(255,80,80,.3);color:#ff8a8a;border-radius:8px;
  cursor:pointer;font-size:13px}

/* auth */
#auth{position:fixed;inset:0;display:flex;align-items:center;
  justify-content:center;background:var(--bg-grad);z-index:100;
  transition:opacity .4s ease,visibility .4s}
#auth.hidden{opacity:0;visibility:hidden}
.auth-card{width:360px;padding:36px 32px;background:var(--panel);
  border-radius:22px;box-shadow:var(--shadow);border:1px solid var(--border);
  animation:cardIn .5s cubic-bezier(.16,1,.3,1)}
@keyframes cardIn{from{opacity:0;transform:translateY(20px) scale(.97)}to{opacity:1;transform:translateY(0) scale(1)}}
.auth-card h2{margin:0 0 6px;font-size:24px;font-weight:700;
  background:linear-gradient(135deg,#fff,#b0c4ff);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
  background-clip:text}
[data-theme="light"] .auth-card h2{background:linear-gradient(135deg,#1a1f2e,#4f7fe8);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text}
.auth-card .subtitle{color:var(--text-dim);font-size:13px;margin-bottom:24px}
.auth-field{position:relative;margin-bottom:12px}
.auth-field input{width:100%;padding:13px 16px;border-radius:12px;
  border:1px solid var(--border);background:var(--bg);color:var(--text);
  font-size:15px;outline:none;transition:border-color .15s,box-shadow .15s}
.auth-field input:focus{border-color:var(--accent);
  box-shadow:0 0 0 3px var(--accent-soft)}
.auth-field input::placeholder{color:var(--text-dim)}
.auth-btn{width:100%;padding:13px;border:none;border-radius:12px;
  background:linear-gradient(135deg,#4f7fe8,#6a9bff);color:#fff;font-size:15px;
  font-weight:600;cursor:pointer;margin-top:8px;transition:transform .1s,
  box-shadow .2s,opacity .2s;position:relative;display:flex;align-items:center;
  justify-content:center;gap:8px;min-height:46px}
.auth-btn:hover:not(:disabled){box-shadow:0 6px 20px rgba(91,141,239,.35);
  transform:translateY(-1px)}
.auth-btn:disabled{opacity:.7;cursor:default}
.spinner{width:16px;height:16px;border:2px solid rgba(255,255,255,.3);
  border-top-color:#fff;border-radius:50%;animation:spin .7s linear infinite}
.auth-toggle{display:block;text-align:center;margin-top:16px;color:var(--accent-2);
  font-size:13px;cursor:pointer;transition:opacity .15s;user-select:none}
.auth-toggle:hover{opacity:.8}
.auth-error{color:#ff8a8a;font-size:13px;margin-top:10px;min-height:18px;
  opacity:0;transition:opacity .2s}
.auth-error.show{opacity:1}

/* lightbox */
#lightbox{position:fixed;inset:0;background:rgba(8,10,18,.92);
  backdrop-filter:blur(8px);display:none;align-items:center;
  justify-content:center;z-index:50;cursor:zoom-out;animation:fadeIn .2s}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
#lightbox img{max-width:92vw;max-height:92vh;border-radius:12px;
  box-shadow:0 20px 60px rgba(0,0,0,.6);animation:cardIn .3s cubic-bezier(.16,1,.3,1)}

/* modals */
.modal-backdrop{position:fixed;inset:0;background:rgba(8,10,18,.75);
  backdrop-filter:blur(6px);display:none;align-items:center;
  justify-content:center;z-index:60;animation:fadeIn .2s;padding:12px}
.modal-backdrop.show{display:flex}
.modal{width:420px;max-width:100%;background:var(--panel);border-radius:20px;
  padding:28px;border:1px solid var(--border);box-shadow:var(--shadow);
  animation:cardIn .3s cubic-bezier(.16,1,.3,1);max-height:90vh;overflow-y:auto}
.modal h3{margin:0 0 16px;font-size:20px}
.profile-header{display:flex;gap:16px;align-items:center;margin-bottom:20px}
.profile-header .info{flex:1;min-width:0}
.profile-header .name-line{font-size:18px;font-weight:600;display:flex;
  align-items:center;gap:4px;flex-wrap:wrap}
.profile-header .username{color:var(--text-dim);font-size:13px;margin-top:2px}
.profile-header .bio{color:var(--text-dim);font-size:14px;margin-top:10px;white-space:pre-wrap}
.profile-avatar-edit{position:relative;cursor:pointer}
.profile-avatar-edit:hover::after{content:"✎";position:absolute;inset:0;
  background:rgba(0,0,0,.5);border-radius:50%;display:flex;align-items:center;
  justify-content:center;font-size:24px;color:#fff}
.profile-field{margin-bottom:12px}
.profile-field label{display:block;font-size:12px;color:var(--text-dim);
  margin-bottom:6px;text-transform:uppercase;letter-spacing:.05em}
.profile-field input,.profile-field textarea,.profile-field select{width:100%;
  padding:10px 14px;border-radius:10px;border:1px solid var(--border);
  background:var(--bg);color:var(--text);font-size:14px;font-family:inherit;
  outline:none;transition:border-color .15s,box-shadow .15s;resize:vertical}
.profile-field input:focus,.profile-field textarea:focus,.profile-field select:focus{
  border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-soft)}
.modal-actions{display:flex;gap:10px;justify-content:flex-end;margin-top:20px}
.modal-actions button{padding:10px 18px;border-radius:10px;border:none;
  cursor:pointer;font-size:14px;font-weight:600;transition:all .15s}
.modal-actions .btn-primary{background:var(--accent);color:#fff}
.modal-actions .btn-primary:hover{background:var(--accent-2)}
.modal-actions .btn-primary:disabled{opacity:.6;cursor:default}
.modal-actions .btn-secondary{background:var(--panel-2);color:var(--text)}
.modal-actions .btn-secondary:hover{background:var(--hover)}

/* nft / market */
.my-nft-card,.market-card{display:flex;align-items:center;gap:12px;padding:12px;
  border-radius:12px;background:var(--panel-2);margin-bottom:8px;
  border:1px solid var(--border)}
.my-nft-card.worn{border-color:#a78bfa;box-shadow:0 0 0 2px rgba(167,139,250,.3)}
.my-nft-card img,.market-card img{width:56px;height:56px;object-fit:cover;
  border-radius:8px;flex-shrink:0}
.my-nft-card .info,.market-card .info{flex:1;min-width:0}
.my-nft-card .name,.market-card .name{font-weight:600;font-size:14px}
.my-nft-card .meta,.market-card .meta{font-size:12px;color:var(--text-dim);margin-top:2px}
.market-card .price{color:#ffd966;font-size:14px;font-weight:600}
.market-card button,.my-nft-card .actions button{padding:6px 12px;border-radius:7px;
  border:1px solid var(--border);background:var(--panel);color:var(--text);
  cursor:pointer;font-size:12px;white-space:nowrap;transition:all .15s}
.my-nft-card .actions{display:flex;flex-direction:column;gap:4px}
.my-nft-card .actions button.wear{color:#a78bfa;border-color:rgba(167,139,250,.3)}
.my-nft-card .actions button.sale{color:#ffd966;border-color:rgba(255,217,102,.3)}
.my-nft-card .actions button.transfer{color:#6ee7a7;border-color:rgba(110,231,167,.3)}
.market-card button:hover:not(:disabled){background:var(--hover)}
.market-card button:disabled{background:var(--panel-2);color:var(--text-dim);cursor:default}
.market-card>div:last-child{text-align:right}

/* nft grid picker */
.nft-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));
  gap:10px;max-height:40vh;overflow-y:auto;padding:4px}
.nft-card{background:var(--panel-2);border-radius:12px;padding:10px;
  border:2px solid transparent;cursor:pointer;transition:all .15s;text-align:center}
.nft-card:hover{border-color:var(--accent);transform:translateY(-2px)}
.nft-card.selected{border-color:var(--accent);background:var(--accent-soft)}
.nft-card img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;margin-bottom:6px}
.nft-card .nft-name{font-size:12px;font-weight:600}
.nft-card .nft-price{font-size:11px;color:#ffd966;margin-top:2px}

/* toast */
#toast-container{position:fixed;top:20px;right:20px;z-index:200;
  display:flex;flex-direction:column;gap:10px;pointer-events:none;max-width:340px}
.toast{background:var(--panel);border:1px solid var(--border);border-radius:14px;
  padding:14px 18px;box-shadow:0 8px 32px rgba(0,0,0,.4);max-width:100%;
  pointer-events:auto;animation:toastIn .3s cubic-bezier(.16,1,.3,1);cursor:pointer}
.toast.nft{border-left:3px solid #a78bfa}
.toast.stars{border-left:3px solid #ffd966}
.toast.premium{border-left:3px solid #ffb347}
.toast .t-title{font-weight:600;font-size:14px;margin-bottom:4px}
.toast .t-body{font-size:13px;color:var(--text-dim)}
@keyframes toastIn{from{opacity:0;transform:translateX(40px)}to{opacity:1;transform:translateX(0)}}
.toast.hide{animation:toastOut .3s forwards}
@keyframes toastOut{to{opacity:0;transform:translateX(40px)}}

/* notifications */
.notif-item{display:flex;gap:12px;padding:12px 14px;border-bottom:1px solid var(--border);
  transition:background .15s;cursor:pointer}
.notif-item:hover{background:var(--hover)}
.notif-item.unread{background:rgba(91,141,239,.06)}
.notif-item .icon{width:36px;height:36px;border-radius:10px;display:flex;
  align-items:center;justify-content:center;font-size:18px;flex-shrink:0;
  background:var(--panel-2)}
.notif-item .content{flex:1;min-width:0}
.notif-item .title{font-weight:600;font-size:13px}
.notif-item .body{font-size:12px;color:var(--text-dim);margin-top:2px}
.notif-item .time{font-size:11px;color:var(--text-dim);margin-top:4px}
.notif-item .unread-dot{width:8px;height:8px;border-radius:50%;
  background:var(--accent);margin-top:6px;flex-shrink:0}

/* transactions */
.tx-row{display:flex;align-items:center;gap:12px;padding:12px 0;
  border-bottom:1px solid var(--border)}
.tx-row:last-child{border-bottom:none}
.tx-icon{width:40px;height:40px;border-radius:10px;display:flex;align-items:center;
  justify-content:center;font-size:18px;flex-shrink:0}
.tx-icon.plus{background:rgba(110,231,167,.15);color:#6ee7a7}
.tx-icon.minus{background:rgba(255,107,107,.15);color:#ff8a8a}
.tx-info{flex:1;min-width:0}
.tx-title{font-size:14px;font-weight:500}
.tx-meta{font-size:12px;color:var(--text-dim);margin-top:2px}
.tx-amount{font-size:15px;font-weight:700;text-align:right}
.tx-amount.plus{color:#6ee7a7}
.tx-amount.minus{color:#ff8a8a}

/* reactions in modal */
.reaction-picker{display:flex;gap:8px;flex-wrap:wrap;padding:16px;
  background:var(--panel);border-radius:14px;border:1px solid var(--border);
  box-shadow:var(--shadow)}
.reaction-picker span{font-size:26px;cursor:pointer;padding:6px;border-radius:8px;
  transition:background .15s}
.reaction-picker span:hover{background:var(--hover)}

/* member/role */
.member-row{display:flex;align-items:center;gap:12px;padding:10px 0;
  border-bottom:1px solid var(--border)}
.member-row:last-child{border-bottom:none}
.member-row .name{flex:1;font-size:14px;min-width:0}
.member-row .role-badge{padding:2px 8px;border-radius:8px;font-size:11px;font-weight:600}
.member-row .role-badge.owner{background:rgba(240,192,64,.15);color:#ffd966}
.member-row .role-badge.admin{background:var(--accent-soft);color:var(--accent-2)}
.member-row .role-badge.subscriber{background:var(--panel-2);color:var(--text-dim)}
.member-row select{padding:4px 8px;border-radius:6px;border:1px solid var(--border);
  background:var(--panel-2);color:var(--text);font-size:12px}
.member-row button.kick{padding:4px 10px;border-radius:6px;
  border:1px solid rgba(255,107,107,.3);background:rgba(255,107,107,.15);
  color:#ff8a8a;cursor:pointer;font-size:12px}
.invite-row{display:flex;align-items:center;gap:8px;padding:10px 0;
  border-bottom:1px solid var(--border);font-size:13px}
.invite-row:last-child{border-bottom:none}
.invite-row code{flex:1;background:var(--bg);padding:4px 8px;border-radius:6px;
  font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.invite-row .status{font-size:11px;color:var(--text-dim)}
.invite-row .status.active{color:#6ee7a7}
.invite-row .status.inactive{color:#ff8a8a}
.invite-row button{padding:4px 10px;border-radius:6px;border:none;
  background:var(--panel-2);color:var(--text);cursor:pointer;font-size:12px}
.invite-row button:hover{background:var(--hover)}
.invite-row button.danger{background:rgba(255,107,107,.15);color:#ff8a8a}
.invite-create{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px}
.invite-create input{padding:8px;border-radius:8px;border:1px solid var(--border);
  background:var(--bg);color:var(--text);font-size:13px}
.invite-create button{grid-column:span 2;padding:10px;border-radius:8px;
  border:none;background:var(--accent);color:#fff;font-weight:600;cursor:pointer}

/* color/emoji grid */
.color-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:8px}
.color-grid>div{padding:8px;border-radius:8px;border:2px solid transparent;
  cursor:pointer;text-align:center;background:var(--bg)}
.emoji-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin-top:8px}
.emoji-grid>div{padding:8px;border-radius:8px;border:2px solid transparent;
  cursor:pointer;text-align:center;font-size:20px;background:var(--bg)}

/* donation */
.donation-item{display:flex;align-items:center;gap:12px;padding:14px;
  border-radius:12px;background:var(--panel-2);margin-bottom:8px;
  border:1px solid var(--border)}
.donation-item .icon{font-size:28px}
.donation-item .info{flex:1}
.donation-item .title{font-weight:600}
.donation-item .desc{font-size:12px;color:var(--text-dim);margin-top:2px}
.donation-item .price{color:#ffd966;font-size:13px;margin-top:4px}
.donation-item button{padding:8px 16px;border-radius:8px;border:none;
  background:var(--accent);color:#fff;font-weight:600;cursor:pointer;
  transition:all .15s;flex-shrink:0}
.donation-item button:disabled{background:var(--panel);color:var(--text-dim);
  cursor:default}

/* channel readonly / join */
#channel-readonly{display:none;padding:16px 20px;background:var(--panel);
  border-top:1px solid var(--border);color:var(--text-dim);font-size:14px;
  text-align:center}
#channel-readonly.show{display:block}
#join-bar{display:none;padding:20px;background:var(--panel);
  border-top:1px solid var(--border);text-align:center}
#join-bar.show{display:block}
#join-bar button{padding:12px 28px;border:none;border-radius:12px;
  background:var(--accent);color:#fff;font-size:15px;font-weight:600;
  cursor:pointer;transition:all .15s}
#join-bar button:hover{background:var(--accent-2);transform:translateY(-1px)}

/* invite banner */
#invite-banner{display:none;padding:20px;background:var(--panel);
  border-bottom:1px solid var(--border);text-align:center}
#invite-banner.show{display:block}
#invite-banner .invite-info{margin-bottom:12px}
#invite-banner .invite-info .title{font-size:18px;font-weight:600}
#invite-banner .invite-info .desc{font-size:13px;color:var(--text-dim);margin-top:4px}
#invite-banner button{padding:12px 28px;border:none;border-radius:12px;
  background:var(--accent);color:#fff;font-size:15px;font-weight:600;
  cursor:pointer;transition:all .15s}

/* channel search */
#channel-search-wrap{padding:8px 16px}
#channel-search{width:100%;padding:8px 12px;border-radius:10px;
  border:1px solid var(--border);background:var(--bg);color:var(--text);
  font-size:13px;outline:none}
#channel-search-results{padding:0 8px}

/* mobile */
@media (max-width:768px){
  body{grid-template-columns:1fr;height:100dvh}
  aside{position:fixed;top:0;left:0;bottom:0;width:82vw;max-width:320px;
    z-index:40;transform:translateX(-100%);
    transition:transform .3s cubic-bezier(.16,1,.3,1);
    box-shadow:4px 0 24px rgba(0,0,0,.4);
    padding-top:env(safe-area-inset-top);
    padding-bottom:env(safe-area-inset-bottom)}
  aside.open{transform:translateX(0)}
  #sidebar-overlay{display:none;position:fixed;inset:0;
    background:rgba(0,0,0,.5);z-index:35;backdrop-filter:blur(2px)}
  #sidebar-overlay.show{display:block}
  #menu-btn{display:inline-flex!important;align-items:center;
    justify-content:center;width:36px;height:36px;border-radius:10px;
    background:transparent;border:1px solid var(--border);color:var(--text);
    font-size:18px;cursor:pointer;margin-right:10px;flex-shrink:0}
  #header{padding:12px 16px;padding-top:calc(12px + env(safe-area-inset-top))}
  #messages{padding:12px 14px}
  .msg{max-width:88%}
  #composer{padding:10px 12px;
    padding-bottom:calc(10px + env(safe-area-inset-bottom));gap:8px}
  #composer input[type=text]{font-size:16px;padding:10px 14px}
  #composer button{width:42px;height:42px;padding:0;border-radius:50%;
    font-size:18px;display:flex;align-items:center;justify-content:center}
  #composer button .btn-label{display:none}
  #composer button::after{content:"→"}
  .modal{width:calc(100vw - 24px);max-width:480px;padding:22px;
    max-height:calc(100dvh - 40px)}
  .auth-card{width:calc(100vw - 32px);max-width:380px;padding:28px 22px}
  ::-webkit-scrollbar{width:4px}
}
#menu-btn{display:none}
</style>
</head>
<body>

<div id="auth">
  <div class="auth-card">
    <h2 id="auth-title">Добро пожаловать в Missgram</h2>
    <div class="subtitle" id="auth-subtitle">Войди, чтобы начать общение</div>
    <form id="auth-form">
      <div class="auth-field">
        <input name="username" placeholder="username" autocomplete="username" required
               pattern="[a-zA-Z0-9_]{3,32}" title="3–32 символа: латиница, цифры, подчёркивание">
      </div>
      <div class="auth-field">
        <input name="password" type="password" placeholder="пароль" autocomplete="current-password" required>
      </div>
      <button type="submit" class="auth-btn" id="auth-btn">
        <span id="auth-btn-text">Войти</span>
        <span class="spinner" id="auth-spinner" style="display:none"></span>
      </button>
      <div class="auth-error" id="auth-error"></div>
    </form>
    <a class="auth-toggle" id="toggle-mode">Нет аккаунта? Зарегистрироваться</a>
  </div>
</div>

<aside>
  <div id="me-btn">
    <img class="avatar" id="me-avatar" src="">
    <div class="name" id="me-name">—</div>
  </div>
  <div style="padding:8px 16px;font-size:13px;border-bottom:1px solid var(--border);display:flex;gap:12px">
    <span style="color:#ffd966">⭐ <b id="me-stars">0</b></span>
    <span style="color:#6ee7a7">💎 <b id="me-gram">0.00</b></span>
  </div>
  <div id="channel-search-wrap">
    <input id="channel-search" placeholder="Поиск каналов...">
  </div>
  <div id="channel-search-results"></div>
  <h3>Пользователи</h3><div id="users"></div>
  <div class="chat-section-header">
    <h3>Чаты</h3>
    <button onclick="createChannel()">+ канал</button>
  </div>
  <div id="chats"></div>
</aside>
<div id="sidebar-overlay" onclick="toggleSidebar(false)"></div>

<main>
  <div id="header">
    <button id="menu-btn" onclick="toggleSidebar(true)">☰</button>
    <div class="title-wrap">
      <div id="header-title">Выбери чат</div>
      <div class="chat-sub" id="header-sub"></div>
    </div>
    <button id="search-btn" onclick="toggleSearch()" title="Поиск">🔍</button>
    <button id="bell-btn" onclick="openNotifications()" title="Уведомления">🔔<span id="bell-badge"></span></button>
    <button id="theme-toggle" onclick="toggleTheme()" title="Тема">🌙</button>
    <button id="channel-settings-btn" onclick="openChannelSettings()">⚙ Настройки</button>
  </div>
  <div id="search-bar">
    <input id="search-input" placeholder="Поиск по сообщениям..." oninput="doSearch()">
  </div>
  <div id="search-results"></div>
  <div id="pinned-banner"></div>
  <div id="typing-bar"></div>
  <div id="invite-banner">
    <div class="invite-info">
      <div class="title" id="inv-title"></div>
      <div class="desc" id="inv-desc"></div>
    </div>
    <button onclick="acceptInvite()">Подписаться</button>
  </div>
  <div id="messages"></div>
  <div id="reply-indicator"></div>
  <div id="upload-preview">
    <img id="upload-preview-img">
    <button id="upload-cancel">Убрать</button>
  </div>
  <div id="channel-readonly">📢 В этом канале пишут только владелец и админы</div>
  <div id="join-bar"><button id="join-btn" onclick="joinCurrentChannel()">Подписаться</button></div>
  <div id="composer" style="display:none">
    <label class="attach" title="Прикрепить картинку">📎
      <input type="file" id="file-input" accept="image/*">
    </label>
    <label class="attach" title="Эмодзи" onclick="toggleEmojiPanel()">😊</label>
    <button id="voice-btn" onclick="toggleRecording()" title="Голосовое">🎤</button>
    <input type="text" id="msg-input" placeholder="Написать сообщение...">
    <button id="send-btn"><span class="btn-label">Отправить</span></button>
  </div>
  <div id="emoji-panel"></div>
</main>

<div id="lightbox" onclick="this.style.display='none'"><img id="lightbox-img"></div>
<div id="toast-container"></div>

<div class="modal-backdrop" id="profile-view-modal">
  <div class="modal">
    <div class="profile-header">
      <img class="avatar lg" id="pv-avatar">
      <div class="info">
        <div class="name-line" id="pv-name"></div>
        <div class="username" id="pv-username"></div>
      </div>
    </div>
    <div class="bio" id="pv-bio"></div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('profile-view-modal')">Закрыть</button>
      <button class="btn-primary" id="pv-message-btn">Написать</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="profile-edit-modal">
  <div class="modal">
    <h3>Мой профиль</h3>
    <div class="profile-header">
      <div class="profile-avatar-edit" onclick="document.getElementById('avatar-input').click()">
        <img class="avatar lg" id="pe-avatar">
      </div>
      <input type="file" id="avatar-input" accept="image/*" style="display:none">
      <div class="info">
        <div class="name-line" id="pe-name-display"></div>
        <div class="username" id="pe-username"></div>
      </div>
    </div>
    <div id="me-premium-block" style="margin-bottom:16px;padding:14px;border-radius:12px;background:var(--panel-2)">
      <div id="me-premium-status" style="font-size:13px;margin-bottom:10px"></div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn-primary" onclick="openPremium()" style="padding:8px 16px;font-size:13px;border:none;border-radius:8px;background:var(--accent);color:#fff;cursor:pointer;font-weight:600">⭐ Оформить Premium</button>
        <button class="btn-secondary" onclick="openPremiumCustomize()" id="me-customize-btn" style="padding:8px 16px;font-size:13px;border:none;border-radius:8px;background:var(--panel);color:var(--text);cursor:pointer;font-weight:600;display:none">🎨 Настроить</button>
      </div>
    </div>
    <div class="profile-field">
      <label>О себе</label>
      <textarea id="pe-bio" rows="3" maxlength="500"></textarea>
    </div>
    <button class="btn-secondary" onclick="openMyNFTs()" style="width:100%;margin-top:8px;padding:10px;border-radius:10px;background:var(--panel-2);border:1px solid var(--border);color:var(--text);cursor:pointer;font-size:14px">🖼 Мои NFT</button>
    <button class="btn-secondary" onclick="openMarketplace()" style="width:100%;margin-top:6px;padding:10px;border-radius:10px;background:var(--panel-2);border:1px solid var(--border);color:var(--text);cursor:pointer;font-size:14px">🛒 Витрина NFT</button>
    <button class="btn-secondary" onclick="openTransactions()" style="width:100%;margin-top:6px;padding:10px;border-radius:10px;background:var(--panel-2);border:1px solid var(--border);color:var(--text);cursor:pointer;font-size:14px">💰 История операций</button>
    <button class="btn-secondary" onclick="openDonations()" style="width:100%;margin-top:6px;padding:10px;border-radius:10px;background:var(--panel-2);border:1px solid var(--border);color:var(--text);cursor:pointer;font-size:14px">🎁 Донат-магазин</button>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('profile-edit-modal')">Отмена</button>
      <button class="btn-primary" onclick="saveProfile()">Сохранить</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="premium-modal">
  <div class="modal">
    <h3>⭐ Premium</h3>
    <p style="color:var(--text-dim);font-size:13px;margin-bottom:20px">Эксклюзивные фишки для тех, кто хочет больше.</p>
    <div id="premium-benefits" style="margin-bottom:20px;font-size:14px;line-height:1.8"></div>
    <div id="premium-current" style="margin-bottom:16px;font-size:13px;color:var(--accent-2)"></div>
    <div class="profile-field">
      <label>Срок подписки</label>
      <select id="premium-months">
        <option value="1">1 месяц</option>
        <option value="3">3 месяца</option>
        <option value="6">6 месяцев</option>
        <option value="12">12 месяцев</option>
      </select>
    </div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('premium-modal')">Закрыть</button>
      <button class="btn-primary" onclick="buyPremium()">Оформить</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="premium-customize-modal">
  <div class="modal">
    <h3>🎨 Premium-стиль</h3>
    <div class="profile-field">
      <label>Цвет имени</label>
      <div class="color-grid" id="color-grid"></div>
    </div>
    <div class="profile-field">
      <label>Эмодзи-статус</label>
      <div class="emoji-grid" id="emoji-grid"></div>
    </div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('premium-customize-modal')">Закрыть</button>
      <button class="btn-primary" onclick="savePremiumStyle()">Сохранить</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="my-nfts-modal">
  <div class="modal" style="width:560px">
    <h3>🖼 Мои NFT</h3>
    <div id="my-nfts-list" style="max-height:60vh;overflow-y:auto"></div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('my-nfts-modal')">Закрыть</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="marketplace-modal">
  <div class="modal" style="width:560px">
    <h3>🛒 Витрина NFT</h3>
    <div id="marketplace-list" style="max-height:60vh;overflow-y:auto"></div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('marketplace-modal')">Закрыть</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="sell-nft-modal">
  <div class="modal">
    <h3>💰 Выставить на продажу</h3>
    <div class="profile-field">
      <label>Цена (в звёздах)</label>
      <input id="sell-price" type="number" min="1" value="100">
    </div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('sell-nft-modal')">Отмена</button>
      <button class="btn-primary" onclick="confirmSell()">Выставить</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="transfer-nft-modal">
  <div class="modal">
    <h3>📤 Передать NFT</h3>
    <p style="font-size:13px;color:var(--text-dim);margin-bottom:14px">Комиссия: <b style="color:#ffd966">25 ⭐</b> с твоего баланса</p>
    <div class="profile-field">
      <label>ЮЗ получателя</label>
      <input id="transfer-username" placeholder="alice или @alice">
    </div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('transfer-nft-modal')">Отмена</button>
      <button class="btn-primary" onclick="confirmTransfer()">Передать</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="notifications-modal">
  <div class="modal" style="width:480px">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
      <h3 style="margin:0">🔔 Уведомления</h3>
      <button class="btn-secondary" onclick="markAllRead()" style="padding:6px 12px;font-size:12px;border:none;border-radius:8px;background:var(--panel-2);color:var(--text);cursor:pointer">Прочитать все</button>
    </div>
    <div id="notifications-list" style="max-height:60vh;overflow-y:auto"></div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('notifications-modal')">Закрыть</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="transactions-modal">
  <div class="modal" style="width:520px">
    <h3>💰 История операций</h3>
    <div style="display:flex;gap:8px;margin-bottom:16px">
      <select id="tx-filter-currency" onchange="loadTransactions()" style="padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px;flex:1">
        <option value="">Все валюты</option>
        <option value="stars">⭐ Звёзды</option>
        <option value="gram">💎 Грамы</option>
        <option value="premium">⭐ Premium</option>
      </select>
      <select id="tx-filter-kind" onchange="loadTransactions()" style="padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px;flex:1">
        <option value="">Все операции</option>
        <option value="stars_topup">Пополнение</option>
        <option value="stars_gift">Подарок</option>
        <option value="nft_buy">Покупка NFT</option>
        <option value="nft_sell">Продажа NFT</option>
        <option value="nft_transfer_fee">Комиссия за перевод</option>
      </select>
    </div>
    <div id="transactions-summary" style="display:flex;gap:12px;margin-bottom:14px;font-size:13px"></div>
    <div id="transactions-list" style="max-height:50vh;overflow-y:auto"></div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('transactions-modal')">Закрыть</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="donations-modal">
  <div class="modal" style="width:520px">
    <h3>🎁 Донат-магазин</h3>
    <div style="font-size:13px;color:var(--text-dim);margin-bottom:16px">
      Баланс: <b style="color:#ffd966">⭐ <span id="don-balance">0</span></b>
    </div>
    <div id="donations-list"></div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('donations-modal')">Закрыть</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="channel-settings-modal">
  <div class="modal" style="width:520px">
    <h3>Настройки канала</h3>
    <div style="margin-bottom:20px">
      <div style="font-size:12px;color:var(--text-dim);text-transform:uppercase;letter-spacing:.05em;margin-bottom:8px">Инвайт-ссылки</div>
      <div class="invite-create">
        <input id="inv-hours" type="number" placeholder="Срок, часы" min="1">
        <input id="inv-uses" type="number" placeholder="Лимит использований" min="1">
        <button onclick="createInvite()">+ Создать ссылку</button>
      </div>
      <div id="invites-list" style="max-height:250px;overflow-y:auto"></div>
    </div>
    <div style="font-size:12px;color:var(--text-dim);text-transform:uppercase;letter-spacing:.05em;margin-bottom:8px">Участники</div>
    <div id="members-list" style="max-height:40vh;overflow-y:auto"></div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('channel-settings-modal')">Закрыть</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="create-channel-modal">
  <div class="modal">
    <h3>Новый канал</h3>
    <div class="profile-field">
      <label>Название</label>
      <input id="cc-title" maxlength="128">
    </div>
    <div class="profile-field">
      <label>Описание (опционально)</label>
      <textarea id="cc-desc" rows="2" maxlength="500"></textarea>
    </div>
    <div class="profile-field">
      <label>Публичная ссылка (латиница, цифры, _)</label>
      <input id="cc-slug" maxlength="64" placeholder="my_channel">
    </div>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeModal('create-channel-modal')">Отмена</button>
      <button class="btn-primary" onclick="doCreateChannel()">Создать</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="reaction-modal">
  <div class="modal" style="width:auto;padding:0;background:transparent;border:none;box-shadow:none">
    <div class="reaction-picker" id="reaction-picker"></div>
  </div>
</div>

<script>
const API = '';
let token = localStorage.getItem('token');
let me = null;
let currentChat = null;
let currentChatData = null;
let ws = null;
let wsReconnectTimer = null;
let registerMode = false;
let pendingUpload = null;
let lastTypingSent = 0;
let replyTo = null;
let sellItemId = null;
let transferItemId = null;
let selectedNFT = null;
let selectedColor = null;
let selectedEmoji = null;
let recording = null;
let recordStart = 0;
let audioChunks = [];
let searchTimer = null;
let channelSearchTimer = null;
const typingPeers = new Map();

const userVerif = new Map();
const userNames = new Map();
const userAvatars = new Map();
const userPremium = new Map();
const userWorn = new Map();
const userScam = new Map();
const userCreator = new Map();
const userIsAdmin = new Map();
const chatVerif = new Map();

const DEFAULT_AVATAR = 'data:image/svg+xml;utf8,' + encodeURIComponent(
  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect fill="#202a3d" width="40" height="40"/><circle cx="20" cy="15" r="7" fill="#5b8def"/><path fill="#5b8def" d="M6 36c0-7.7 6.3-14 14-14s14 6.3 14 14z"/></svg>'
);

const authEl = document.getElementById('auth');
const authForm = document.getElementById('auth-form');
const authTitle = document.getElementById('auth-title');
const authSubtitle = document.getElementById('auth-subtitle');
const authBtn = document.getElementById('auth-btn');
const authBtnText = document.getElementById('auth-btn-text');
const authSpinner = document.getElementById('auth-spinner');
const authError = document.getElementById('auth-error');

function showError(msg) {
  authError.textContent = msg;
  authError.classList.add('show');
  setTimeout(() => authError.classList.remove('show'), 4000);
}
function setLoading(loading) {
  authBtn.disabled = loading;
  authSpinner.style.display = loading ? 'block' : 'none';
  authBtnText.textContent = loading ? 'Подожди…' : (registerMode ? 'Создать аккаунт' : 'Войти');
}
document.getElementById('toggle-mode').onclick = () => {
  registerMode = !registerMode;
  authTitle.textContent = registerMode ? 'Создай аккаунт в Missgram' : 'Добро пожаловать в Missgram';
  authSubtitle.textContent = registerMode ? 'Придумай юзернейм и пароль' : 'Войди, чтобы начать общение';
  authBtnText.textContent = registerMode ? 'Создать аккаунт' : 'Войти';
  document.getElementById('toggle-mode').textContent =
    registerMode ? 'Уже есть аккаунт? Войти' : 'Нет аккаунта? Зарегистрироваться';
};
authForm.onsubmit = async (e) => {
  e.preventDefault();
  authError.classList.remove('show');
  const fd = new FormData(e.target);
  setLoading(true);
  try {
    if (registerMode) {
      const r = await fetch('/api/register', {
        method:'POST', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({
          username: fd.get('username'),
          password: fd.get('password'),
        })
      });
      if (!r.ok) {
        const err = await r.json().catch(() => ({}));
        throw new Error(err.detail || 'Не удалось зарегистрироваться');
      }
    }
    const r = await fetch('/api/login', {
      method:'POST',
      headers:{'Content-Type':'application/x-www-form-urlencoded'},
      body: new URLSearchParams({username: fd.get('username'), password: fd.get('password')})
    });
    if (!r.ok) {
      const err = await r.json().catch(() => ({}));
      throw new Error(err.detail || 'Неверный логин или пароль');
    }
    token = (await r.json()).access_token;
    localStorage.setItem('token', token);
    await init();
  } catch (err) {
    showError(err.message);
    setLoading(false);
  }
};

async function api(path, opts={}) {
  opts.headers = {...(opts.headers||{}), 'Authorization':'Bearer ' + token};
  const r = await fetch(path, opts);
  if (!r.ok) {
    const t = await r.text();
    let msg = t;
    try { msg = JSON.parse(t).detail || t; } catch {}
    throw new Error(msg);
  }
  return r.json();
}

async function init() {
  try { me = await api('/api/me'); } catch { return logout(); }
  cacheUser(me);
  await loadUsers();
  await loadChats();
  await updateBell();
  updateBalances();
  await handleJoinLink();
  authEl.classList.add('hidden');
}
function logout() { localStorage.removeItem('token'); location.reload(); }

function cacheUser(u) {
  userVerif.set(u.id, u.verification);
  userNames.set(u.id, u.username);
  userAvatars.set(u.id, u.avatar_thumb_url);
  userPremium.set(u.id, {is_premium: u.is_premium, color: u.premium_color, emoji: u.premium_emoji_status});
  userWorn.set(u.id, u.worn_nft ? {
    id: u.worn_nft.id, name: u.worn_nft.nft.name,
    image_url: u.worn_nft.nft.image_url, serial: u.worn_nft.serial,
  } : null);
  userScam.set(u.id, u.scam_badge);
  userCreator.set(u.id, u.is_creator);
  userIsAdmin.set(u.id, u.is_admin);
}

async function refreshMe() {
  me = await api('/api/me');
  cacheUser(me);
  updateBalances();
  return me;
}

function updateBalances() {
  if (!me) return;
  document.getElementById('me-stars').textContent = me.stars_balance || 0;
  document.getElementById('me-gram').textContent = (me.gram_balance || 0).toFixed(2);
}

function safeUrl(u) {
  return (u && u.startsWith('/static/uploads/')) ? u : DEFAULT_AVATAR;
}

function avatarImg(userId, size='') {
  const src = safeUrl(userAvatars.get(userId));
  const p = userPremium.get(userId) || {};
  const online = isOnline(userId);
  if (p.is_premium) {
    return `<span class="avatar-wrap premium"><img class="avatar ${size}" src="${src}">${online?'<span class="online-dot"></span>':''}</span>`;
  }
  return `<span class="avatar-wrap"><img class="avatar ${size}" src="${src}">${online?'<span class="online-dot"></span>':''}</span>`;
}

const userLastSeen = new Map();
function isOnline(userId) {
  const t = userLastSeen.get(userId);
  if (!t) return false;
  return (Date.now() - new Date(t).getTime()) < 120000;
}

function renderName(userId, fallback) {
  const name = userNames.get(userId) || fallback || `user #${userId}`;
  const v = userVerif.get(userId);
  const p = userPremium.get(userId) || {};
  const w = userWorn.get(userId);
  const isScam = userScam.get(userId);
  const isCreator = userCreator.get(userId);
  const isAdmin = userIsAdmin.get(userId);

  let cls = '';
  if (p.is_premium && p.color && p.color !== 'default') cls = `name-${p.color}`;
  let out = `<span class="${cls}">@${escape(name)}</span>`;

  if (isCreator) out += ' <span class="verified creator" title="Создатель Missgram">✓</span>';
  else if (isAdmin) out += ' <span class="verified telegram" title="Telegram">✓</span>';
  else if (v === 'major') out += ' <span class="verified major" title="Major">✓</span>';
  else if (v === 'hold') out += ' <span class="verified hold" title="Hold">✓</span>';

  if (p.is_premium && p.emoji) out += ` <span class="emoji-status">${p.emoji}</span>`;
  if (p.is_premium) out += ' <span class="premium-badge" title="Premium"></span>';
  if (isScam) out += ' <span class="scam-badge" title="SCAM">SCAM</span>';
  if (w) out += `<span class="worn-nft" title="${escape(w.name)} #${w.serial}"><img src="${safeUrl(w.image_url)}"></span>`;
  return out;
}

function renderChatTitle(chat) {
  const v = chat.verification;
  let badge = '';
  if (v === 'major') badge = ' <span class="verified major chat" title="Major"><span>✓</span></span>';
  else if (v === 'hold') badge = ' <span class="verified hold chat" title="Hold"><span>✓</span></span>';
  return escape(chat.title || `Чат #${chat.id}`) + badge;
}

function escape(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({
    '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'
  }[c]));
}
function copyText(t) { navigator.clipboard.writeText(t).catch(() => {}); }

async function loadUsers() {
  const users = await api('/api/users');
  const el = document.getElementById('users');
  el.innerHTML = '';
  users.forEach(u => {
    cacheUser(u);
    userLastSeen.set(u.id, u.last_seen);
    if (u.id === me.id) return;
    const d = document.createElement('div');
    d.className = 'user-item';
    d.innerHTML = `${avatarImg(u.id)}<div class="name">${renderName(u.id)}${u.is_banned ? ' 🚫' : ''}</div>`;
    d.onclick = () => openUserProfile(u.id);
    el.appendChild(d);
  });
  document.getElementById('me-avatar').src = safeUrl(me.avatar_thumb_url);
  document.getElementById('me-name').innerHTML = renderName(me.id);
}

async function loadChats() {
  const chats = await api('/api/chats');
  const el = document.getElementById('chats');
  el.innerHTML = '';
  chats.forEach(c => {
    chatVerif.set(c.id, c.verification);
    const d = document.createElement('div');
    d.className = 'user-item';
    let icon = '💬';
    if (c.is_channel) icon = '📢';
    else if (c.is_group) icon = '👥';
    let sub = '';
    if (c.is_channel) sub = `<div class="sub">${c.member_count} подп.</div>`;
    d.innerHTML = `
      <div class="avatar" style="display:flex;align-items:center;justify-content:center;font-size:16px">${icon}</div>
      <div class="name">${renderChatTitle(c)}${sub}</div>`;
    d.onclick = () => openChat(c.id, c.title || `Чат #${c.id}`, c);
    el.appendChild(d);
  });
}

async function openDirect(userId) {
  const chat = await api('/api/chats/direct/' + userId, {method:'POST'});
  await loadChats();
  openChat(chat.id, chat.title || `Чат #${chat.id}`, chat);
}

async function openChat(chatId, title, chat=null) {
  if (window.innerWidth <= 768) toggleSidebar(false);
  currentChat = chatId;
  document.getElementById('messages').innerHTML = '';
  document.getElementById('typing-bar').innerHTML = '';
  document.getElementById('pinned-banner').classList.remove('show');
  document.getElementById('reply-indicator').classList.remove('show');
  cancelReply();
  clearUploadPreview();
  closeSearch();
  typingPeers.forEach(t => clearTimeout(t)); typingPeers.clear();

  if (!chat) {
    const chats = await api('/api/chats');
    chat = chats.find(c => c.id === chatId);
  }
  currentChatData = chat;
  updateHeader(chat);

  const msgs = await api(`/api/chats/${chatId}/messages`);
  const users = await api('/api/users');
  users.forEach(cacheUser);
  msgs.forEach(m => addMessage(m));

  const typing = await api(`/api/chats/${chatId}/typing`);
  typing.forEach(t => markTyping(t.user_id, true));

  api(`/api/chats/${chatId}/read`, {method:'POST'}).catch(()=>{});

  connectWS(chatId);
}

function connectWS(chatId) {
  if (ws) { ws.onclose = null; ws.close(); }
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  ws = new WebSocket(`${proto}://${location.host}/ws/${chatId}?token=${token}`);
  ws.onopen = () => {
    if (wsReconnectTimer) { clearTimeout(wsReconnectTimer); wsReconnectTimer = null; }
  };
  ws.onclose = () => {
    if (currentChat === chatId) {
      wsReconnectTimer = setTimeout(() => connectWS(chatId), 2000);
    }
  };
  ws.onmessage = (e) => {
    const d = JSON.parse(e.data);
    handleWS(d);
  };
}

function handleWS(d) {
  if (d.type === 'message') addMessage(d);
  else if (d.type === 'delete') {
    const el = document.getElementById('m-' + d.id); if (el) el.remove();
  }
  else if (d.type === 'message_edit') {
    const el = document.getElementById('m-' + d.id);
    if (el) {
      let t = el.querySelector('.text');
      if (t) t.textContent = d.text;
      else el.insertAdjacentHTML('afterbegin', `<div class="text">${escape(d.text)}</div>`);
      if (!el.querySelector('.edited-mark')) {
        el.querySelector('.meta').insertAdjacentHTML('beforeend', ' <span class="edited-mark">(изм.)</span>');
      }
    }
  }
  else if (d.type === 'reactions') applyReactions(d.message_id, d.reactions);
  else if (d.type === 'typing') markTyping(d.user_id, d.active);
  else if (d.type === 'verification' && d.target_type === 'user') {
    userVerif.set(d.user_id, d.verification);
    refreshUserInDom(d.user_id);
    loadUsers();
  }
  else if (d.type === 'chat_verification') {
    chatVerif.set(d.chat_id, d.verification);
    loadChats();
    if (currentChat === d.chat_id && currentChatData) {
      currentChatData.verification = d.verification;
      updateHeader(currentChatData);
    }
  }
  else if (d.type === 'profile') {
    if (d.username) userNames.set(d.user_id, d.username);
    userAvatars.set(d.user_id, d.avatar_thumb_url);
    userVerif.set(d.user_id, d.verification);
    if (d.is_premium !== undefined) {
      userPremium.set(d.user_id, {is_premium: d.is_premium, color: d.premium_color, emoji: d.premium_emoji_status});
    }
    if (d.is_creator !== undefined) userCreator.set(d.user_id, d.is_creator);
    if (d.is_admin !== undefined) userIsAdmin.set(d.user_id, d.is_admin);
    if (d.scam_badge !== undefined) userScam.set(d.user_id, d.scam_badge);
    refreshUserInDom(d.user_id);
    loadUsers();
  }
  else if (d.type === 'member_joined' || d.type === 'member_left') {
    if (currentChatData) refreshChatMeta();
  }
  else if (d.type === 'comment_count') {
    const btn = document.querySelector(`#m-${d.message_id} .discuss-btn`);
    if (btn) btn.innerHTML = `💬 Обсудить${d.count > 0 ? ` (${d.count})` : ''}`;
  }
  else if (d.type === 'pin') {
    if (currentChatData) { currentChatData.pinned_message_id = d.message_id; renderPinned(currentChatData); }
  }
  else if (d.type === 'unpin') {
    if (currentChatData) { currentChatData.pinned_message_id = null; renderPinned(currentChatData); }
  }
  else if (d.type === 'read') {
    if (currentChat && d.user_id !== me.id) {
      document.querySelectorAll('.msg.mine .meta').forEach(el => {
        if (!el.querySelector('.read-mark')) el.insertAdjacentHTML('beforeend', ' <span class="read-mark">✓✓</span>');
      });
    }
  }
  else if (d.type === 'notification') {
    if (d.for_user_id === me.id) {
      const n = d.notification;
      const kindClass = n.kind.startsWith('nft') ? 'nft'
                     : n.kind.startsWith('stars') ? 'stars'
                     : n.kind === 'premium_granted' ? 'premium' : '';
      showToast(n.title, n.body, kindClass);
      updateBell();
      if (document.getElementById('notifications-modal').classList.contains('show')) openNotifications();
      if (document.getElementById('transactions-modal').classList.contains('show')) loadTransactions();
    }
  }
  else if (d.type === 'nft_sale' || d.type === 'nft_sold' || d.type === 'nft_transferred' || d.type === 'nft_received') {
    loadUsers();
    if (document.getElementById('my-nfts-modal').classList.contains('show')) openMyNFTs();
    if (document.getElementById('marketplace-modal').classList.contains('show')) openMarketplace();
  }
}

function refreshUserInDom(userId) {
  document.querySelectorAll(`.msg[data-sender-id="${userId}"] .meta`).forEach(el => {
    const time = el.textContent.split('·').pop().trim();
    el.innerHTML = `${avatarImg(userId, 'sm')}${renderName(userId)} · ${time}`;
  });
}

function updateHeader(chat) {
  const titleEl = document.getElementById('header-title');
  const subEl = document.getElementById('header-sub');
  const composer = document.getElementById('composer');
  const readonly = document.getElementById('channel-readonly');
  const joinBar = document.getElementById('join-bar');
  const settingsBtn = document.getElementById('channel-settings-btn');

  if (!chat) {
    titleEl.textContent = 'Выбери чат';
    subEl.textContent = '';
    composer.style.display = 'none';
    readonly.classList.remove('show');
    joinBar.classList.remove('show');
    settingsBtn.classList.remove('show');
    return;
  }
  titleEl.innerHTML = renderChatTitle(chat);
  const parts = [];
  if (chat.is_channel) {
    parts.push(`📢 ${chat.member_count} подписчик${plural(chat.member_count, '', 'а', 'ов')}`);
  }
  if (chat.public_slug) parts.push(`@${chat.public_slug}`);
  subEl.innerHTML = parts.join(' · ');

  const myRole = chat.my_role;
  const isMember = !!myRole;
  const canPost = !chat.is_channel || (myRole === 'owner' || myRole === 'admin');

  composer.style.display = isMember && canPost ? 'flex' : 'none';
  readonly.classList.toggle('show', isMember && !canPost);
  joinBar.classList.toggle('show', !isMember && chat.is_channel);
  settingsBtn.classList.toggle('show', chat.is_channel && myRole === 'owner');
  renderPinned(chat);
}

function renderPinned(chat) {
  const b = document.getElementById('pinned-banner');
  if (chat && chat.pinned_message_id) {
    b.classList.add('show');
    b.innerHTML = `📌 Закреплённое сообщение #${chat.pinned_message_id} <button onclick="unpinMessage(event)" style="float:right;background:none;border:none;color:var(--text-dim);cursor:pointer">✕</button>`;
    b.onclick = (e) => { if (!e.target.matches('button')) scrollToMsg(chat.pinned_message_id); };
  } else {
    b.classList.remove('show');
  }
}

function plural(n, one, few, many) {
  const m10 = n % 10, m100 = n % 100;
  if (m10 === 1 && m100 !== 11) return one;
  if (m10 >= 2 && m10 <= 4 && (m100 < 10 || m100 >= 20)) return few;
  return many;
}

async function refreshChatMeta() {
  const chats = await api('/api/chats');
  const c = chats.find(x => x.id === currentChat);
  if (c) { currentChatData = c; updateHeader(c); }
}

function addMessage(m) {
  const box = document.getElementById('messages');
  if (document.getElementById('m-' + m.id)) return;
  const el = document.createElement('div');
  el.className = 'msg' + (m.sender_id === me.id ? ' mine' : '');
  el.id = 'm-' + m.id;
  el.dataset.senderId = m.sender_id;
  el.dataset.sourcePostId = m.source_post_id || '';

  const avatar = m.sender_id === me.id ? '' : avatarImg(m.sender_id, 'sm');
  let html = '';
  if (m.source_channel_id && !m.is_channel_post) {
    html += `<div class="reply-quote" onclick="openChannelById(${m.source_channel_id})">📢 Переслано из канала #${m.source_channel_id}</div>`;
  }
  if (m.reply_to_message_id) {
    html += `<div class="reply-quote" onclick="scrollToMsg(${m.reply_to_message_id})">↩ ответ на #${m.reply_to_message_id}</div>`;
  }
  html += `<div class="meta">${avatar}${renderName(m.sender_id)} · ${new Date(m.created_at).toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'})}`;
  if (m.edited_at) html += ` <span class="edited-mark">(изм.)</span>`;
  if (m.sender_id === me.id) html += ` <span class="read-mark">${m.id < 1 ? '' : ''}</span>`;
  html += `</div>`;
  if (m.text) html += `<div class="text">${escape(m.text)}</div>`;
  if (m.media_type === 'image' && m.media_url) {
    html += `<img class="media" src="${safeUrl(m.thumb_url || m.media_url)}" data-full="${safeUrl(m.media_url)}"
              onload="this.classList.add('loaded')"
              onclick="showLightbox(this.dataset.full)">`;
  }
  if (m.voice_url) {
    html += `<audio controls src="${safeUrl(m.voice_url)}" style="margin-top:6px;width:100%;max-width:280px"></audio>
             <div style="font-size:11px;color:var(--text-dim)">🎤 ${m.voice_duration || 0} сек</div>`;
  }
  if (m.stars_attached > 0) {
    html += `<div style="margin-top:6px;color:#ffd966;font-size:13px">⭐ ${m.stars_attached}</div>`;
  }
  if (m.is_channel_post && m.source_post_id) {
    const cnt = m.comment_count || 0;
    html += `<button class="discuss-btn" onclick="openDiscussion(${currentChat}, ${m.id})">💬 Обсудить${cnt > 0 ? ` (${cnt})` : ''}</button>`;
  }
  html += `<div class="reactions" id="react-${m.id}"></div>`;

  const canReact = !currentChatData || !currentChatData.is_channel || currentChatData.my_role === 'owner' || currentChatData.my_role === 'admin' || currentChatData.my_role === 'subscriber';
  if (canReact) html += `<button class="msg-action react" title="Реакция" onclick="openReactionPicker(${m.id})">+</button>`;

  const canEdit = m.sender_id === me.id;
  const canDel = m.sender_id === me.id || (me && me.is_admin);
  const canReply = !m.is_deleted;
  let actions = '';
  if (canReply) actions += `<button onclick="startReply(${m.id}, '${escape((m.text||'').slice(0,40).replace(/'/g,"\\'"))}')" title="Ответить">↩</button>`;
  if (canEdit) actions += `<button onclick="editMessage(${m.id})" title="Редактировать">✏️</button>`;
  if (canDel) actions += `<button onclick="deleteMessage(${m.id})" title="Удалить">🗑</button>`;
  if (currentChatData && (currentChatData.my_role === 'owner' || currentChatData.my_role === 'admin')) {
    actions += `<button onclick="pinMessage(${m.id})" title="Закрепить">📌</button>`;
  }
  if (actions) html += `<div class="msg-actions-row">${actions}</div>`;

  el.innerHTML = html;
  box.appendChild(el);

  if (m.sender_id !== me.id) markTyping(m.sender_id, false);
  if (m.reactions) applyReactions(m.id, m.reactions);
  box.scrollTop = box.scrollHeight;
}

function showLightbox(url) {
  document.getElementById('lightbox-img').src = url;
  document.getElementById('lightbox').style.display = 'flex';
}

async function editMessage(mid) {
  const el = document.getElementById('m-' + mid);
  const current = el.querySelector('.text')?.textContent || '';
  const newText = prompt('Редактировать сообщение:', current);
  if (!newText || newText === current) return;
  await api(`/api/messages/${mid}`, {
    method:'PATCH', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({text: newText})
  });
}

async function deleteMessage(mid) {
  if (!confirm('Удалить сообщение?')) return;
  await api(`/api/messages/${mid}`, {method:'DELETE'});
}

function startReply(mid, preview) {
  replyTo = mid;
  document.getElementById('reply-indicator').innerHTML = `
    <span>↩ Ответ на: <b>${escape(preview)}</b></span>
    <button onclick="cancelReply()">✕</button>`;
  document.getElementById('reply-indicator').classList.add('show');
  document.getElementById('msg-input').focus();
}
function cancelReply() {
  replyTo = null;
  document.getElementById('reply-indicator').classList.remove('show');
  document.getElementById('reply-indicator').innerHTML = '';
}

async function pinMessage(mid) {
  await api(`/api/chats/${currentChat}/pin/${mid}`, {method:'POST'});
}
async function unpinMessage(e) {
  if (e) e.stopPropagation();
  await api(`/api/chats/${currentChat}/pin`, {method:'DELETE'});
}

function scrollToMsg(mid) {
  const el = document.getElementById('m-' + mid);
  if (el) {
    el.scrollIntoView({behavior:'smooth', block:'center'});
    el.style.background = 'var(--accent-soft)';
    setTimeout(() => el.style.background = '', 1500);
  }
}

function scrollToPost(postId) {
  const el = document.querySelector(`.msg[data-source-post-id="${postId}"]`);
  if (el) {
    el.scrollIntoView({behavior:'smooth', block:'center'});
    el.style.background = 'var(--accent-soft)';
    setTimeout(() => el.style.background = '', 1500);
  }
}

async function openDiscussion(channelId, postId) {
  const chats = await api('/api/chats');
  const channel = chats.find(c => c.id === channelId);
  if (!channel || !channel.linked_chat_id) return alert('Обсуждение не настроено');
  let group = chats.find(c => c.id === channel.linked_chat_id);
  if (!group) {
    await api(`/api/chats/${channel.linked_chat_id}/join`, {method:'POST'});
    await loadChats();
    const chats2 = await api('/api/chats');
    group = chats2.find(c => c.id === channel.linked_chat_id);
    if (!group) return alert('Не удалось открыть обсуждение');
  }
  await openChat(group.id, group.title, group);
  setTimeout(() => scrollToPost(postId), 300);
}
async function openChannelById(id) {
  const chats = await api('/api/chats');
  const c = chats.find(x => x.id === id);
  if (c) openChat(c.id, c.title, c);
}

const EMOJI_CYCLE = ['👍','❤️','😂','😮','😢','🔥','🎉','💯'];

function openReactionPicker(mid) {
  const picker = document.getElementById('reaction-picker');
  picker.innerHTML = EMOJI_CYCLE.map(e =>
    `<span onclick="pickReaction(${mid}, '${e}')">${e}</span>`).join('');
  openModal('reaction-modal');
}
async function pickReaction(mid, emoji) {
  closeModal('reaction-modal');
  await api(`/api/messages/${mid}/reactions`, {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({emoji})
  });
}
async function cycleReaction(mid) {
  await api(`/api/messages/${mid}/reactions`, {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({emoji: EMOJI_CYCLE[0]})
  });
}
async function toggleReaction(mid, emoji) {
  await api(`/api/messages/${mid}/reactions`, {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({emoji})
  });
}
function applyReactions(mid, reactions) {
  const container = document.getElementById('react-' + mid);
  if (!container) return;
  const agg = {};
  reactions.forEach(r => {
    agg[r.emoji] = agg[r.emoji] || {count:0, mine:false};
    agg[r.emoji].count++;
    if (r.user_id === me.id) agg[r.emoji].mine = true;
  });
  container.innerHTML = '';
  for (const [emoji, v] of Object.entries(agg)) {
    const el = document.createElement('span');
    el.className = 'reaction' + (v.mine ? ' mine' : '');
    el.dataset.emoji = emoji;
    el.textContent = `${emoji} ${v.count}`;
    el.onclick = () => toggleReaction(mid, emoji);
    container.appendChild(el);
  }
}

function markTyping(userId, active) {
  if (userId === me.id) return;
  if (typingPeers.has(userId)) { clearTimeout(typingPeers.get(userId)); typingPeers.delete(userId); }
  if (active) typingPeers.set(userId, setTimeout(() => markTyping(userId, false), 5000));
  updateTypingBar();
}
function updateTypingBar() {
  const bar = document.getElementById('typing-bar');
  if (!typingPeers.size) { bar.innerHTML = ''; return; }
  const names = [...typingPeers.keys()].map(id => renderName(id));
  bar.innerHTML = `${names.join(', ')} ${names.length === 1 ? 'печатает' : 'печатают'}
    <span class="dots"><span></span><span></span><span></span></span>`;
}
async function notifyTyping() {
  if (!currentChat) return;
  const now = Date.now();
  if (now - lastTypingSent < 2500) return;
  lastTypingSent = now;
  try { await api(`/api/chats/${currentChat}/typing`, {method:'POST'}); } catch {}
}

const fileInput = document.getElementById('file-input');
fileInput.onchange = async () => {
  const f = fileInput.files[0]; if (!f) return;
  const fd = new FormData(); fd.append('file', f);
  try {
    const r = await api('/api/upload', { method:'POST', body: fd });
    pendingUpload = r;
    document.getElementById('upload-preview-img').src = safeUrl(r.thumb_url || r.media_url);
    document.getElementById('upload-preview').classList.add('show');
  } catch (e) { alert('Ошибка загрузки: ' + e.message); }
  fileInput.value = '';
};
document.getElementById('upload-cancel').onclick = clearUploadPreview;
function clearUploadPreview() {
  pendingUpload = null;
  document.getElementById('upload-preview').classList.remove('show');
  document.getElementById('upload-preview-img').src = '';
}

async function toggleRecording() {
  if (recording && recording.state === 'recording') {
    recording.stop(); return;
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({audio:true});
    recording = new MediaRecorder(stream);
    audioChunks = [];
    recordStart = Date.now();
    recording.ondataavailable = e => audioChunks.push(e.data);
    recording.onstop = async () => {
      stream.getTracks().forEach(t => t.stop());
      const duration = Math.round((Date.now() - recordStart) / 1000);
      const blob = new Blob(audioChunks, {type:'audio/webm'});
      const fd = new FormData();
      fd.append('file', blob, 'voice.webm');
      try {
        const r = await api('/api/upload/voice', {method:'POST', body: fd});
        await sendMessagePayload({text:'', voice_url: r.voice_url, voice_duration: duration});
      } catch (e) { alert('Ошибка: ' + e.message); }
    };
    recording.start();
    document.getElementById('voice-btn').classList.add('recording');
    setTimeout(() => {
      if (recording && recording.state === 'recording') recording.stop();
    }, 60000);
  } catch (e) { alert('Нет доступа к микрофону: ' + e.message); }
}

const EMOJIS = ['😀','😂','🥰','😎','🤔','😭','😡','🤯','🥳','😴','🤩','😇','👍','👎','❤️','🔥','💯','🎉','✨','⭐','💎','🚀','🌊','🍀','🎨','🦋','🎯','⚡','👑','🐱','🐶','🦊','🌈','🍕','🍔','🍩','☕','🍺','🎮','⚽','🏆','💻','📱','🎧','📷','🔔','📌','✅','❌','❗'];
function toggleEmojiPanel() {
  const p = document.getElementById('emoji-panel');
  if (p.classList.contains('show')) { p.classList.remove('show'); return; }
  if (!p.innerHTML) {
    p.innerHTML = EMOJIS.map(e =>
      `<span onclick="insertEmoji('${e}')" style="cursor:pointer;font-size:22px;padding:6px;text-align:center;border-radius:8px" onmouseover="this.style.background='var(--hover)'" onmouseout="this.style.background=''">${e}</span>`).join('');
  }
  p.classList.add('show');
}
function insertEmoji(e) {
  const inp = document.getElementById('msg-input');
  inp.value += e;
  inp.focus();
}

document.getElementById('send-btn').onclick = send;
document.getElementById('msg-input').onkeydown = (e) => { if (e.key === 'Enter') send(); };
document.getElementById('msg-input').oninput = () => {
  if (document.getElementById('msg-input').value) notifyTyping();
};

async function sendMessagePayload(body) {
  if (!currentChat) return;
  await api(`/api/chats/${currentChat}/messages`, {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify(body)
  });
}

async function send() {
  const inp = document.getElementById('msg-input');
  const text = inp.value.trim();
  if ((!text && !pendingUpload) || !currentChat) return;
  const body = { text };
  if (pendingUpload) {
    body.media_url = pendingUpload.media_url;
    body.media_type = pendingUpload.media_type;
    body.thumb_url = pendingUpload.thumb_url;
  }
  if (replyTo) body.reply_to_message_id = replyTo;
  inp.value = '';
  clearUploadPreview();
  cancelReply();
  try { await sendMessagePayload(body); } catch (e) { alert(e.message); }
}

function toggleSearch() {
  const bar = document.getElementById('search-bar');
  bar.classList.toggle('show');
  if (bar.classList.contains('show')) {
    document.getElementById('search-input').focus();
  } else {
    document.getElementById('search-results').classList.remove('show');
    document.getElementById('search-input').value = '';
  }
}
function closeSearch() {
  document.getElementById('search-bar').classList.remove('show');
  document.getElementById('search-results').classList.remove('show');
}
function doSearch() {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(async () => {
    const q = document.getElementById('search-input').value.trim();
    const box = document.getElementById('search-results');
    if (!q) { box.classList.remove('show'); return; }
    try {
      const results = await api(`/api/chats/${currentChat}/search?q=${encodeURIComponent(q)}`);
      box.classList.add('show');
      box.innerHTML = results.map(r => `
        <div class="search-result" onclick="scrollToMsg(${r.id})">
          <div class="meta">${renderName(r.sender_id)} · ${new Date(r.created_at).toLocaleString()}</div>
          <div>${escape(r.text)}</div>
        </div>`).join('') || '<div style="padding:10px;color:var(--text-dim)">Ничего не найдено</div>';
    } catch {}
  }, 300);
}

function showToast(title, body, kind='') {
  const container = document.getElementById('toast-container');
  const toast = document.createElement('div');
  toast.className = 'toast ' + kind;
  toast.innerHTML = `<div class="t-title">${escape(title)}</div>
                     <div class="t-body">${escape(body)}</div>`;
  toast.onclick = () => removeToast(toast);
  container.appendChild(toast);
  setTimeout(() => removeToast(toast), 5000);
}
function removeToast(t) {
  t.classList.add('hide');
  setTimeout(() => t.remove(), 300);
}
async function updateBell() {
  try {
    const r = await api('/api/notifications/unread-count');
    const badge = document.getElementById('bell-badge');
    if (r.count > 0) {
      badge.textContent = r.count > 99 ? '99+' : r.count;
      badge.classList.add('show');
    } else badge.classList.remove('show');
  } catch {}
}
async function openNotifications() {
  try {
    const items = await api('/api/notifications?limit=50');
    const list = document.getElementById('notifications-list');
    if (!items.length) {
      list.innerHTML = '<p style="color:var(--text-dim);text-align:center;padding:20px">Уведомлений нет</p>';
    } else {
      const icons = {nft_sold:'🎉', nft_bought:'🖼', nft_received:'🎁', stars_received:'⭐', premium_granted:'⭐', donation_bought:'🎁'};
      list.innerHTML = items.map(n => `
        <div class="notif-item ${n.is_read ? '' : 'unread'}" onclick="readNotif(${n.id}, this)">
          <div class="icon">${icons[n.kind] || '🔔'}</div>
          <div class="content">
            <div class="title">${escape(n.title)}</div>
            <div class="body">${escape(n.body)}</div>
            <div class="time">${new Date(n.created_at).toLocaleString()}</div>
          </div>
          ${n.is_read ? '' : '<div class="unread-dot"></div>'}
        </div>`).join('');
    }
    openModal('notifications-modal');
  } catch (e) { alert(e.message); }
}
async function readNotif(id, el) {
  await api(`/api/notifications/${id}/read`, {method:'POST'});
  el.classList.remove('unread');
  const dot = el.querySelector('.unread-dot');
  if (dot) dot.remove();
  updateBell();
}
async function markAllRead() {
  await api('/api/notifications/read-all', {method:'POST'});
  updateBell();
  openNotifications();
}

async function openTransactions() {
  await loadTransactions();
  openModal('transactions-modal');
}
async function loadTransactions() {
  try {
    const currency = document.getElementById('tx-filter-currency').value;
    const kind = document.getElementById('tx-filter-kind').value;
    const params = new URLSearchParams();
    if (currency) params.set('currency', currency);
    if (kind) params.set('kind', kind);
    params.set('limit', '100');
    const [items, summary] = await Promise.all([
      api('/api/transactions?' + params),
      api('/api/transactions/summary'),
    ]);
    const sumEl = document.getElementById('transactions-summary');
    const starsTotal = Object.values(summary.stars || {}).reduce((a,b)=>a+b,0);
    const gramTotal = Object.values(summary.gram || {}).reduce((a,b)=>a+b,0);
    sumEl.innerHTML = `
      <span style="color:#ffd966">⭐ Итого: <b>${starsTotal.toFixed(2)}</b></span>
      <span style="color:#6ee7a7">💎 Итого: <b>${gramTotal.toFixed(2)}</b></span>`;

    const list = document.getElementById('transactions-list');
    if (!items.length) {
      list.innerHTML = '<p style="color:var(--text-dim);text-align:center;padding:20px">Операций нет</p>';
      return;
    }
    const kindTitles = {
      stars_topup:'Пополнение звёзд', stars_gift:'Подарок звёзд',
      stars_receive:'Получены звёзды', admin_stars_add:'Начислено админом',
      nft_buy:'Покупка NFT', nft_sell:'Продажа NFT',
      nft_transfer_fee:'Комиссия за перевод', gram_transfer:'Перевод грамов',
      gram_receive:'Получены грамы', stars_withdraw:'Конвертация в грамы',
      admin_premium_grant:'Premium от админа', donation_buy:'Покупка в магазине',
      admin_gram_add: 'Начислено TON админом'
    };
    const symbols = {stars:'⭐', gram:'💎', premium:'⭐'};
    const icons = {nft_buy:'🖼', nft_sell:'🖼', nft_transfer_fee:'📤',
      stars_topup:'➕', stars_gift:'🎁', admin_stars_add:'🎁',
      gram_transfer:'💸', gram_receive:'💸', donation_buy:'🎁', admin_gram_add: '💎'};
    list.innerHTML = items.map(t => {
      const plus = t.amount > 0;
      const title = kindTitles[t.kind] || t.kind;
      const sym = symbols[t.currency] || '';
      const related = t.related_username ? ` · @${t.related_username}` : '';
      const abs = Math.abs(t.amount);
      const formatted = t.currency === 'gram' ? abs.toFixed(2) : abs;
      return `<div class="tx-row">
        <div class="tx-icon ${plus ? 'plus' : 'minus'}">${icons[t.kind] || (plus ? '⬆' : '⬇')}</div>
        <div class="tx-info">
          <div class="tx-title">${escape(title)}</div>
          <div class="tx-meta">${escape(t.note || '')}${related} · ${new Date(t.created_at).toLocaleString()}</div>
        </div>
        <div class="tx-amount ${plus ? 'plus' : 'minus'}">${plus ? '+' : '−'}${formatted} ${sym}</div>
      </div>`;
    }).join('');
  } catch (e) { alert(e.message); }
}

async function openDonations() {
  await refreshMe();
  document.getElementById('don-balance').textContent = me.stars_balance;
  const items = await api('/api/donations');
  const list = document.getElementById('donations-list');
  if (!items.length) {
    list.innerHTML = '<p style="color:var(--text-dim);text-align:center">Магазин пуст</p>';
  } else {
    list.innerHTML = items.map(it => {
      const affordable = me.stars_balance >= it.price_stars;
      const owned = it.code === 'scam_badge' && me.scam_badge;
      return `<div class="donation-item">
        <div class="icon">${it.icon}</div>
        <div class="info">
          <div class="title">${escape(it.title)}</div>
          <div class="desc">${escape(it.description)}</div>
          <div class="price">⭐ ${it.price_stars}</div>
        </div>
        <button onclick="buyDonation('${it.code}')" ${(!affordable||owned)?'disabled':''}>${owned?'Куплено':(affordable?'Купить':'Мало ⭐')}</button>
      </div>`;
    }).join('');
  }
  openModal('donations-modal');
}
async function buyDonation(code) {
  if (!confirm('Купить этот товар?')) return;
  try {
    const r = await api('/api/donations/buy', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({item_code: code})
    });
    await refreshMe();
    await loadUsers();
    alert('✅ Куплено! Баланс: ' + r.balance + ' ⭐');
    openDonations();
  } catch (e) { alert(e.message); }
}

async function openMyNFTs() {
  try {
    const items = await api('/api/my-nfts');
    const list = document.getElementById('my-nfts-list');
    if (!items.length) {
      list.innerHTML = '<p style="color:var(--text-dim);text-align:center">Нет NFT. Попроси админа выдать.</p>';
    } else {
      const wornId = me.worn_nft?.id;
      list.innerHTML = items.map(it => {
        const isWorn = wornId === it.id;
        const saleBadge = it.for_sale
          ? `<div style="color:#ffd966;font-size:12px;margin-top:4px">💰 на продаже за ${it.sale_price} ⭐</div>`
          : '';
        return `<div class="my-nft-card ${isWorn ? 'worn' : ''}">
          <img src="${safeUrl(it.nft.image_url)}">
          <div class="info">
            <div class="name">${escape(it.nft.name)} <span style="color:var(--text-dim)">#${it.serial}</span></div>
            <div class="meta">${it.nft.collection ? escape(it.nft.collection) + ' · ' : ''}цена: ${it.price} ⭐</div>
            ${saleBadge}
          </div>
          <div class="actions">
            <button class="wear" onclick="toggleWear(${it.id}, ${isWorn})">${isWorn ? 'Снять' : 'Носить'}</button>
            ${it.for_sale
              ? `<button class="sale" onclick="cancelSale(${it.id})">Снять с продажи</button>`
              : `<button class="sale" onclick="openSell(${it.id})">Продать</button>`}
            <button class="transfer" onclick="openTransfer(${it.id})">Передать (25⭐)</button>
          </div>
        </div>`;
      }).join('');
    }
    openModal('my-nfts-modal');
  } catch (e) { alert(e.message); }
}
async function toggleWear(itemId, isWorn) {
  try {
    if (isWorn) await api('/api/my-nfts/wear', {method:'DELETE'});
    else await api(`/api/my-nfts/${itemId}/wear`, {method:'POST'});
    await refreshMe();
    await loadUsers();
    openMyNFTs();
  } catch (e) { alert(e.message); }
}
function openSell(itemId) {
  sellItemId = itemId;
  document.getElementById('sell-price').value = '100';
  openModal('sell-nft-modal');
}
async function confirmSell() {
  const price = parseInt(document.getElementById('sell-price').value);
  if (!price || price < 1) return alert('Цена должна быть ≥ 1');
  try {
    await api(`/api/my-nfts/${sellItemId}/sale`, {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({price})
    });
    closeModal('sell-nft-modal');
    openMyNFTs();
  } catch (e) { alert(e.message); }
}
async function cancelSale(itemId) {
  try {
    await api(`/api/my-nfts/${itemId}/sale`, {method:'DELETE'});
    openMyNFTs();
  } catch (e) { alert(e.message); }
}
function openTransfer(itemId) {
  transferItemId = itemId;
  document.getElementById('transfer-username').value = '';
  openModal('transfer-nft-modal');
}
async function confirmTransfer() {
  const username = document.getElementById('transfer-username').value.trim();
  if (!username) return alert('Введи ЮЗ');
  if (me.stars_balance < 25) return alert('Недостаточно звёзд для комиссии (нужно 25 ⭐)');
  try {
    await api(`/api/my-nfts/${transferItemId}/transfer`, {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({to_username: username})
    });
    closeModal('transfer-nft-modal');
    alert(`✅ NFT передан @${username.replace(/^@/, '')} (комиссия 25 ⭐)`);
    await refreshMe();
    await loadUsers();
    openMyNFTs();
  } catch (e) { alert(e.message); }
}
async function openMarketplace() {
  try {
    const items = await api('/api/nft-marketplace');
    const list = document.getElementById('marketplace-list');
    if (!items.length) {
      list.innerHTML = '<p style="color:var(--text-dim);text-align:center">Витрина пуста</p>';
    } else {
      list.innerHTML = items.map(it => `
        <div class="market-card">
          <img src="${safeUrl(it.nft.image_url)}">
          <div class="info">
            <div class="name">${escape(it.nft.name)} <span style="color:var(--text-dim)">#${it.serial}</span></div>
            <div class="meta">продавец: @${it.owner.username}${it.nft.collection ? ' · ' + escape(it.nft.collection) : ''}</div>
          </div>
          <div>
            <div class="price">⭐ ${it.sale_price}</div>
            <button ${it.is_mine ? 'disabled' : ''} onclick="buyNFT(${it.id})" style="margin-top:6px;font-size:12px;padding:6px 12px">${it.is_mine ? 'Ваш' : 'Купить'}</button>
          </div>
        </div>`).join('');
    }
    openModal('marketplace-modal');
  } catch (e) { alert(e.message); }
}
async function buyNFT(itemId) {
  if (!confirm('Купить этот NFT?')) return;
  try {
    await api(`/api/nft-marketplace/${itemId}/buy`, {method:'POST'});
    alert('✅ NFT куплен');
    await refreshMe();
    await loadUsers();
    openMarketplace();
  } catch (e) { alert(e.message); }
}

function openPremium() {
  const benefits = [
    '⭐ Бейдж Premium рядом с именем',
    '🎨 6 цветов имени на выбор',
    '🌈 Анимированная рамка аватарки',
    '😎 12 эксклюзивных эмодзи-статусов',
    '📜 До 5000 сообщений в истории',
    '🚀 Приоритет в поиске',
  ];
  document.getElementById('premium-benefits').innerHTML = benefits.map(b => `• ${b}`).join('<br>');
  const cur = document.getElementById('premium-current');
  cur.textContent = me.is_premium ? `Сейчас активно до ${new Date(me.premium_until).toLocaleDateString()}` : '';
  openModal('premium-modal');
}
async function buyPremium() {
  const months = parseInt(document.getElementById('premium-months').value);
  try {
    await api('/api/premium/buy', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({months})
    });
    await refreshMe();
    closeModal('premium-modal');
    renderPremiumBlock(me);
    await loadUsers();
    alert('Premium активирован!');
  } catch (e) { alert(e.message); }
}
function renderPremiumBlock(u) {
  const status = document.getElementById('me-premium-status');
  const customizeBtn = document.getElementById('me-customize-btn');
  if (u.is_premium) {
    const until = new Date(u.premium_until).toLocaleDateString();
    status.innerHTML = `⭐ <b>Premium активен</b> до ${until}`;
    customizeBtn.style.display = 'inline-block';
  } else {
    status.innerHTML = 'Обычный аккаунт. Оформи Premium, чтобы получить эксклюзивные фишки.';
    customizeBtn.style.display = 'none';
  }
}
const PREMIUM_COLORS = ['ocean','sunset','forest','neon','candy','gold'];
const PREMIUM_EMOJI = ['🚀','🔥','💎','👑','⚡','🌊','🎯','🦋','🌟','🍀','🎨','🦅'];
function openPremiumCustomize() {
  selectedColor = null; selectedEmoji = null;
  const grid = document.getElementById('color-grid');
  grid.innerHTML = ['default', ...PREMIUM_COLORS].map(c => {
    const cls = c === 'default' ? '' : `name-${c}`;
    const label = c === 'default' ? 'обычный' : c;
    return `<div onclick="pickColor('${c}', this)" data-color="${c}" style="border-color:${me.premium_color===c?'var(--accent)':'transparent'}">
      <span class="${cls}" style="font-size:13px">${label}</span></div>`;
  }).join('');
  const eg = document.getElementById('emoji-grid');
  eg.innerHTML = ['', ...PREMIUM_EMOJI].map(e => {
    const label = e || '—';
    return `<div onclick="pickEmoji('${e}', this)" data-emoji="${e}" style="border-color:${(me.premium_emoji_status||'')===e?'var(--accent)':'transparent'}">${label}</div>`;
  }).join('');
  openModal('premium-customize-modal');
}
function pickColor(c, el) {
  selectedColor = c;
  document.querySelectorAll('#color-grid > div').forEach(d => d.style.borderColor = 'transparent');
  el.style.borderColor = 'var(--accent)';
}
function pickEmoji(e, el) {
  selectedEmoji = e;
  document.querySelectorAll('#emoji-grid > div').forEach(d => d.style.borderColor = 'transparent');
  el.style.borderColor = 'var(--accent)';
}
async function savePremiumStyle() {
  const color = selectedColor || me.premium_color;
  const emoji = selectedEmoji !== null ? selectedEmoji : me.premium_emoji_status;
  try {
    await api('/api/premium/customize', {
      method:'PATCH', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({color, emoji_status: emoji || null})
    });
    await refreshMe();
    closeModal('premium-customize-modal');
    await loadUsers();
    if (document.getElementById('profile-edit-modal').classList.contains('show')) {
      document.getElementById('pe-name-display').innerHTML = renderName(me.id);
    }
  } catch (e) { alert(e.message); }
}

function closeModal(id) { document.getElementById(id).classList.remove('show'); }
function openModal(id) { document.getElementById(id).classList.add('show'); }

async function openUserProfile(uid) {
  const u = await api('/api/users/' + uid);
  cacheUser(u);
  document.getElementById('pv-avatar').src = safeUrl(u.avatar_thumb_url);
  document.getElementById('pv-name').innerHTML = renderName(u.id);
  let sub = '@' + u.username;
  if (u.is_creator) sub += ' · Создатель Missgram';
  else if (u.is_admin) sub += ' · Админ';
  if (u.secondary_username) sub += ` · ${u.secondary_username}`;
  document.getElementById('pv-username').textContent = sub;
  document.getElementById('pv-bio').textContent = u.bio || 'Без описания';
  document.getElementById('pv-message-btn').onclick = () => {
    closeModal('profile-view-modal');
    openDirect(u.id);
  };
  openModal('profile-view-modal');
}
async function openMyProfile() {
  const u = await refreshMe();
  document.getElementById('pe-avatar').src = safeUrl(u.avatar_thumb_url);
  document.getElementById('pe-name-display').innerHTML = renderName(u.id);
  let sub = '@' + u.username;
  if (u.secondary_username) sub += ` · ${u.secondary_username}`;
  document.getElementById('pe-username').textContent = sub;
  document.getElementById('pe-bio').value = u.bio || '';
  renderPremiumBlock(u);
  openModal('profile-edit-modal');
}
async function saveProfile() {
  const bio = document.getElementById('pe-bio').value.trim();
  await api('/api/me/profile', {
    method:'PATCH', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({bio})
  });
  await refreshMe();
  closeModal('profile-edit-modal');
  await loadUsers();
}
document.getElementById('me-btn').onclick = openMyProfile;
document.getElementById('avatar-input').onchange = async (e) => {
  const f = e.target.files[0]; if (!f) return;
  const fd = new FormData(); fd.append('file', f);
  try {
    const r = await api('/api/me/avatar', {method:'POST', body: fd});
    await refreshMe();
    document.getElementById('pe-avatar').src = safeUrl(r.avatar_thumb_url);
    await loadUsers();
  } catch (err) { alert('Ошибка: ' + err.message); }
  e.target.value = '';
};

function createChannel() {
  document.getElementById('cc-title').value = '';
  document.getElementById('cc-desc').value = '';
  document.getElementById('cc-slug').value = '';
  openModal('create-channel-modal');
}
async function doCreateChannel() {
  const title = document.getElementById('cc-title').value.trim();
  const description = document.getElementById('cc-desc').value.trim();
  const slug = document.getElementById('cc-slug').value.trim() || null;
  if (!title) return alert('Введи название');
  try {
    const c = await api('/api/channels', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({title, description, public_slug: slug})
    });
    closeModal('create-channel-modal');
    await loadChats();
    openChat(c.id, c.title, c);
  } catch (e) { alert('Не удалось: ' + e.message); }
}
async function joinCurrentChannel() {
  if (!currentChat) return;
  try {
    const c = await api(`/api/chats/${currentChat}/join`, {method:'POST'});
    await loadChats();
    openChat(c.id, c.title, c);
  } catch (e) { alert('Не удалось: ' + e.message); }
}
async function openChannelSettings() {
  if (!currentChatData || !currentChatData.is_channel) return;
  await renderMembers();
  await renderInvites();
  openModal('channel-settings-modal');
}
async function renderMembers() {
  const members = await api(`/api/chats/${currentChat}/members`);
  const isOwner = currentChatData.my_role === 'owner';
  document.getElementById('members-list').innerHTML = members.map(m => {
    const roleBadge = `<span class="role-badge ${m.role}">${m.role}</span>`;
    let controls = '';
    if (isOwner && m.role !== 'owner') {
      const opt = (v, label) => `<option value="${v}" ${m.role===v?'selected':''}>${label}</option>`;
      controls = `<select onchange="setMemberRole(${m.user_id}, this.value)">${opt('subscriber','подписчик')}${opt('admin','админ')}</select>
        <button class="kick" onclick="kickMember(${m.user_id})">Исключить</button>`;
    }
    return `<div class="member-row">
      ${avatarImg(m.user_id)}
      <div class="name">${renderName(m.user_id)}<br><span style="font-size:12px;color:var(--text-dim)">@${m.username}</span></div>
      ${roleBadge}${controls}
    </div>`;
  }).join('') || '<p style="color:var(--text-dim)">Пусто</p>';
}
async function setMemberRole(uid, role) {
  try {
    await api(`/api/chats/${currentChat}/members/${uid}/role`, {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({role})
    });
    openChannelSettings();
  } catch (e) { alert(e.message); }
}
async function kickMember(uid) {
  if (!confirm('Исключить участника?')) return;
  try {
    await api(`/api/chats/${currentChat}/members/${uid}`, {method:'DELETE'});
    openChannelSettings();
    await refreshChatMeta();
  } catch (e) { alert(e.message); }
}
async function renderInvites() {
  const invites = await api(`/api/chats/${currentChat}/invites`);
  document.getElementById('invites-list').innerHTML = invites.map(i => {
    const status = i.is_active
      ? `<span class="status active">активна${i.max_uses?` · ${i.uses}/${i.max_uses}`:''}${i.expires_at?` · до ${new Date(i.expires_at).toLocaleDateString()}`:''}</span>`
      : `<span class="status inactive">${i.is_revoked?'отозвана':'истекла'}</span>`;
    const fullUrl = location.origin + i.url;
    return `<div class="invite-row">
      <code title="${fullUrl}">${fullUrl}</code>${status}
      <button onclick="copyText('${fullUrl}')">Копировать</button>
      ${i.is_active?`<button class="danger" onclick="revokeInvite(${i.id})">Отозвать</button>`:''}
    </div>`;
  }).join('') || '<p style="color:var(--text-dim);font-size:13px">Нет ссылок</p>';
}
async function createInvite() {
  const hours = parseInt(document.getElementById('inv-hours').value) || null;
  const uses = parseInt(document.getElementById('inv-uses').value) || null;
  try {
    await api(`/api/chats/${currentChat}/invites`, {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({expires_hours: hours, max_uses: uses})
    });
    document.getElementById('inv-hours').value = '';
    document.getElementById('inv-uses').value = '';
    await renderInvites();
  } catch (e) { alert(e.message); }
}
async function revokeInvite(id) {
  if (!confirm('Отозвать ссылку?')) return;
  await api(`/api/chats/${currentChat}/invites/${id}`, {method:'DELETE'});
  await renderInvites();
}

async function handleJoinLink() {
  const m = location.pathname.match(/^\/join\/([^/]+)$/);
  if (!m) return;
  const tok = m[1];
  try {
    const info = await api('/api/invites/' + tok);
    document.getElementById('inv-title').textContent = info.chat.title;
    document.getElementById('inv-desc').textContent = info.chat.description || '';
    document.getElementById('invite-banner').classList.add('show');
    window.__inviteToken = tok;
    history.replaceState({}, '', '/static/index.html');
  } catch (e) {
    alert('Инвайт недействителен: ' + e.message);
    history.replaceState({}, '', '/static/index.html');
  }
}
async function acceptInvite() {
  const tok = window.__inviteToken;
  if (!tok) return;
  try {
    const c = await api(`/api/invites/${tok}/accept`, {method:'POST'});
    document.getElementById('invite-banner').classList.remove('show');
    await loadChats();
    openChat(c.id, c.title, c);
  } catch (e) { alert(e.message); }
}

document.getElementById('channel-search').oninput = (e) => {
  clearTimeout(channelSearchTimer);
  const q = e.target.value.trim();
  const box = document.getElementById('channel-search-results');
  if (!q) { box.innerHTML = ''; return; }
  channelSearchTimer = setTimeout(async () => {
    try {
      const chans = await api('/api/channels/public?q=' + encodeURIComponent(q));
      box.innerHTML = chans.map(c => `
        <div class="user-item" onclick="openChannelBySlug('${c.public_slug}')">
          <div class="avatar" style="display:flex;align-items:center;justify-content:center;font-size:16px">📢</div>
          <div class="name">${renderChatTitle(c)}<div class="sub">${c.member_count} подп.</div></div>
        </div>`).join('') || '<div style="padding:8px 16px;color:var(--text-dim);font-size:13px">Ничего не найдено</div>';
    } catch {}
  }, 300);
};
async function openChannelBySlug(slug) {
  try {
    const c = await api('/api/channels/by-slug/' + slug);
    document.getElementById('channel-search').value = '';
    document.getElementById('channel-search-results').innerHTML = '';
    openChat(c.id, c.title, c);
  } catch (e) { alert(e.message); }
}

function toggleSidebar(open) {
  document.querySelector('aside').classList.toggle('open', open);
  document.getElementById('sidebar-overlay').classList.toggle('show', open);
}
function toggleTheme() {
  const cur = document.documentElement.getAttribute('data-theme') || 'dark';
  const next = cur === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('theme', next);
  document.getElementById('theme-toggle').textContent = next === 'dark' ? '🌙' : '☀️';
}
const savedTheme = localStorage.getItem('theme') || 'dark';
document.documentElement.setAttribute('data-theme', savedTheme);
document.getElementById('theme-toggle').textContent = savedTheme === 'dark' ? '🌙' : '☀️';

window.addEventListener('resize', () => {
  if (window.innerWidth > 768) toggleSidebar(false);
});

setInterval(updateBell, 30000);
if (token) init();
</script>
</body>
</html>
