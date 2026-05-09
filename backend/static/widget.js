(function () {
  // Auto-detect: backend is whichever host served this script.
  // siteId comes from the script's own ?siteId= query param.
  var SCRIPT = document.currentScript;
  var BACKEND = window.location.origin;
  var SITE_ID = null;

  try {
    if (SCRIPT && SCRIPT.src) {
      var u = new URL(SCRIPT.src);
      BACKEND = u.origin;
      SITE_ID = u.searchParams.get("siteId");
    }
  } catch (e) {}

  if (!SITE_ID) {
    console.error("[chatbot] Missing siteId in script URL. Use: <script src=\".../widget.js?siteId=YOUR_ID\">");
    return;
  }

  var SESSION_KEY = "chatbot_session_id_v1:" + SITE_ID;
  var CHAT_URL = BACKEND + "/sites/" + SITE_ID + "/chat";
  var HISTORY_URL = function (sid) { return CHAT_URL + "/" + sid; };

  var styles = `
    .cb-bubble{position:fixed;right:20px;bottom:20px;width:56px;height:56px;border-radius:50%;
      background:#2563eb;color:#fff;display:flex;align-items:center;justify-content:center;
      cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.2);font-size:26px;z-index:2147483646;
      font-family:system-ui,sans-serif;border:none}
    .cb-panel{position:fixed;right:20px;bottom:88px;width:340px;height:480px;background:#fff;
      border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,.2);display:none;flex-direction:column;
      overflow:hidden;z-index:2147483647;font-family:system-ui,sans-serif}
    .cb-panel.open{display:flex}
    .cb-header{background:#2563eb;color:#fff;padding:12px 14px;font-weight:600}
    .cb-msgs{flex:1;overflow-y:auto;padding:12px;background:#f8fafc}
    .cb-msg{margin:6px 0;padding:8px 10px;border-radius:10px;max-width:80%;font-size:14px;line-height:1.4;white-space:pre-wrap;word-wrap:break-word}
    .cb-msg.user{background:#2563eb;color:#fff;margin-left:auto;border-bottom-right-radius:2px}
    .cb-msg.bot{background:#e2e8f0;color:#0f172a;margin-right:auto;border-bottom-left-radius:2px}
    .cb-input-row{display:flex;border-top:1px solid #e2e8f0;background:#fff}
    .cb-input{flex:1;border:0;padding:12px;font-size:14px;outline:0;font-family:inherit}
    .cb-send{border:0;background:#2563eb;color:#fff;padding:0 16px;cursor:pointer;font-weight:600}
    .cb-send:disabled{background:#94a3b8;cursor:not-allowed}
    .cb-typing{font-style:italic;color:#64748b;font-size:13px;padding:4px 8px}
  `;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function init() {
    var style = document.createElement("style");
    style.textContent = styles;
    document.head.appendChild(style);

    var bubble = el("button", "cb-bubble");
    bubble.innerHTML = "&#128172;";
    bubble.title = "Chat with us";

    var panel = el("div", "cb-panel");
    var header = el("div", "cb-header", "Ask about this site");
    var msgs = el("div", "cb-msgs");
    var inputRow = el("div", "cb-input-row");
    var input = el("input", "cb-input");
    input.placeholder = "Type a question...";
    var send = el("button", "cb-send", "Send");

    inputRow.appendChild(input);
    inputRow.appendChild(send);
    panel.appendChild(header);
    panel.appendChild(msgs);
    panel.appendChild(inputRow);
    document.body.appendChild(bubble);
    document.body.appendChild(panel);

    function addMsg(role, content) {
      var m = el("div", "cb-msg " + (role === "user" ? "user" : "bot"), content);
      msgs.appendChild(m);
      msgs.scrollTop = msgs.scrollHeight;
      return m;
    }

    function setTyping(on) {
      var existing = msgs.querySelector(".cb-typing");
      if (on && !existing) {
        var t = el("div", "cb-typing", "Assistant is typing...");
        msgs.appendChild(t);
        msgs.scrollTop = msgs.scrollHeight;
      } else if (!on && existing) {
        existing.remove();
      }
    }

    bubble.addEventListener("click", function () {
      panel.classList.toggle("open");
      if (panel.classList.contains("open")) input.focus();
    });

    function getSessionId() {
      try { return localStorage.getItem(SESSION_KEY); } catch (e) { return null; }
    }
    function setSessionId(id) {
      try { localStorage.setItem(SESSION_KEY, id); } catch (e) {}
    }

    async function loadHistory() {
      var sid = getSessionId();
      if (!sid) {
        addMsg("bot", "Hi! Ask me anything about this website.");
        return;
      }
      try {
        var res = await fetch(HISTORY_URL(sid));
        if (!res.ok) {
          addMsg("bot", "Hi! Ask me anything about this website.");
          return;
        }
        var data = await res.json();
        if (!data.messages || !data.messages.length) {
          addMsg("bot", "Hi! Ask me anything about this website.");
          return;
        }
        data.messages.forEach(function (m) { addMsg(m.role, m.content); });
      } catch (e) {
        addMsg("bot", "Hi! Ask me anything about this website.");
      }
    }

    async function sendMessage() {
      var text = input.value.trim();
      if (!text) return;
      input.value = "";
      send.disabled = true;
      addMsg("user", text);
      setTyping(true);
      try {
        var res = await fetch(CHAT_URL, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: getSessionId(), message: text }),
        });
        var data = await res.json();
        setTyping(false);
        if (!res.ok) {
          addMsg("bot", "Sorry, something went wrong. Please try again.");
        } else {
          if (data.session_id) setSessionId(data.session_id);
          addMsg("bot", data.reply);
        }
      } catch (e) {
        setTyping(false);
        addMsg("bot", "Network error. Please try again.");
      }
      send.disabled = false;
      input.focus();
    }

    send.addEventListener("click", sendMessage);
    input.addEventListener("keydown", function (e) {
      if (e.key === "Enter") sendMessage();
    });

    loadHistory();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
