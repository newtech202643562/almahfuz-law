/* Al Mahfuz demo — navigation, motion, PWA wiring */
(function () {
  "use strict";

  /* ---------------------------------------------------------- demo bar height */
  function setDemoHeight() {
    var bar = document.querySelector(".demo-bar");
    if (!bar) return;
    document.documentElement.style.setProperty("--demo-h", bar.offsetHeight + "px");
  }

  /* ------------------------------------------------------------- mobile menu */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("primary-nav");
  function closeMenu() {
    if (!toggle || !nav) return;
    toggle.setAttribute("aria-expanded", "false");
    nav.classList.remove("is-open");
  }
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", open ? "false" : "true");
      nav.classList.toggle("is-open", !open);
    });
    nav.addEventListener("click", function (ev) {
      if (ev.target.tagName === "A") closeMenu();
    });
  }

  /* ---------------------------------------------------- header scroll state */
  var headerEl = document.querySelector(".site-header");
  if (headerEl) {
    var onScroll = function () {
      headerEl.classList.toggle("is-scrolled", window.scrollY > 24);
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }


  /* --------------------------------------------------------------- assistant */
  var fabBtn = document.getElementById("assistant-fab");
  var tabAssistant = document.getElementById("tab-assistant");
  if (tabAssistant && fabBtn) {
    tabAssistant.addEventListener("click", function () {
      fabBtn.click();
      var pa = document.getElementById("assistant-panel");
      tabAssistant.setAttribute("aria-expanded", pa && !pa.hidden ? "true" : "false");
    });
  }

  /* ------------------------------------------------------------ scroll reveal */
  var io = null;
  if ("IntersectionObserver" in window) {
    io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-in");
            io.unobserve(entry.target);
          }
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.06 }
    );
  }

  function initReveal() {
    if (!io) return;
    var groups = document.querySelectorAll(".section, .cta-band, .hero-inner-page");
    groups.forEach(function (group) {
      var items = group.querySelectorAll(
        ".section-head, .card, .split-text, .split-media, .pillar, .enc-card, .client-grid > li, .info-block, .contact-form-wrap, .toc, .group-title"
      );
      items.forEach(function (el, i) {
        if (el.dataset.revealed) return;
        el.dataset.revealed = "1";
        el.classList.add("reveal");
        el.style.transitionDelay = Math.min(i, 5) * 70 + "ms";
        io.observe(el);
      });
    });
  }

  /* ------------------------------------------------------------- active state */
  function markActive(path) {
    var clean = path.replace(/\/$/, "") || "/";
    document.querySelectorAll(".primary-nav a, .tabbar a").forEach(function (a) {
      var href = (a.getAttribute("href") || "").replace(/\/$/, "") || "/";
      if (href === clean) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
  }

  /* --------------------------------------------------------- instant navigation */
  function sameSite(href) {
    return href.indexOf("/") === 0 && href.indexOf("//") !== 0;
  }

  function scrollToHash(hash) {
    if (!hash || hash.length < 2) return;
    var el = document.getElementById(hash.slice(1));
    if (!el) return;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    el.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
  }

  function navigate(href, push, hash) {
    fetch(href, { credentials: "same-origin" })
      .then(function (r) {
        if (!r.ok) throw new Error("bad status");
        return r.text();
      })
      .then(function (html) {
        var doc = new DOMParser().parseFromString(html, "text/html");
        var incoming = doc.querySelector("main");
        var current = document.querySelector("main");
        if (!incoming || !current) {
          location.href = href;
          return;
        }
        var swap = function () {
          current.replaceWith(document.importNode(incoming, true));
          document.title = doc.title;
          var d = doc.querySelector('meta[name="description"]');
          var cur = document.querySelector('meta[name="description"]');
          if (d && cur) cur.setAttribute("content", d.getAttribute("content"));
          if (push !== false) history.pushState({}, "", href + (hash || ""));
          if (hash) {
            scrollToHash(hash);
          } else {
            window.scrollTo(0, 0);
          }
          markActive(href);
          initReveal();
          closeMenu();
        };
        if (document.startViewTransition && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
          document.startViewTransition(swap);
        } else {
          swap();
        }
      })
      .catch(function () {
        location.href = href;
      });
  }

  document.addEventListener("click", function (ev) {
    if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    var a = ev.target.closest ? ev.target.closest("a") : null;
    if (!a) return;
    var href = a.getAttribute("href");
    if (!href || a.target || a.hasAttribute("download")) return;
    if (!sameSite(href)) return;
    if (href.indexOf("#") === 0) return;
    var hPos = href.indexOf("#");
    var hHash = hPos > -1 ? href.slice(hPos) : "";
    var hPath = hPos > -1 ? href.slice(0, hPos) : href;
    if (hHash && hPath === location.pathname) {
      ev.preventDefault();
      if (history.pushState) history.pushState({}, "", hHash);
      scrollToHash(hHash);
      return;
    }
    if (href === location.pathname) {
      ev.preventDefault();
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    ev.preventDefault();
    navigate(hPath, true, hHash);
  });

  window.addEventListener("popstate", function () {
    navigate(location.pathname, false);
  });

  /* --------------------------------------------------------------- PWA bits */
  var installChip = document.getElementById("install-chip");
  var deferredPrompt = null;
  var chipDismissed = false;
  try {
    chipDismissed = localStorage.getItem("almahfuz-install-dismissed") === "1";
  } catch (err) {
    chipDismissed = false;
  }
  var footerEl = document.querySelector(".site-footer");
  function footerInView() {
    if (!footerEl) return false;
    var r = footerEl.getBoundingClientRect();
    return r.top < window.innerHeight - 80;
  }
  function maybeShowChip() {
    if (!installChip || !deferredPrompt || chipDismissed) return;
    if (window.scrollY < window.innerHeight * 1.2) return;
    if (footerInView()) return;
    installChip.classList.add("is-visible");
    window.removeEventListener("scroll", maybeShowChip);
    setTimeout(function () {
      installChip.classList.remove("is-visible");
    }, 9000);
  }
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault();
    deferredPrompt = e;
    window.addEventListener("scroll", maybeShowChip, { passive: true });
  });
  window.addEventListener("scroll", function () {
    if (installChip && installChip.classList.contains("is-visible") && footerInView()) {
      installChip.classList.remove("is-visible");
    }
  }, { passive: true });

  if (installChip) {
    installChip.addEventListener("click", function (ev) {
      if (ev.target.classList.contains("dismiss")) {
        installChip.classList.remove("is-visible");
        chipDismissed = true;
        try {
          localStorage.setItem("almahfuz-install-dismissed", "1");
        } catch (err) {
          /* private mode: nothing to store */
        }
        return;
      }
      if (deferredPrompt) {
        deferredPrompt.prompt();
        deferredPrompt.userChoice.finally(function () {
          deferredPrompt = null;
          installChip.classList.remove("is-visible");
        });
      }
    });
  }

  if ("serviceWorker" in navigator) {
    var hadController = !!navigator.serviceWorker.controller;
    var reloading = false;
    navigator.serviceWorker.addEventListener("controllerchange", function () {
      /* a new worker took over: one reload picks up the new pages */
      if (!hadController || reloading) return;
      reloading = true;
      window.location.reload();
    });
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("/almahfuz-law/sw.js").then(function (reg) {
        reg.update();
        setInterval(function () { reg.update(); }, 30 * 60 * 1000);
        document.addEventListener("visibilitychange", function () {
          if (document.visibilityState === "visible") reg.update();
        });
        if (reg.waiting && navigator.serviceWorker.controller) reg.waiting.postMessage("skip-waiting");
      }).catch(function () {
        /* offline support is a bonus; the site works without it */
      });
    });
  }

  /* ---------------------------------------------------------------- boot */
  setDemoHeight();
  window.addEventListener("resize", setDemoHeight);
  window.addEventListener("load", setDemoHeight);
  initReveal();
})();
  /* footer accordions: always open on desktop, collapsible on mobile */
  var accs = document.querySelectorAll(".footer-acc");
  var wide = window.matchMedia("(min-width: 861px)");
  function syncAcc() {
    accs.forEach(function (d) { d.open = wide.matches; });
  }
  if (accs.length) {
    syncAcc();
    if (wide.addEventListener) wide.addEventListener("change", syncAcc);
    else if (wide.addListener) wide.addListener(syncAcc);
  }

  /* map: the embed loads with the page; the fallback only takes over if it fails */
  var mapFrame = document.getElementById("map-frame");
  var mapWrap = document.getElementById("map-wrap");
  if (mapFrame && mapWrap) {
    var mapSettled = false;
    var mapOk = function () { mapSettled = true; mapWrap.classList.remove("is-failed"); };
    var mapFail = function () { if (!mapSettled) { mapSettled = true; mapWrap.classList.add("is-failed"); } };
    mapFrame.addEventListener("load", mapOk);
    mapFrame.addEventListener("error", mapFail);
    setTimeout(mapFail, 9000);
    if (navigator.onLine === false) mapFail();
  }

/* ------------------------------------------------ contact form: hand-off + state
   No backend, no paid service: the form validates, then hands the message to the
   visitor's mail app or WhatsApp, and confirms in place inside the form card. */
(function () {
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  function val(form, name) {
    var el = form.querySelector('[name="' + name + '"]');
    return el ? el.value.trim() : "";
  }

  function validate(form) {
    form.querySelectorAll("[aria-invalid]").forEach(function (el) {
      el.removeAttribute("aria-invalid");
      el.removeAttribute("aria-describedby");
    });
    var bad = [];
    var mark = function (el) {
      el.setAttribute("aria-invalid", "true");
      if (document.getElementById("form-error")) el.setAttribute("aria-describedby", "form-error");
      bad.push(el);
    };
    ["name", "message"].forEach(function (n) {
      var el = form.querySelector('[name="' + n + '"]');
      if (el && !el.value.trim()) mark(el);
    });
    var email = form.querySelector('[name="email"]');
    if (email && email.value.trim() && !EMAIL_RE.test(email.value.trim())) mark(email);
    var err = form.querySelector("#form-error");
    var ok = document.getElementById("form-ok");
    if (bad.length) {
      if (err) err.hidden = false;
      if (ok) ok.hidden = true;
      bad[0].focus();
      return false;
    }
    if (err) err.hidden = true;
    return true;
  }

  function compose(form) {
    var name = val(form, "name");
    var phone = val(form, "phone");
    var email = val(form, "email");
    var subject = val(form, "subject");
    var message = val(form, "message");
    var lines = [message, "", "— " + name];
    if (phone) lines.push(phone);
    if (email) lines.push(email);
    return { subject: subject || name, body: lines.join("\n") };
  }

  function openLink(href) {
    var a = document.createElement("a");
    a.href = href;
    a.rel = "noopener";
    a.style.display = "none";
    document.body.appendChild(a);
    a.click();
    setTimeout(function () {
      if (a.parentNode) a.parentNode.removeChild(a);
    }, 1000);
  }

  function confirm(form, route) {
    var ok = document.getElementById("form-ok");
    if (!ok) return;
    var mail = document.getElementById("form-ok-mail");
    var wa = document.getElementById("form-ok-wa");
    if (mail) mail.hidden = route !== "mail";
    if (wa) wa.hidden = route !== "wa";
    ok.hidden = false;
    if (ok.scrollIntoView) ok.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }

  document.addEventListener("submit", function (ev) {
    var form = ev.target;
    if (!form || !form.classList || !form.classList.contains("contact-form")) return;
    ev.preventDefault();
    if (!validate(form)) return;
    var c = compose(form);
    var to = form.getAttribute("data-email") || "";
    confirm(form, "mail");
    openLink(
      "mailto:" + to +
      "?subject=" + encodeURIComponent(c.subject) +
      "&body=" + encodeURIComponent(c.body)
    );
  });

  document.addEventListener("click", function (ev) {
    var btn = ev.target.closest ? ev.target.closest("#send-wa") : null;
    if (!btn) return;
    var form = btn.closest("form");
    if (!form || !validate(form)) return;
    var c = compose(form);
    var num = (form.getAttribute("data-wa") || "").replace(/[^\d]/g, "");
    confirm(form, "wa");
    openLink(
      "https://wa.me/" + num + "?text=" + encodeURIComponent(c.subject + "\n\n" + c.body)
    );
  });
})();

/* theme switch: a saved choice wins, the device preference decides the first visit */
(function () {
  "use strict";

  var root = document.documentElement;
  var KEY = "alm-theme";

  function label(btn, dark) {
    var ar = root.lang === "ar";
    var text = dark
      ? (ar ? "التبديل إلى الوضع النهاري" : "Switch to light mode")
      : (ar ? "التبديل إلى الوضع الليلي" : "Switch to dark mode");
    btn.setAttribute("aria-pressed", dark ? "true" : "false");
    btn.setAttribute("aria-label", text);
    btn.setAttribute("title", text);
  }

  function apply(theme) {
    root.setAttribute("data-theme", theme);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#0F1925" : "#0F1925");
    var btn = document.querySelector("[data-theme-toggle]");
    if (btn) label(btn, theme === "dark");
  }

  apply(root.getAttribute("data-theme") === "dark" ? "dark" : "light");

  document.addEventListener("click", function (ev) {
    var btn = ev.target.closest ? ev.target.closest("[data-theme-toggle]") : null;
    if (!btn) return;
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    apply(next);
    try {
      localStorage.setItem(KEY, next);
    } catch (e) {}
  });

  if (window.matchMedia) {
    var mq = window.matchMedia("(prefers-color-scheme: dark)");
    var onChange = function (ev) {
      var saved = null;
      try {
        saved = localStorage.getItem(KEY);
      } catch (e) {}
      if (saved === "dark" || saved === "light") return;
      apply(ev.matches ? "dark" : "light");
    };
    if (mq.addEventListener) mq.addEventListener("change", onChange);
    else if (mq.addListener) mq.addListener(onChange);
  }
})();

/* the encyclopedia's "ask the assistant" button: no inline handler, so a CSP can land later */
document.addEventListener("click", function (ev) {
  var btn = ev.target.closest ? ev.target.closest(".js-ask") : null;
  if (!btn) return;
  ev.preventDefault();
  var fab = document.getElementById("assistant-fab");
  if (fab) fab.click();
});
