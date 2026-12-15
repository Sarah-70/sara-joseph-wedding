(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // ---------- Envelope opening (once per visit) ----------
  var env = $("#envelope");
  if (env) {
    var seen = false;
    try { seen = sessionStorage.getItem("envOpened") === "1"; } catch (e) {}
    if (seen) {
      env.remove();
    } else {
      document.documentElement.style.overflow = "hidden";
      var open = function () {
        if (env.classList.contains("opened")) return;
        env.classList.add("opened");
        try { sessionStorage.setItem("envOpened", "1"); } catch (e) {}
        setTimeout(function () { env.classList.add("gone"); document.documentElement.style.overflow = ""; }, 1700);
        setTimeout(function () { env.remove(); }, 2500);
      };
      env.addEventListener("click", open);
      env.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); } });
    }
  }

  // ---------- Cover photos rotate inside the arch ----------
  var slides = $$(".cover-arch img");
  if (slides.length > 1) {
    var si = 0;
    setInterval(function () {
      slides[si].classList.remove("active");
      si = (si + 1) % slides.length;
      slides[si].classList.add("active");
    }, 5000);
  }

  // ---------- "N days to go" ----------
  var cd = $(".cover-count");
  if (cd) {
    var target = new Date(cd.dataset.date).getTime();
    var days = Math.ceil((target - Date.now()) / 86400000);
    if (days > 0) cd.textContent = (cd.dataset.text || "{days} days to go").replace("{days}", days);
  }

  // ---------- Shrink text that would spill out of its place on the artwork ----------
  var fitAll = function () {
    $$(".fit").forEach(function (el) {
      el.style.fontSize = "";
      var box = el.parentElement.clientWidth;
      if (box && el.scrollWidth > box) {
        var size = parseFloat(getComputedStyle(el).fontSize);
        el.style.fontSize = (size * box / el.scrollWidth * 0.98) + "px";
      }
    });
  };
  fitAll();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitAll);
  window.addEventListener("resize", fitAll);

  // ---------- Bottom tab bar: highlight the page on screen ----------
  var tabs = $$(".tabbar a");
  if (tabs.length && "IntersectionObserver" in window) {
    var byId = {};
    tabs.forEach(function (a) { byId[a.getAttribute("href").slice(1)] = a; });
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && byId[en.target.id]) {
          tabs.forEach(function (a) { a.classList.remove("active"); });
          byId[en.target.id].classList.add("active");
        }
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    Object.keys(byId).forEach(function (id) { var s = document.getElementById(id); if (s) obs.observe(s); });
  }

  // ---------- RSVP: one question at a time ----------
  var form = $("#rsvp-wizard");
  if (form) {
    var allowPlus = form.dataset.allowPlus === "1";
    var state = { attending: "", name: "", plus_one: "no", plus_one_name: "", dietary: "",
                  plus_one_dietary: "", music: "", plus_one_music: "", message: "" };
    var history = [];
    var current = "start";

    // Which question comes after this one, given the answers so far
    var nextOf = function (step) {
      var plus = allowPlus && state.plus_one === "yes";
      switch (step) {
        case "start": return "attending";
        case "attending": return state.attending === "yes" ? "name" : "name_no";
        case "name_no": return "note_no";
        case "note_no": return "SUBMIT";
        case "name": return allowPlus ? "plus_one" : "dietary";
        case "plus_one": return plus ? "plus_one_name" : "dietary";
        case "plus_one_name": return "dietary";
        case "dietary": return plus ? "plus_one_dietary" : "music";
        case "plus_one_dietary": return "music";
        case "music": return plus ? "plus_one_music" : "SUBMIT";
        case "plus_one_music": return "SUBMIT";
      }
      return null;
    };

    var fillText = function (t) {
      return t.replace(/\{name\}/g, (state.name || "").split(" ")[0] || state.name)
              .replace(/\{plus_one\}/g, (state.plus_one_name || "").split(" ")[0] || "your guest");
    };

    var show = function (step) {
      $$(".step", form).forEach(function (s) { s.hidden = s.dataset.step !== step; });
      var el = $('.step[data-step="' + step + '"]', form);
      current = step;
      $$("[data-fill]", el).forEach(function (p) {
        if (!p.dataset.tpl) p.dataset.tpl = p.textContent;
        p.textContent = fillText(p.dataset.tpl);
      });
      var field = $("[data-field]", el);
      if (field) field.value = state[field.dataset.field] || "";
      var nextBtn = $(".next", el);
      if (nextBtn) nextBtn.textContent = nextOf(step) === "SUBMIT" ? form.dataset.submitText : form.dataset.nextText;
      var err = $(".err", el); if (err) err.hidden = true;
      if (field && window.matchMedia("(hover: hover)").matches) field.focus({ preventScroll: true });
    };

    var submit = function (el) {
      var btn = $(".next", el);
      var err = $(".err", el);
      if (btn) { btn.disabled = true; btn.textContent = form.dataset.sendingText; }
      var fd = new FormData();
      fd.append("_csrf", form.querySelector("[name=_csrf]").value);
      fd.append("website", form.querySelector("[name=website]").value);
      Object.keys(state).forEach(function (k) { fd.append(k, state[k]); });
      fetch(form.action, { method: "POST", body: fd, credentials: "same-origin" })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok && j.ok, j: j }; }); })
        .then(function (res) {
          if (!res.ok) throw new Error(res.j.error || form.dataset.errorText);
          history = [];
          show(state.attending === "yes" ? "done_yes" : "done_no");
          if (state.attending === "yes") {
            setTimeout(function () {
              if (current === "done_yes") document.getElementById("registry").scrollIntoView({ behavior: "smooth" });
            }, 4000);
          }
        })
        .catch(function (e) {
          if (err) { err.textContent = e.message || form.dataset.errorText; err.hidden = false; }
          if (btn) { btn.disabled = false; btn.textContent = form.dataset.submitText; }
        });
    };

    var advance = function () {
      var el = $('.step[data-step="' + current + '"]', form);
      var field = $("[data-field]", el);
      if (field) {
        var v = field.value.trim();
        if (field.hasAttribute("data-required") && !v) {
          var err = $(".err", el);
          err.textContent = form.dataset.requiredText; err.hidden = false; field.focus();
          return;
        }
        state[field.dataset.field] = v;
      }
      var nxt = nextOf(current);
      if (nxt === "SUBMIT") { submit(el); return; }
      history.push(current);
      show(nxt);
    };

    form.addEventListener("click", function (e) {
      var t = e.target.closest("button");
      if (!t) return;
      if (t.dataset.go) { history.push(current); show(t.dataset.go); }
      else if (t.dataset.choice) {
        state[t.dataset.choice] = t.dataset.value;
        if (t.dataset.choice === "attending" && t.dataset.value === "no") state.plus_one = "no";
        advance();
      }
      else if (t.hasAttribute("data-none")) {
        var f = $("[data-field]", t.closest(".step")); f.value = t.textContent.trim(); advance();
      }
      else if (t.classList.contains("next")) advance();
      else if (t.classList.contains("back") && history.length) show(history.pop());
    });
    form.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && e.target.matches("input[data-field]")) { e.preventDefault(); advance(); }
    });
    form.addEventListener("submit", function (e) { e.preventDefault(); });
  }

  // ---------- Registry: "Sent a gift? Let us know" sheet ----------
  var dlg = $("#gift-dialog");
  var openBtn = $(".gift-open");
  if (dlg && openBtn) {
    var gform = $("#gift-form");
    openBtn.addEventListener("click", function () {
      if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", "");
    });
    $(".sheet-close", dlg).addEventListener("click", function () { dlg.close ? dlg.close() : dlg.removeAttribute("open"); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg && dlg.close) dlg.close(); });
    gform.addEventListener("submit", function (e) {
      e.preventDefault();
      var err = $(".err", gform);
      if (!gform.name.value.trim()) { err.textContent = form ? form.dataset.requiredText : "Please enter your name."; err.hidden = false; return; }
      var btn = $("button[type=submit]", gform); btn.disabled = true;
      fetch(gform.action, { method: "POST", body: new FormData(gform), credentials: "same-origin" })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok && j.ok, j: j }; }); })
        .then(function (res) {
          if (!res.ok) throw new Error(res.j.error);
          gform.hidden = true; $(".gift-thanks", dlg).hidden = false;
        })
        .catch(function (e2) { err.textContent = e2.message || "Please try again."; err.hidden = false; })
        .then(function () { btn.disabled = false; });
    });
  }

  // ---------- Admin: charts, tabs, search, confirm deletes ----------
  if (window.Plotly) {
    var fitCharts = function () {
      $$(".js-plotly-plot").forEach(function (el) { window.Plotly.Plots.resize(el); });
    };
    window.addEventListener("load", fitCharts);
    window.addEventListener("resize", fitCharts);
  }
  $$(".tab").forEach(function (t) {
    t.addEventListener("click", function () {
      $$(".tab").forEach(function (x) { x.classList.remove("active"); });
      $$(".tabpane").forEach(function (p) { p.hidden = true; });
      t.classList.add("active");
      document.getElementById(t.dataset.tab).hidden = false;
    });
  });
  var filter = $("[data-filter]");
  if (filter) {
    filter.addEventListener("input", function () {
      var q = filter.value.toLowerCase();
      $$("#tables tbody tr").forEach(function (tr) {
        tr.style.display = tr.textContent.toLowerCase().indexOf(q) === -1 ? "none" : "";
      });
    });
  }
  $$("form[data-confirm]").forEach(function (f) {
    f.addEventListener("submit", function (e) { if (!window.confirm(f.dataset.confirm)) e.preventDefault(); });
  });
})();
