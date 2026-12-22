/* Legal assistant (demo): local knowledge base, no API keys, browser-only storage. */
(function () {
  "use strict";

  var root = document.getElementById("assistant");
  if (!root) return;

  var lang = document.documentElement.lang === "en" ? "en" : "ar";
  var cfg = {
    phone: root.dataset.phone || "",
    phoneDisplay: root.dataset.phoneDisplay || root.dataset.phone || "",
    phone2: root.dataset.phone2 || "",
    phone2Display: root.dataset.phone2Display || root.dataset.phone2 || "",
    wa: root.dataset.wa || "",
    email: root.dataset.email || "",
  };

  var panel = document.getElementById("assistant-panel");
  var log = document.getElementById("assistant-log");
  var options = document.getElementById("assistant-options");
  var fab = document.getElementById("assistant-fab");
  var closeBtn = document.getElementById("assistant-close");
  var inline = !!panel && panel.getAttribute("data-inline") === "true";
  var lastFocus = null;
  var KB = null;
  var ENDPOINT = (root.dataset.endpoint || "").trim();
  var state = { topic: null, step: 0, answers: [], done: false };

  var storeKey = "almahfuz-assistant-" + lang;

  function t(k) {
    return (KB && KB.ui[lang][k]) || "";
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function bubble(who, text) {
    var row = el("div", "msg msg-" + who);
    var b = el("div", "bubble");
    b.textContent = text;
    row.appendChild(b);
    log.appendChild(row);
    log.scrollTop = log.scrollHeight;
    return row;
  }

  function block(title, items, cls) {
    if (!items || !items.length) return;
    var wrap = el("div", "msg msg-bot");
    var b = el("div", "bubble " + (cls || ""));
    b.appendChild(el("h4", null, title));
    var ul = el("ul");
    items.forEach(function (x) {
      ul.appendChild(el("li", null, x));
    });
    b.appendChild(ul);
    wrap.appendChild(b);
    log.appendChild(wrap);
    log.scrollTop = log.scrollHeight;
  }

  function chipRow(list, onPick) {
    options.innerHTML = "";
    list.forEach(function (item) {
      var b = el("button", "chip", typeof item === "string" ? item : item.label);
      b.type = "button";
      b.addEventListener("click", function () {
        onPick(typeof item === "string" ? item : item.value);
      });
      options.appendChild(b);
    });
  }

  function save() {
    try {
      localStorage.setItem(storeKey, JSON.stringify(state));
    } catch (err) {
      /* storage may be unavailable; the conversation still works */
    }
  }

  function topicById(id) {
    return (KB.topics || []).filter(function (x) {
      return x.id === id;
    })[0];
  }

  function start() {
    if (!KB) return;
    state = { topic: null, step: 0, answers: [], done: false };
    log.innerHTML = "";
    bubble("bot", t("greeting"));
    var items = KB.topics.map(function (tp) {
      return { label: tp[lang], value: tp.id };
    });
    var wrap = el("div", "msg msg-bot");
    wrap.appendChild(el("div", "bubble bubble-plain", t("choose")));
    log.appendChild(wrap);
    chipRow(items, function (id) {
      chooseTopic(id);
    });
    save();
  }

  function chooseTopic(id) {
    var tp = topicById(id);
    if (!tp) return;
    state.topic = id;
    state.step = 0;
    state.answers = [];
    state.done = false;
    bubble("user", tp[lang]);
    askQuestion();
  }

  function askQuestion() {
    var tp = topicById(state.topic);
    var qs = tp.q[lang];
    if (state.step >= qs.length) {
      answer();
      return;
    }
    var q = qs[state.step];
    bubble("bot", q.t);
    chipRow(q.o, function (val) {
      state.answers.push({ q: q.t, a: val });
      bubble("user", val);
      state.step += 1;
      save();
      askQuestion();
    });
    save();
  }

  function answer() {
    var tp = topicById(state.topic);
    if (ENDPOINT) {
      remoteAnswer(tp);
      return;
    }
    renderAnswer(tp.answer[lang]);
  }

  /* production seam: set data-endpoint on #assistant to swap the local knowledge base
     for a real model endpoint. Expected response shape matches the local answer object. */
  function remoteAnswer(tp) {
    var payload = { topic: tp.id, lang: lang, answers: state.answers };
    fetch(ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    })
      .then(function (r) { return r.json(); })
      .then(function (data) { renderAnswer(data); })
      .catch(function () { renderAnswer(tp.answer[lang]); });
  }

  function renderAnswer(a) {
    state.done = true;
    bubble("bot", a.summary);
    block(t("points"), a.points);
    block(t("steps"), a.steps);
    var src = el("div", "msg msg-bot");
    var box = el("div", "bubble bubble-source");
    box.appendChild(el("h4", null, t("source")));
    var p = el("p");
    p.appendChild(el("strong", null, a.law[lang]));
    box.appendChild(p);
    var link = el("a", "src-link", a.law.url);
    link.href = a.law.url;
    link.target = "_blank";
    link.rel = "noopener";
    link.dir = "ltr";
    box.appendChild(link);
    src.appendChild(box);
    log.appendChild(src);
    log.scrollTop = log.scrollHeight;

    var note = el("div", "msg msg-bot");
    note.appendChild(el("div", "bubble bubble-note", t("note")));
    log.appendChild(note);

    chipRow(
      [
        { label: t("consult_btn"), value: "consult" },
        { label: t("again"), value: "again" },
      ],
      function (v) {
        if (v === "consult") {
          consult();
        } else {
          start();
        }
      }
    );
    save();
  }

  function summaryText() {
    var tp = topicById(state.topic);
    var c = KB.consult[lang];
    var lines = [c.summary_label + ":"];
    lines.push((lang === "en" ? "Topic: " : "نوع الموضوع: ") + (tp ? tp[lang] : ""));
    state.answers.forEach(function (x) {
      lines.push("- " + x.q + " " + x.a);
    });
    return lines.join("\n");
  }

  function consult() {
    var c = KB.consult[lang];
    bubble("bot", c.title);
    var wrap = el("div", "msg msg-bot");
    var card = el("div", "bubble bubble-consult");
    card.appendChild(el("p", null, c.body));
    var wa = el("a", "btn btn-gold btn-sm", c.wa);
    wa.href = "https://wa.me/" + cfg.wa + "?text=" + encodeURIComponent(summaryText());
    wa.target = "_blank";
    wa.rel = "noopener";
    card.appendChild(wa);
    var tel = el("a", "btn btn-outline btn-sm");
    tel.appendChild(document.createTextNode(c.call + " "));
    var num1 = el("bdi", null, cfg.phoneDisplay);
    num1.dir = "ltr";
    tel.appendChild(num1);
    tel.href = "tel:" + cfg.phone.replace(/[^\d+]/g, "");
    card.appendChild(tel);
    if (cfg.phone2) {
      var tel2 = el("a", "btn btn-outline btn-sm");
      var num2 = el("bdi", null, cfg.phone2Display);
      num2.dir = "ltr";
      tel2.appendChild(num2);
      tel2.href = "tel:" + cfg.phone2.replace(/[^\d+]/g, "");
      card.appendChild(tel2);
    }
    var mail = el("a", "btn btn-outline btn-sm", c.email);
    mail.href =
      "mailto:" +
      cfg.email +
      "?subject=" +
      encodeURIComponent(lang === "en" ? "Paid consultation request" : "طلب استشارة مدفوعة") +
      "&body=" +
      encodeURIComponent(summaryText());
    card.appendChild(mail);
    var sum = el("pre", "summary-box", summaryText());
    card.appendChild(sum);
    wrap.appendChild(card);
    log.appendChild(wrap);
    log.scrollTop = log.scrollHeight;
    chipRow([{ label: t("restart"), value: "again" }], function () {
      start();
    });
    save();
  }

  function open() {
    if (!panel) return;
    lastFocus = document.activeElement;
    panel.hidden = false;
    root.classList.add("is-open");
    if (fab) fab.setAttribute("aria-expanded", "true");
    if (!log.childElementCount) start();
    log.scrollTop = log.scrollHeight;
    var first = closeBtn || options.querySelector("button") || log.querySelector("button");
    if (first && first.focus) first.focus({ preventScroll: true });
  }

  function close() {
    if (!panel) return;
    panel.hidden = true;
    root.classList.remove("is-open");
    if (fab) {
      fab.setAttribute("aria-expanded", "false");
      (lastFocus && lastFocus.focus ? lastFocus : fab).focus({ preventScroll: true });
    }
  }

  if (inline) {
    /* the assistant page shows the conversation in place, no card over the page */
    open();
  } else {
    if (fab) {
      fab.addEventListener("click", function () {
        if (panel && panel.hidden) open();
        else close();
      });
    }
    if (closeBtn) closeBtn.addEventListener("click", close);
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && panel && !panel.hidden) close();
    });
    /* a click anywhere outside the popup closes it */
    document.addEventListener("pointerdown", function (e) {
      if (!panel || panel.hidden) return;
      if (root.contains(e.target)) return;
      close();
    });
  }

  fetch("/almahfuz-law/assets/data/kb.json")
    .then(function (r) {
      return r.json();
    })
    .then(function (data) {
      KB = data;
      var saved = null;
      try {
        saved = JSON.parse(localStorage.getItem(storeKey) || "null");
      } catch (err) {
        saved = null;
      }
      if (saved && saved.topic && topicById(saved.topic)) {
        state = saved;
      }
      if (!log.childElementCount) start();
    })
    .catch(function () {
      /* if the knowledge base cannot load, the button stays inert rather than guessing */
      if (fab) {
        fab.disabled = true;
        fab.title = lang === "en" ? "Assistant unavailable" : "المساعد غير متاح";
      }
      if (log && !log.childElementCount) {
        bubble("bot", lang === "en"
          ? "The assistant could not load its knowledge base right now. Please reload the page, or contact the office directly on the numbers in the footer."
          : "المساعد مش قادر يحمّل قاعدة المعلومات دلوقتي. جرّب تحديث الصفحة، أو تواصل مع المكتب مباشرة على الأرقام اللي في الفوتر.");
      }
    });
})();
