/* Small, offline teaching widgets. No storage, network requests or personal data. */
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

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { replicaCount, fits, podCount };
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
  const widgets = { reconciliation, scheduler, hpa };
  function init() {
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
