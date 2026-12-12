/* Small, offline teaching widgets and study aids. No network requests. Self-check marks stay in this browser only (localStorage). */
(function () {
  "use strict";
  const replicaCount = (replicas, utilization, target) => {
    if (!Number.isInteger(replicas) || replicas < 1 ||
        !Number.isFinite(utilization) || utilization < 0 ||
        !Number.isFinite(target) || target <= 0) throw new RangeError("Invalid HPA inputs");
    return Math.ceil(replicas * utilization / target);
  };
  const fits = (node, request) => node.cpu >= request.cpu && node.memory >= request.memory;
  const podCount = (desired, missing) => desired - (missing ? 1 : 0);
  // Self-check summary: states maps question title -> "known" | "open".
  const summarize = (titles, states) => {
    let known = 0, open = 0;
    titles.forEach(t => { if (states[t] === "known") known++; else if (states[t] === "open") open++; });
    return { known, open, untried: titles.length - known - open, total: titles.length };
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { replicaCount, fits, podCount, summarize };
  }
  if (typeof document === "undefined") return;

  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  };
  function add(parent, ...children) { parent.append(...children); return parent; }
  function stat(parent, label, initial) {
    const value = el("strong", "", initial);
    add(parent, add(el("div", "academy-stat"), el("span", "", label), value));
    return value;
  }
  function range(parent, label, min, max, step, initial, unit, onChange) {
    const wrap = el("label", "academy-control");
    const input = el("input");
    input.type = "range"; input.min = min; input.max = max; input.step = step; input.value = initial;
    input.setAttribute("aria-label", label);
    const value = el("output", "", initial + unit);
    input.addEventListener("input", () => { value.textContent = input.value + unit; onChange(Number(input.value)); });
    add(wrap, el("span", "", label), value, input);
    parent.append(wrap);
    return input;
  }
  function status(parent) {
    const line = el("p", "academy-caption");
    line.setAttribute("role", "status");
    line.setAttribute("aria-live", "polite");
    parent.append(line);
    return line;
  }
  function reconciliation(root) {
    let desired = 3, missing = false;
    const controls = el("div", "academy-controls");
    const stats = el("div", "academy-stat-grid");
    const want = stat(stats, "Desired Pods", "3");
    const actual = stat(stats, "Current Pods", "3");
    const pods = el("div", "academy-pods");
    const button = el("button", "academy-action", "Simulate Pod loss");
    button.type = "button";
    add(root, controls, stats, pods, button);
    const line = status(root);
    function draw() {
      want.textContent = String(desired);
      actual.textContent = String(podCount(desired, missing));
      pods.replaceChildren();
      for (let i = 0; i < desired; i++) {
        const lost = missing && i === desired - 1;
        const pod = add(el("div", "academy-pod"), el("span", "", "Pod " + (i + 1)), el("small", "", lost ? "Missing" : "Present"));
        pod.dataset.state = lost ? "missing" : "present";
        pods.append(pod);
      }
      button.textContent = missing ? "Simulate replacement" : "Simulate Pod loss";
      line.textContent = missing ? "The controller observes a difference. A replacement needs a suitable Node and image." : "The desired count is reached in this simplified model.";
    }
    range(controls, "Desired replicas", 1, 5, 1, desired, "", n => { desired = n; missing = false; draw(); });
    button.addEventListener("click", () => { missing = !missing; draw(); });
    draw();
  }
  function scheduler(root) {
    const req = { cpu: 250, memory: 128 };
    const nodes = [{ name: "Node A", cpu: 300, memory: 64 }, { name: "Node B", cpu: 700, memory: 512 }];
    const controls = el("div", "academy-controls"), cards = el("div", "academy-stat-grid");
    add(root, controls, cards);
    const line = status(root);
    function draw() {
      cards.replaceChildren();
      const suitable = [];
      for (const n of nodes) {
        const ok = fits(n, req);
        const reason = ok ? "Fits resource requests" : (n.cpu < req.cpu && n.memory < req.memory ? "Not enough CPU or memory" : n.cpu < req.cpu ? "Not enough CPU" : "Not enough memory");
        if (ok) suitable.push(n.name);
        const card = add(el("div", "academy-node"), el("strong", "", n.name), el("p", "", n.cpu + "m CPU · " + n.memory + "Mi memory"), el("span", "", reason));
        card.dataset.fit = String(ok);
        cards.append(card);
      }
      line.textContent = suitable.length ? "Eligible by resources: " + suitable.join(", ") + ". Real scheduling also considers other constraints and scores." : "No Node fits these requests. The Pod can remain Pending.";
    }
    range(controls, "CPU request", 50, 900, 50, req.cpu, "m", n => { req.cpu = n; draw(); });
    range(controls, "Memory request", 32, 768, 32, req.memory, "Mi", n => { req.memory = n; draw(); });
    draw();
  }
  function hpa(root) {
    let current = 6, utilization = 75, target = 50;
    const controls = el("div", "academy-controls"), stats = el("div", "academy-stat-grid");
    add(root, controls, stats);
    const result = stat(stats, "Calculated desired replicas", "9");
    const line = status(root);
    function draw() {
      const n = replicaCount(current, utilization, target);
      result.textContent = String(n);
      line.textContent = "ceil(" + current + " × " + utilization + " / " + target + ") = " + n + ". Real HPA behavior also depends on replica limits, metrics and scaling rules.";
    }
    range(controls, "Current replicas", 1, 12, 1, current, "", n => { current = n; draw(); });
    range(controls, "Current CPU utilization", 10, 150, 5, utilization, "%", n => { utilization = n; draw(); });
    range(controls, "Target CPU utilization", 20, 90, 5, target, "%", n => { target = n; draw(); });
    draw();
  }

  // Study aids (LEARNING_DESIGN.md): review mode and self-check on pages with key ideas or questions.
  const storeKey = () => "academy:selfcheck:" + location.pathname;
  function load() { try { return JSON.parse(localStorage.getItem(storeKey()) || "{}"); } catch (_) { return {}; } }
  function save(states) { try { localStorage.setItem(storeKey(), JSON.stringify(states)); } catch (_) { /* storage unavailable */ } }
  function study() {
    const article = document.querySelector("article.md-content__inner") || document.querySelector("article");
    if (!article || article.dataset.academyStudy === "true") return;
    const questions = [...article.querySelectorAll("details.question")];
    const hasIdeas = article.querySelector(".admonition.tip") !== null;
    if (!questions.length && !hasIdeas) return;
    article.dataset.academyStudy = "true";
    const titles = questions.map(d => (d.querySelector("summary") || d).textContent.trim());
    let states = load();
    const bar = el("div", "academy-study-bar");
    const score = el("span", "academy-study-score");
    const refresh = () => {
      const s = summarize(titles, states);
      score.textContent = s.total ? "Self-check: " + s.known + " of " + s.total + " known, " + s.open + " to repeat" : "";
      questions.forEach((d, i) => { d.dataset.selfcheck = states[titles[i]] || ""; });
    };
    if (hasIdeas) {
      const review = el("button", "academy-study-button", "Review mode");
      review.type = "button";
      review.setAttribute("aria-pressed", "false");
      review.addEventListener("click", () => {
        const on = article.classList.toggle("academy-review");
        review.setAttribute("aria-pressed", String(on));
        review.textContent = on ? "Show full page" : "Review mode";
      });
      bar.append(review);
    }
    if (questions.length) {
      const repeat = el("button", "academy-study-button", "Only questions to repeat");
      repeat.type = "button";
      repeat.setAttribute("aria-pressed", "false");
      repeat.addEventListener("click", () => {
        const on = article.classList.toggle("academy-repeat");
        repeat.setAttribute("aria-pressed", String(on));
      });
      const reset = el("button", "academy-study-button", "Reset");
      reset.type = "button";
      reset.addEventListener("click", () => { states = {}; save(states); refresh(); });
      bar.append(repeat, reset, score);
      questions.forEach((d, i) => {
        const marks = el("div", "academy-selfcheck");
        [["known", "I knew it"], ["open", "Repeat later"]].forEach(([value, label]) => {
          const b = el("button", "academy-study-button", label);
          b.type = "button";
          b.addEventListener("click", () => { states[titles[i]] = value; save(states); refresh(); d.open = false; });
          marks.append(b);
        });
        d.append(marks);
      });
    }
    const title = article.querySelector("h1");
    if (title) title.after(bar); else article.prepend(bar);
    refresh();
  }
  const widgets = { reconciliation, scheduler, hpa };
  function init() {
    try { study(); } catch (_) { /* study aids are optional */ }
    document.querySelectorAll("[data-academy-widget]").forEach(box => {
      if (box.dataset.academyReady === "true") return;
      const render = widgets[box.dataset.academyWidget];
      if (!render) return;
      const fallback = box.querySelector(".academy-fallback");
      const interactive = el("div", "academy-interactive");
      try {
        render(interactive);
        box.append(interactive);
        if (fallback) fallback.hidden = true;
        box.dataset.academyReady = "true";
      } catch (_) {
        // Keep the static explanation visible if enhancement fails.
        interactive.remove();
      }
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init, { once: true });
  else init();
  if (typeof document$ !== "undefined" && document$ && typeof document$.subscribe === "function") document$.subscribe(init);
})();
