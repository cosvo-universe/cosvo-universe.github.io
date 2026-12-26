/* Shared behaviour for the About, Contact, Privacy and Terms pages */
(() => {
  const $ = s => document.querySelector(s), C = window.COSVO || {};
  const calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
  $("#menu").onclick = () => $("#menu").setAttribute("aria-expanded", $("#nl").classList.toggle("open"));
  const glass = () => $("header").classList.toggle("sc", scrollY > 16);
  addEventListener("scroll", glass, { passive: true }); glass();
  const year = $("#yr"); if (year) year.textContent = new Date().getFullYear();

  // Background stars, as on the main site
  const c = $("#sky"), x = c.getContext("2d"); let stars = [], w = 0, h = 0;
  const size = () => { w = c.width = innerWidth; h = c.height = innerHeight;
    stars = Array.from({ length: Math.min(160, w * h / 7000 | 0) }, () => ({ x: Math.random() * w, y: Math.random() * h, r: Math.random() * 1.2 + .25, p: Math.random() * 6.3, s: Math.random() * .02 + .004 })); };
  const draw = () => { x.clearRect(0, 0, w, h); for (const s of stars) { x.fillStyle = `rgba(200,235,255,${.3 + .7 * Math.abs(Math.sin(s.p += calm ? 0 : s.s))})`; x.beginPath(); x.arc(s.x, s.y, s.r, 0, 6.3); x.fill(); } if (!calm) requestAnimationFrame(draw); };
  size(); draw(); addEventListener("resize", () => { if (innerWidth !== w) { size(); if (calm) draw(); } });

  // Contact form: validates, then either posts to a configured form service or prepares an email in the visitor's own mail app.
  const form = $("#cf"); if (!form) return;
  const status = $("#st"), button = $("#cb");
  const rules = {
    cn: [v => v.length >= 2, "Please enter your name."],
    ce: [v => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v), "Please enter a valid email address."],
    cs: [v => v.length >= 3, "Please add a subject (at least 3 characters)."],
    cm: [v => v.length >= 10, "Please write a message of at least 10 characters."] };
  const check = id => { const el = $("#" + id), ok = rules[id][0](el.value.trim()); el.setAttribute("aria-invalid", String(!ok)); $("#e-" + id).textContent = ok ? "" : rules[id][1]; return ok; };
  Object.keys(rules).forEach(id => $("#" + id).addEventListener("input", () => { if ($("#" + id).getAttribute("aria-invalid") === "true") check(id); }));
  const say = (kind, text, link) => {
    status.hidden = false; status.className = "out" + (kind ? " " + kind : ""); status.replaceChildren(document.createTextNode(text));
    if (link) { status.append(document.createElement("br"), link); } };
  const mailto = () => { const a = document.createElement("a"), body = `${$("#cm").value.trim()}\n\nFrom: ${$("#cn").value.trim()} <${$("#ce").value.trim()}>`;
    a.className = "btn"; a.style.marginTop = "12px"; a.textContent = "Open in my email app";
    a.href = `mailto:${C.contactEmail}?subject=${encodeURIComponent($("#cs").value.trim())}&body=${encodeURIComponent(body)}`; return a; };
  form.addEventListener("submit", async e => {
    e.preventDefault();
    const bad = Object.keys(rules).filter(id => !check(id));
    if (bad.length) { say("er", "Please fix the highlighted fields and try again."); $("#" + bad[0]).focus(); return; }
    if (form.elements._gotcha && form.elements._gotcha.value) return;
    if (!C.formEndpoint) { say("", "Your message is ready, but nothing has been sent yet. Press the button below to open it in your email app, then press Send there.", mailto()); return; }
    button.disabled = true; say("", "Sending…");
    try {
      const r = await fetch(C.formEndpoint, { method: "POST", headers: { Accept: "application/json" }, body: new FormData(form) });
      if (!r.ok) throw new Error(r.status);
      form.reset(); say("ok", "Thank you. Your message was sent.");
    } catch (err) { say("er", "Sorry, your message could not be sent. You can email us directly instead.", mailto()); }
    finally { button.disabled = false; }
  });
})();
