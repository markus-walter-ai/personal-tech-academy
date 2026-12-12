const test = require("node:test");
const assert = require("node:assert/strict");
const { replicaCount, fits, podCount, summarize } = require("../docs/javascripts/academy.js");
test("HPA worked example and rounding", () => {
  assert.equal(replicaCount(6, 75, 50), 9);
  assert.equal(replicaCount(3, 60, 50), 4);
  assert.equal(replicaCount(3, 0, 50), 0);
  assert.throws(() => replicaCount(3, 50, 0), RangeError);
});
test("scheduler checks CPU and memory independently", () => {
  assert.equal(fits({cpu:300,memory:64}, {cpu:250,memory:128}), false);
  assert.equal(fits({cpu:700,memory:512}, {cpu:250,memory:128}), true);
  assert.equal(fits({cpu:100,memory:512}, {cpu:250,memory:128}), false);
  assert.equal(fits({cpu:250,memory:128}, {cpu:250,memory:128}), true);
});
test("reconciliation model", () => {
  assert.equal(podCount(3, true), 2);
  assert.equal(podCount(3, false), 3);
  assert.equal(podCount(1, true), 0);
});
test("self-check summary counts known, open and untried", () => {
  const titles = ["a", "b", "c", "d"];
  assert.deepEqual(summarize(titles, {a: "known", b: "open", x: "known"}), {known: 1, open: 1, untried: 2, total: 4});
  assert.deepEqual(summarize([], {}), {known: 0, open: 0, untried: 0, total: 0});
});
