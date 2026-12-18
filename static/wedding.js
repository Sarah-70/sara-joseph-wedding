{
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const body = document.body, cover = $("#cover");
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

/* ---------- cover ---------- */
let opened = false;
function openCover(){
  if (opened) return; opened = true;
  cover.classList.add("open");
  setTimeout(() => { cover.classList.add("gone"); body.classList.remove("locked"); window.scrollTo(0, 0); $("#us").classList.add("ready"); }, reduce ? 100 : 1300);
}
$("#cv").addEventListener("click", openCover);
$("#cv").addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openCover(); } });
if (location.hash && location.hash !== "#us") { opened = true; cover.classList.add("gone"); body.classList.remove("locked"); $("#us").classList.add("ready"); }

/* ---------- countdown ---------- */
const target = new Date($("#count").dataset.when);
const pad = n => String(n).padStart(2, "0");
function tick(){
  let ms = Math.max(0, target - Date.now());
  const d = Math.floor(ms/864e5); ms -= d*864e5; const h = Math.floor(ms/36e5); ms -= h*36e5; const m = Math.floor(ms/6e4); ms -= m*6e4;
  $("#cd-d").textContent = d; $("#cd-h").textContent = pad(h); $("#cd-m").textContent = pad(m); $("#cd-s").textContent = pad(Math.floor(ms/1000));
}
tick(); setInterval(tick, 1000);

/* ---------- extra photos in the hoop ---------- */
const album = [...document.querySelectorAll(".fab img")];
if (album.length > 1 && !reduce) {
  let cur = 0;
  setInterval(() => {
    const next = (cur + 1) % album.length;
    album[next].classList.add("show");
    if (cur > 0) album[cur].classList.remove("show");
    cur = next;
  }, 5000);
}

/* ---------- reveal + active tab ---------- */
const rvObs = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); rvObs.unobserve(e.target); } }), {rootMargin:"0px 0px -8% 0px"});
document.querySelectorAll(".rv").forEach(el => rvObs.observe(el));
const links = [...document.querySelectorAll(".nav a")];
const navObs = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) links.forEach(a => a.classList.toggle("on", a.getAttribute("href") === "#" + e.target.id)); }), {rootMargin:"-45% 0px -50% 0px"});
document.querySelectorAll("section").forEach(s => navObs.observe(s));

/* ---------- RSVP flow (personal links only) ---------- */
const flow = $("#flow");
if (flow) {
  const W = JSON.parse($("#words").textContent);
  const G = JSON.parse($("#answers").textContent);
  const qEl = $("#q");
  const first = s => (s || "").trim().split(/\s+/)[0] || "";
  const fill = t => String(t).replace(/\{name\}/g, esc(first(A.fullname) || first(G.invited))).replace(/\{guest\}/g, esc(first(A.companion)) || "your plus one");

  function fresh(){
    const a = {fullname: G.fullname || G.invited || ""};
    if (G.status === "Coming") Object.assign(a, {reply:"Coming", plus: G.companion ? "yes" : "no", companion:G.companion, food:G.food, food2:G.food2, music:G.music, music2:G.music2});
    if (G.status === "Declined") a.reply = "Declined";
    return a;
  }
  let A = fresh(), step = 0, busy = false, sent = false;
  const coming = () => A.reply === "Coming";
  const pair = () => coming() && A.plus === "yes";

  const Q = {
    fullname: {t:"text", req:true, ph:"Your full name", h:() => W.name},
    reply:    {t:"choice", o:[["Coming", W.yes], ["Declined", W.no]], h:() => fill(W.question)},
    plus:     {t:"choice", o:[["yes", W.together], ["no", W.solo]], h:() => W.plus},
    companion:{t:"text", req:true, ph:"Their full name", h:() => W.companion},
    food:     {t:"yesno", h:() => fill(W.food)},
    food2:    {t:"yesno", h:() => fill(W.food2)},
    music:    {t:"text", ph:"Song and artist", hint:W.music_hint, h:() => fill(W.music)},
    music2:   {t:"text", ph:"Song and artist", h:() => fill(W.music2)},
    review:   {t:"review"}, done:{t:"done"}
  };
  function seq(){
    const s = ["fullname", "reply"];
    if (!A.reply) return s.concat("review", "done");
    if (!coming()) return s.concat("review", "done");
    s.push("plus"); if (pair()) s.push("companion");
    s.push("food"); if (pair()) s.push("food2");
    s.push("music"); if (pair()) s.push("music2");
    return s.concat("review", "done");
  }
  function render(){
    const list = seq(), key = list[step], d = Q[key], total = list.length - 2;
    $("#pbar").style.width = (key === "done" ? 100 : Math.round(step / (total + 1) * 100)) + "%";
    $("#pnum").textContent = key === "done" ? "" : key === "review" ? "Review" : `${step + 1} of ${total}`;
    const back = step > 0 && key !== "done" ? `<button class="lnk" type="button" data-a="back">${esc(W.back)}</button>` : `<span></span>`;
    let h = "";
    if (d.t === "text") {
      h = `<h3>${d.h()}</h3>${d.hint ? `<p class="hint">${esc(d.hint)}</p>` : ""}` +
        `<input id="fi" type="text" maxlength="300" value="${esc(A[key] || "")}" placeholder="${esc(d.ph)}" autocomplete="${key === "fullname" ? "name" : "off"}" enterkeyhint="next">` +
        `<div class="acts">${back}<button class="btn solid" type="button" data-a="next">${esc(d.req || A[key] ? W.next : W.skip)}</button></div>`;
    } else if (d.t === "choice") {
      h = `<h3>${d.h()}</h3><div class="opts">${d.o.map(([v, l]) => `<button class="opt${A[key] === v ? " sel" : ""}" type="button" data-v="${esc(v)}">${esc(l)}</button>`).join("")}</div><div class="acts">${back}<span></span></div>`;
    } else if (d.t === "yesno") {
      const has = A[key] && A[key] !== "None";
      h = `<h3>${d.h()}</h3><div class="opts" style="grid-template-columns:1fr 1fr"><button class="opt${A[key] === "None" ? " sel" : ""}" type="button" data-v="None">No</button><button class="opt${has ? " sel" : ""}" type="button" data-v="Yes">Yes</button></div>` +
        `<textarea id="fi" maxlength="300" placeholder="${esc(W.food_detail)}" ${has ? "" : "hidden"}>${has ? esc(A[key]) : ""}</textarea>` +
        `<div class="acts">${back}<button class="btn solid" type="button" data-a="next" ${has ? "" : "hidden"}>${esc(W.next)}</button></div>`;
    } else if (d.t === "review") {
      const rows = [["Name", A.fullname], ["Reply", coming() ? W.yes : W.no]];
      if (coming()) {
        rows.push(["Plus one", pair() ? A.companion : "No"]);
        rows.push(["Your diet", A.food || "None"]);
        if (pair()) rows.push([`${first(A.companion)}'s diet`, A.food2 || "None"]);
        rows.push(["Your song", A.music || "—"]);
        if (pair()) rows.push([`${first(A.companion)}'s song`, A.music2 || "—"]);
      }
      h = `<h3>${esc(W.review)}</h3><dl class="rev">${rows.map(([a, b]) => `<div><dt>${esc(a)}</dt><dd>${esc(b)}</dd></div>`).join("")}</dl><p class="err" id="ferr"></p><div class="acts">${back}<button class="btn solid" type="button" data-a="send">${esc(W.save)}</button></div>`;
    } else {
      h = `<svg class="heart" viewBox="0 0 64 58" aria-hidden="true"><path pathLength="1" d="M32 54C14 40 4 30 4 18 4 9 11 4 18 4c6 0 11 4 14 10 3-6 8-10 14-10 7 0 14 5 14 14 0 12-10 22-28 36"/></svg>` +
        `<div class="big">${fill(W.thanks)}</div><p class="msg">${esc(coming() ? W.accepted : W.declined)}</p>` +
        `<div class="acts" style="justify-content:center"><button class="btn" type="button" data-a="close">${esc(W.close)}</button></div>`;
    }
    qEl.innerHTML = h;
    const fi = $("#fi");
    if (fi && !fi.hidden && matchMedia("(hover:hover)").matches) fi.focus({preventScroll:true});
  }
  function go(dir){
    if (busy) return; busy = true;
    qEl.classList.add("out");
    setTimeout(() => {
      step = Math.max(0, step + dir); render();
      qEl.classList.remove("out"); qEl.classList.add("pre");
      requestAnimationFrame(() => requestAnimationFrame(() => { qEl.classList.remove("pre"); busy = false; }));
    }, reduce ? 0 : 320);
  }
  function save(){
    const key = seq()[step], d = Q[key], fi = $("#fi");
    if (fi && (d.t === "text" || d.t === "yesno")) {
      const v = fi.value.trim();
      if (d.t === "yesno") { if (!fi.hidden) A[key] = v || "Yes (details not given)"; }
      else A[key] = v;
      if (d.req && !v) { fi.classList.remove("shake"); void fi.offsetWidth; fi.classList.add("shake"); fi.focus(); return false; }
    }
    return true;
  }
  qEl.addEventListener("click", async e => {
    const b = e.target.closest("button"); if (!b || busy) return;
    const key = seq()[step], d = Q[key];
    if (b.dataset.v !== undefined) {
      qEl.querySelectorAll(".opt").forEach(o => o.classList.toggle("sel", o === b));
      if (d.t === "yesno") {
        if (b.dataset.v === "None") { A[key] = "None"; setTimeout(() => go(1), 380); }
        else { $("#fi").hidden = false; qEl.querySelector('[data-a="next"]').hidden = false; $("#fi").focus(); }
        return;
      }
      A[key] = b.dataset.v; setTimeout(() => go(1), 380); return;
    }
    const a = b.dataset.a;
    if (a === "back") { save(); go(-1); }
    if (a === "next" && save()) go(1);
    if (a === "close") closeFlow();
    if (a === "send") {
      b.disabled = true; b.textContent = "Sending…";
      const f = new URLSearchParams({csrf: flow.dataset.csrf, action: "reply", reply: A.reply});
      if (coming()) {
        f.append("fullname", A.fullname || ""); f.append("plus", A.plus || "no");
        f.append("companion", pair() ? A.companion || "" : "");
        f.append("food", A.food || ""); f.append("food2", pair() ? A.food2 || "" : "");
        f.append("music", A.music || ""); f.append("music2", pair() ? A.music2 || "" : "");
      }
      try {
        const r = await fetch(location.pathname, {method:"POST", body:f, credentials:"same-origin"});
        if (!r.ok) throw 0;
        sent = true; go(1);
      } catch { $("#ferr").textContent = W.error; b.disabled = false; b.textContent = W.save; }
    }
  });
  qEl.addEventListener("input", e => {
    const nx = qEl.querySelector('[data-a="next"]'), d = Q[seq()[step]];
    if (nx && d.t === "text" && !d.req) nx.textContent = e.target.value.trim() ? W.next : W.skip;
  });
  qEl.addEventListener("keydown", e => { if (e.key === "Enter" && e.target.tagName === "INPUT") { e.preventDefault(); if (save()) go(1); } });

  function openFlow(){ step = 0; render(); flow.classList.add("show"); body.classList.add("locked"); }
  function closeFlow(){
    flow.classList.remove("show"); body.classList.remove("locked");
    if (sent) { location.hash = "rsvp"; location.reload(); }
  }
  $("#rstart").addEventListener("click", openFlow);
  $("#rcard").addEventListener("click", openFlow);
  $("#rcard").addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openFlow(); } });
  $("#fclose").addEventListener("click", closeFlow);
  document.addEventListener("keydown", e => { if (e.key === "Escape" && flow.classList.contains("show")) closeFlow(); });
}
}
