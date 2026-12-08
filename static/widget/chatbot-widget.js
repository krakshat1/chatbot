(function () {
  'use strict';

  var cfg = window.ChatbotConfig || {};
  var API_URL    = cfg.apiUrl      || '/api/chat/';
  var BOT_NAME   = cfg.botName     || 'Assistant';
  var PRIMARY    = cfg.primaryColor || '#6366f1';
  var WELCOME    = cfg.welcomeMsg   || 'Hi! How can I help you today?';
  var POSITION   = cfg.position     || 'right'; // 'right' or 'left'

  // ── Inject styles ────────────────────────────────────────────────────────────
  var style = document.createElement('style');
  style.textContent = [
    '#cb-widget *{box-sizing:border-box;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:0}',
    '#cb-btn{position:fixed;bottom:24px;' + POSITION + ':24px;width:56px;height:56px;border-radius:50%;background:' + PRIMARY + ';border:none;cursor:pointer;box-shadow:0 4px 16px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center;z-index:9999;transition:transform .2s}',
    '#cb-btn:hover{transform:scale(1.08)}',
    '#cb-btn svg{width:26px;height:26px;fill:#fff}',
    '#cb-box{position:fixed;bottom:92px;' + POSITION + ':24px;width:360px;max-height:520px;border-radius:16px;background:#fff;box-shadow:0 8px 32px rgba(0,0,0,.18);display:none;flex-direction:column;z-index:9998;overflow:hidden}',
    '#cb-box.open{display:flex}',
    '#cb-head{background:' + PRIMARY + ';padding:14px 16px;display:flex;align-items:center;gap:10px}',
    '#cb-head .cb-avatar{width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,.25);display:flex;align-items:center;justify-content:center;font-size:18px}',
    '#cb-head .cb-info h4{color:#fff;font-size:15px;font-weight:600}',
    '#cb-head .cb-info span{color:rgba(255,255,255,.8);font-size:12px}',
    '#cb-head .cb-close{margin-left:auto;background:none;border:none;cursor:pointer;color:#fff;font-size:20px;line-height:1;opacity:.8}',
    '#cb-head .cb-close:hover{opacity:1}',
    '#cb-msgs{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:10px;background:#f8f9fb}',
    '.cb-msg{max-width:80%;padding:10px 14px;border-radius:12px;font-size:14px;line-height:1.5;word-break:break-word}',
    '.cb-msg.bot{background:#fff;color:#1a1a2e;border-bottom-left-radius:4px;box-shadow:0 1px 4px rgba(0,0,0,.08);align-self:flex-start}',
    '.cb-msg.user{background:' + PRIMARY + ';color:#fff;border-bottom-right-radius:4px;align-self:flex-end}',
    '.cb-typing{display:flex;gap:5px;align-items:center;padding:10px 14px;background:#fff;border-radius:12px;border-bottom-left-radius:4px;align-self:flex-start;box-shadow:0 1px 4px rgba(0,0,0,.08)}',
    '.cb-typing span{width:7px;height:7px;background:#aaa;border-radius:50%;animation:cb-bounce .9s infinite}',
    '.cb-typing span:nth-child(2){animation-delay:.15s}',
    '.cb-typing span:nth-child(3){animation-delay:.3s}',
    '@keyframes cb-bounce{0%,80%,100%{transform:translateY(0)}40%{transform:translateY(-6px)}}',
    '#cb-footer{padding:12px;border-top:1px solid #eee;display:flex;gap:8px;background:#fff}',
    '#cb-input{flex:1;border:1px solid #e0e0e0;border-radius:24px;padding:9px 16px;font-size:14px;outline:none;transition:border-color .2s}',
    '#cb-input:focus{border-color:' + PRIMARY + '}',
    '#cb-send{width:38px;height:38px;border-radius:50%;background:' + PRIMARY + ';border:none;cursor:pointer;display:flex;align-items:center;justify-content:center;flex-shrink:0;transition:opacity .2s}',
    '#cb-send:hover{opacity:.85}',
    '#cb-send svg{width:16px;height:16px;fill:#fff}',
    '#cb-confidence{font-size:11px;color:#aaa;text-align:right;margin-top:2px}',
    '@media(max-width:400px){#cb-box{width:calc(100vw - 32px);' + POSITION + ':16px}#cb-btn{' + POSITION + ':16px}}',
  ].join('');
  document.head.appendChild(style);

  // ── Build DOM ────────────────────────────────────────────────────────────────
  var btn = document.createElement('button');
  btn.id = 'cb-btn';
  btn.setAttribute('aria-label', 'Open chat');
  btn.innerHTML = '<svg viewBox="0 0 24 24"><path d="M20 2H4a2 2 0 0 0-2 2v18l4-4h14a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2z"/></svg>';

  var box = document.createElement('div');
  box.id = 'cb-box';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-label', BOT_NAME + ' chat');
  box.innerHTML =
    '<div id="cb-head">' +
      '<div class="cb-avatar">🤖</div>' +
      '<div class="cb-info"><h4>' + BOT_NAME + '</h4><span>AI-powered assistant</span></div>' +
      '<button class="cb-close" aria-label="Close chat">✕</button>' +
    '</div>' +
    '<div id="cb-msgs" role="log" aria-live="polite"></div>' +
    '<div id="cb-footer">' +
      '<input id="cb-input" type="text" placeholder="Type a message..." autocomplete="off" maxlength="500"/>' +
      '<button id="cb-send" aria-label="Send"><svg viewBox="0 0 24 24"><path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/></svg></button>' +
    '</div>';

  document.body.appendChild(btn);
  document.body.appendChild(box);

  // ── State ────────────────────────────────────────────────────────────────────
  var sessionId = 'cb-' + Math.random().toString(36).slice(2);
  var msgs   = box.querySelector('#cb-msgs');
  var input  = box.querySelector('#cb-input');
  var isOpen = false;

  // ── Helpers ──────────────────────────────────────────────────────────────────
  function addMsg(text, role, confidence) {
    var el = document.createElement('div');
    el.className = 'cb-msg ' + role;
    el.textContent = text;
    msgs.appendChild(el);
    if (role === 'bot' && confidence !== undefined && confidence < 0.7) {
      var conf = document.createElement('div');
      conf.className = 'cb-confidence';
      conf.textContent = 'Confidence: ' + Math.round(confidence * 100) + '%';
      msgs.appendChild(conf);
    }
    msgs.scrollTop = msgs.scrollHeight;
    return el;
  }

  function showTyping() {
    var el = document.createElement('div');
    el.className = 'cb-typing';
    el.innerHTML = '<span></span><span></span><span></span>';
    msgs.appendChild(el);
    msgs.scrollTop = msgs.scrollHeight;
    return el;
  }

  function toggleChat() {
    isOpen = !isOpen;
    box.classList.toggle('open', isOpen);
    btn.innerHTML = isOpen
      ? '<svg viewBox="0 0 24 24"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z" fill="#fff"/></svg>'
      : '<svg viewBox="0 0 24 24"><path d="M20 2H4a2 2 0 0 0-2 2v18l4-4h14a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2z"/></svg>';
    if (isOpen) {
      input.focus();
      if (msgs.children.length === 0) addMsg(WELCOME, 'bot');
    }
  }

  function sendMessage() {
    var text = input.value.trim();
    if (!text) return;

    addMsg(text, 'user');
    input.value = '';
    input.disabled = true;

    var typingEl = showTyping();

    var body = JSON.stringify({ message: text, session_id: sessionId });
    fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: body,
    })
      .then(function (res) { return res.json(); })
      .then(function (data) {
        typingEl.remove();
        addMsg(data.response || 'Sorry, something went wrong.', 'bot', data.confidence);
      })
      .catch(function () {
        typingEl.remove();
        addMsg('Connection error. Please try again.', 'bot');
      })
      .finally(function () {
        input.disabled = false;
        input.focus();
      });
  }

  // ── Events ───────────────────────────────────────────────────────────────────
  btn.addEventListener('click', toggleChat);
  box.querySelector('.cb-close').addEventListener('click', toggleChat);

  box.querySelector('#cb-send').addEventListener('click', sendMessage);

  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && isOpen) toggleChat();
  });

})();
