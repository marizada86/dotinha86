import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { readWheelRequest, saveWheelRequest, wheelSlices, wheelStop } from "../src/wheel.js";

const numbers = JSON.parse(readFileSync(new URL("../../tests/fixtures/manual_numbers.json", import.meta.url)));
const odds = new Map(Object.entries(numbers).filter(([key]) => key.startsWith("wheel.odds."))
  .map(([key, chance]) => [key.slice("wheel.odds.".length), chance]));
const withoutVip = new Map(odds);
withoutVip.delete("vip");
assert.deepEqual(wheelSlices(odds).map(([id]) => id).sort(), [...odds.keys()].sort());
assert.equal(wheelSlices(withoutVip).some(([id]) => id === "vip"), false);

for (const table of [odds, withoutVip]) {
  let rotation = 0;
  for (const winner of odds.keys()) {
    const slices = wheelSlices(table, winner);
    const target = wheelStop(slices, winner, rotation);
    const center = (slices.findIndex(([id]) => id === winner) + 0.5) * 360 / slices.length;
    assert.ok(target > rotation + 4 * 360);
    assert.ok(Math.abs((target + center) % 360) < 1e-8);
    rotation = target;
  }
}
assert.equal(wheelStop(wheelSlices(odds), "fragments_1"), null);

const entries = new Map();
const storage = { getItem: (key) => entries.get(key), setItem: (key, value) => entries.set(key, value),
  removeItem: (key) => entries.delete(key) };
for (const mode of ["single", "all"]) {
  const pending = { id: "4fca063a-26e2-4edf-baaa-89e4cd735ab6", mode };
  saveWheelRequest(7, pending, storage);
  assert.deepEqual(readWheelRequest(7, storage), pending);
  assert.equal(readWheelRequest(8, storage), null);
  saveWheelRequest(7, null, storage);
  assert.equal(readWheelRequest(7, storage), null);
}
console.log("ok: fatias dos prêmios, parada da roda e retomada do giro");
