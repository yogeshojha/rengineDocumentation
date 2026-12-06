/* rengine.wiki: Copy page, search shortcut, query chips, pane sync, and the home page scenes. */
(() => {
  "use strict";

  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);

  // ---------- Copy page, copy address ----------
  function flash(btn, text, ok) {
    const label = btn.querySelector("span");
    const idle = btn.dataset.label || (label ? label.textContent : "");
    btn.dataset.label = idle;
    btn.classList.toggle("is-done", ok);
    if (label) label.textContent = text;
    clearTimeout(btn._rnTimer);
    btn._rnTimer = setTimeout(() => {
      btn.classList.remove("is-done");
      if (label) label.textContent = idle;
    }, 1800);
  }

  function copyPage() {
    $$(".rn-copy-page").forEach((btn) => {
      if (btn.dataset.bound) return;
      btn.dataset.bound = "1";
      btn.addEventListener("click", async () => {
        try {
          const res = await fetch(btn.dataset.mdUrl, { credentials: "same-origin" });
          if (!res.ok) throw new Error(String(res.status));
          const text = await res.text();
          await navigator.clipboard.writeText(text);
          flash(btn, "Copied", true);
        } catch (err) {
          flash(btn, "Copy failed", false);
        }
      });
    });
    $$(".rn-copy-text").forEach((btn) => {
      if (btn.dataset.bound) return;
      btn.dataset.bound = "1";
      btn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(btn.dataset.copy || "");
          flash(btn, "Copied", true);
        } catch (err) {
          flash(btn, "Copy failed", false);
        }
      });
    });
  }

  // ---------- search shortcut ----------
  function searchShortcut() {
    const form = document.querySelector(".rn-header .md-search__form");
    if (form) form.setAttribute("data-rn-kbd", isMac ? "⌘K" : "Ctrl K");
    if (document.body.dataset.rnKeys) return;
    document.body.dataset.rnKeys = "1";
    document.addEventListener("keydown", (ev) => {
      if ((ev.metaKey || ev.ctrlKey) && !ev.altKey && ev.key.toLowerCase() === "k") {
        const toggle = document.getElementById("__search");
        const input = document.querySelector(".md-search__input");
        if (!toggle || !input) return;
        ev.preventDefault();
        toggle.checked = true;
        toggle.dispatchEvent(new Event("change", { bubbles: true }));
        setTimeout(() => input.focus(), 0);
      }
    });
  }

  // ---------- query chips ----------
  const FIELD = /(^|[\s(!-])((?:[a-z][a-z0-9_]*)(?:\.[a-z0-9_]+)*)(?=(?:!=|>=|<=|!~|[:=<>~]))/g;
  function queryChips() {
    $$("code.rn-q").forEach((el) => {
      if (el.dataset.rnq) return;
      el.dataset.rnq = "1";
      const text = el.textContent;
      const parts = [];
      let last = 0;
      text.replace(FIELD, (m, pre, name, offset) => {
        const start = offset + pre.length;
        let end = start + name.length;
        const op = text.slice(end).match(/^(!=|>=|<=|!~|[:=<>~])/);
        if (op) end += op[0].length;
        parts.push(document.createTextNode(text.slice(last, start)));
        const span = document.createElement("span");
        span.className = "f";
        span.textContent = text.slice(start, end);
        parts.push(span);
        last = end;
        return m;
      });
      if (!parts.length) return;
      parts.push(document.createTextNode(text.slice(last)));
      el.replaceChildren(...parts);
    });
  }

  // ---------- pane sync ----------
  function selectTab(pane, name) {
    if (!name) return null;
    const want = name.trim().toLowerCase();
    for (const set of $$(".tabbed-set", pane)) {
      const labels = $$(":scope > .tabbed-labels > label", set);
      const idx = labels.findIndex((l) => l.textContent.trim().toLowerCase() === want);
      if (idx < 0) continue;
      const input = document.getElementById(labels[idx].htmlFor);
      if (input && !input.checked) {
        input.checked = true;
        input.dispatchEvent(new Event("change", { bubbles: true }));
      }
      const blocks = $$(":scope > .tabbed-content > .tabbed-block", set);
      return blocks[idx] || null;
    }
    return null;
  }

  function markIn(pane, block, marks) {
    $$(".is-marked", pane).forEach((el) => el.classList.remove("is-marked"));
    if (!marks) return;
    const scope = block || pane;
    marks.split(/\s+/).filter(Boolean).forEach((m) => {
      $$(`[data-mark~="${CSS.escape(m)}"]`, scope).forEach((el) => el.classList.add("is-marked"));
    });
  }

  function paneSync() {
    $$(".rn-split").forEach((split) => {
      if (split.dataset.rnSync) return;
      split.dataset.rnSync = "1";
      const pane = split.querySelector(":scope > .rn-pane");
      if (!pane) return;
      const steps = $$(".rn-prose li", split).filter((li) => li.querySelector(":scope > .rn-ref, :scope > p > .rn-ref"));
      if (!steps.length) return;
      let current = null;

      const activate = (li, flash) => {
        if (current === li) return;
        current = li;
        steps.forEach((s) => s.classList.toggle("is-current", s === li));
        const ref = li.querySelector(".rn-ref");
        const block = selectTab(pane, ref.dataset.tab);
        markIn(pane, block, ref.dataset.mark);
        if (flash) {
          pane.classList.add("is-flash");
          setTimeout(() => pane.classList.remove("is-flash"), 500);
        }
      };

      steps.forEach((li) => {
        li.classList.add("rn-step--ref");
        li.addEventListener("click", (ev) => {
          if (ev.target.closest("a, button, code")) return;
          current = null;
          activate(li, getComputedStyle(pane).position === "sticky");
        });
      });

      activate(steps[0], false);

      if (!("IntersectionObserver" in window)) return;
      const visible = new Set();
      const io = new IntersectionObserver(
        (entries) => {
          if (getComputedStyle(pane).position !== "sticky") return;
          entries.forEach((e) => (e.isIntersecting ? visible.add(e.target) : visible.delete(e.target)));
          const first = steps.find((s) => visible.has(s));
          if (first) activate(first, false);
        },
        { rootMargin: "-25% 0px -45% 0px", threshold: 0 }
      );
      steps.forEach((s) => io.observe(s));
    });
  }

  // ---------- home: Burp Suite connector scene ----------
  // Static final frame without JavaScript or with reduced motion; a looping scene otherwise.
  function burpScene() {
    $$(".rn-burp").forEach((section) => {
      if (section.dataset.rnScene) return;
      const stage = section.querySelector(".rn-burp__stage");
      if (!stage) return; // deferred preview, not loaded yet
      section.dataset.rnScene = "1";
      const toggle = section.querySelector(".rn-burp__toggle");
      if (!stage || !stage.animate || matchMedia("(prefers-reduced-motion: reduce)").matches) return;

      const q = (sel) => stage.querySelector(sel);
      const cursor = q(".rn-burp__cursor");
      const out = q(".rn-burp__packet--out");
      const back = q(".rn-burp__packet--back");
      const payload = q(".rn-burp__pl");
      const steps = $$(".rn-burp__steps li", section);
      const FROM = payload.dataset.from;
      const TO = payload.dataset.to;
      const STATES = ["is-arrived", "is-responded", "is-sent", "is-toast", "is-flash", "is-select", "is-typing", "is-captured", "is-reset"];

      let paused = false;
      let inView = false;
      let started = false;
      let pos = [0, 0];

      const live = () => !paused && inView && !document.hidden;
      const wait = (ms) =>
        new Promise((resolve) => {
          let left = ms;
          let last = performance.now();
          const tick = (now) => {
            if (live()) left -= now - last;
            last = now;
            if (left <= 0) resolve();
            else requestAnimationFrame(tick);
          };
          requestAnimationFrame(tick);
        });
      const until = async (anim) => {
        await anim.finished.catch(() => {});
        try { anim.commitStyles(); } catch (err) { /* element detached */ }
        anim.cancel();
      };
      const point = (el) => {
        const s = stage.getBoundingClientRect();
        const r = el.getBoundingClientRect();
        return [r.left - s.left + r.width / 2, r.top - s.top + r.height / 2];
      };
      // the arrow tip sits at the top left of the cursor graphic
      const tipAt = ([x, y]) => `translate(${x - 2}px, ${y - 2}px)`;
      const moveTo = async (el, ms) => {
        const to = point(el);
        await until(cursor.animate([{ transform: tipAt(pos) }, { transform: tipAt(to) }], { duration: ms, easing: "cubic-bezier(.45,.05,.25,1)", fill: "forwards" }));
        pos = to;
      };
      const press = async (cls) => {
        stage.classList.add(cls);
        await until(cursor.animate([{ transform: tipAt(pos) + " scale(1)" }, { transform: tipAt(pos) + " scale(.82)" }, { transform: tipAt(pos) + " scale(1)" }], { duration: 220, fill: "forwards" }));
        stage.classList.remove(cls);
      };
      const fly = async (el, from, to, ms) => {
        const w = el.offsetWidth;
        const h = el.offsetHeight;
        const at = ([x, y], s) => `translate(${x - w / 2}px, ${y - h / 2}px) scale(${s})`;
        const across = Math.abs(to[0] - from[0]) >= Math.abs(to[1] - from[1]);
        const mid = across
          ? [(from[0] + to[0]) / 2, Math.max(h, Math.min(from[1], to[1]) - 48)]
          : [Math.max(from[0], to[0]) + 40, (from[1] + to[1]) / 2];
        await until(
          el.animate(
            [
              { transform: at(from, 0.6), opacity: 0 },
              { transform: at(from, 1), opacity: 1, offset: 0.12 },
              { transform: at(mid, 1), opacity: 1, offset: 0.55 },
              { transform: at(to, 1), opacity: 1, offset: 0.88 },
              { transform: at(to, 0.6), opacity: 0 },
            ],
            { duration: ms, easing: "ease-in-out", fill: "forwards" }
          )
        );
      };
      const step = (n) =>
        steps.forEach((li, i) => {
          li.classList.toggle("is-on", i === n - 1);
          li.classList.toggle("is-past", i < n - 1);
        });

      const scene = async () => {
        for (;;) {
          stage.classList.remove(...STATES);
          stage.classList.add("is-playing");
          payload.textContent = FROM;
          step(1);
          pos = point(q(".rn-burp__title"));
          await until(cursor.animate([{ transform: tipAt(pos) }, { transform: tipAt(pos) }], { duration: 1, fill: "forwards" }));
          await wait(1200);

          const send = q(".rn-burp__sendmain");
          await moveTo(send, 900);
          await wait(250);
          step(2);
          await press("is-press-send");
          stage.classList.add("is-sent", "is-toast");
          await fly(out, point(send), point(q(".rn-burp__rep")), 1200);

          step(3);
          stage.classList.add("is-arrived", "is-flash");
          await wait(900);
          stage.classList.remove("is-flash");
          await wait(700);
          stage.classList.remove("is-toast");

          step(4);
          await moveTo(payload, 1000);
          stage.classList.add("is-select");
          await wait(700);
          stage.classList.remove("is-select");
          stage.classList.add("is-typing");
          payload.textContent = "";
          for (const ch of TO) {
            payload.textContent += ch;
            await wait(36);
          }
          stage.classList.remove("is-typing");
          await wait(400);

          await moveTo(q(".rn-burp__bsend"), 800);
          await wait(200);
          await press("is-press-bsend");
          await wait(300);
          stage.classList.add("is-responded");
          await wait(700);
          await fly(back, point(q(".rn-burp__respane")), point(q(".rn-burp__rn .rn-burp__chrome")), 1200);
          stage.classList.add("is-captured");
          step(5);
          await wait(3400);

          stage.classList.add("is-reset");
          await wait(450);
        }
      };

      const setPaused = (value) => {
        paused = value;
        section.classList.toggle("is-paused", paused);
        toggle.setAttribute("aria-pressed", String(paused));
        toggle.querySelector("span").textContent = paused ? "Play" : "Pause";
      };
      toggle.hidden = false;
      toggle.addEventListener("click", () => setPaused(!paused));

      const io = new IntersectionObserver(
        (entries) => {
          inView = entries.some((e) => e.isIntersecting);
          if (inView && !started) {
            started = true;
            scene();
          }
        },
        { threshold: 0.35 }
      );
      io.observe(stage);
    });
  }

  // ---------- home: Telegram remote control chat ----------
  // Plays the chat in order while it is on screen. Static, complete chat without JS or with reduced motion.
  function tgScene() {
    $$(".rn-tg").forEach((phone) => {
      if (phone.dataset.rnScene) return;
      phone.dataset.rnScene = "1";
      if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      const msgs = $$(".rn-tg__m:not([data-keep])", phone);
      const typing = phone.querySelector(".rn-tg__typing");
      const input = phone.querySelector(".rn-tg__input");
      let inView = false;
      const wait = (ms) => new Promise((resolve) => {
        let left = ms;
        let last = performance.now();
        const tick = (now) => {
          if (inView && !document.hidden) left -= now - last;
          last = now;
          if (left <= 0) resolve(); else requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      });
      const type = async (text) => {
        input.classList.add("is-typing");
        for (let i = 1; i <= text.length; i++) { input.textContent = text.slice(0, i); await wait(55); }
        await wait(350);
        input.textContent = "Message";
        input.classList.remove("is-typing");
      };
      const scene = async () => {
        phone.classList.add("is-live");
        for (;;) {
          msgs.forEach((m) => m.classList.remove("is-shown", "is-gone"));
          await wait(700);
          for (const m of msgs) {
            if (m.dataset.type) {
              await type(m.dataset.type);
              m.classList.add("is-shown");
              if (m.hasAttribute("data-delete")) { await wait(900); m.classList.add("is-gone"); }
              await wait(500);
            } else {
              typing.classList.add("is-shown");
              await wait(1000);
              typing.classList.remove("is-shown");
              m.classList.add("is-shown");
              await wait(m.classList.contains("rn-tg__m--list") ? 6000 : 1800);
            }
          }
          await wait(1500);
        }
      };
      let started = false;
      new IntersectionObserver((entries) => {
        inView = entries.some((e) => e.isIntersecting);
        if (inView && !started) { started = true; scene(); }
      }, { threshold: 0.3 }).observe(phone);
    });
  }

  // ---------- motion helpers ----------
  const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------- home: tabbed previews ----------
  function homeTabs() {
    $$("[data-rn-tabs]").forEach((root) => {
      if (root.dataset.rnOn) return;
      root.dataset.rnOn = "1";
      const tabs = $$(".rn-tabs__tab", root);
      const panels = $$(".rn-tabs__panel", root);
      tabs.forEach((tab) => tab.addEventListener("click", () => {
        tabs.forEach((t) => { const on = t === tab; t.classList.toggle("is-on", on); t.setAttribute("aria-selected", on ? "true" : "false"); });
        panels.forEach((p) => p.classList.toggle("is-on", p.dataset.panel === tab.dataset.tab));
      }));
    });
  }

  // ---------- home: previews below the hero load after the page ----------
  // The build hook moves them to one JSON file. They load when the browser is idle or on the first scroll.
  function homePreviews() {
    const src = document.querySelector("[data-rn-previews]");
    if (!src || src.dataset.rnOn) return;
    src.dataset.rnOn = "1";
    let started = false;
    const load = () => {
      if (started) return;
      started = true;
      removeEventListener("scroll", load);
      fetch(src.dataset.rnPreviews)
        .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
        .then((map) => {
          document.querySelectorAll("[data-rn-defer]").forEach((slot) => {
            const html = map[slot.dataset.rnDefer];
            if (html != null) slot.insertAdjacentHTML("beforebegin", html);
            slot.remove();
          });
          burpScene();
          tgScene();
        })
        .catch(() => {});
    };
    addEventListener("scroll", load, { passive: true, once: true });
    const idle = window.requestIdleCallback || ((cb) => setTimeout(cb, 1200));
    if (document.readyState === "complete") idle(load);
    else addEventListener("load", () => idle(load), { once: true });
  }

  function init() {
    homePreviews();
    homeTabs();
    copyPage();
    searchShortcut();
    queryChips();
    paneSync();
    burpScene();
    tgScene();
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(init);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
