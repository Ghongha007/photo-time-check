// node --test tests/   The sun maths and time zone handling, without a browser.
const test = require("node:test"), assert = require("node:assert"), path = require("node:path");
require(path.join(__dirname, "..", "sun.js")); const S = globalThis.SUN;
const ref = require("./sun_reference.json");

test("sun position matches the Python shadow-diagram script", () => {
  let worst = 0;
  for (const [lat, lon, ms, az, el] of ref) {
    const p = S.sunPosition(lat, lon, ms);
    worst = Math.max(worst, Math.abs(p.el - el), Math.abs(el) < 85 ? S.angleDiff(p.az, az) : 0);   // azimuth is undefined straight up or down
  }
  assert.ok(worst < 1e-6, `largest difference ${worst} degrees`);
});

test("offsets and zone names", () => {
  assert.strictEqual(S.parseOffset("+03:00"), 180); assert.strictEqual(S.parseOffset("-05:30"), -330);
  assert.strictEqual(S.parseOffset("+4:75"), null); assert.strictEqual(S.parseOffset("+15:00"), null);
  assert.strictEqual(S.zoneOffset("Africa/Nairobi", Date.UTC(2026, 7, 10)), 180);
  assert.strictEqual(S.zoneOffset("Europe/London", Date.UTC(2026, 0, 10)), 0);
  assert.strictEqual(S.zoneOffset("Europe/London", Date.UTC(2026, 6, 10)), 60);
  assert.strictEqual(S.zoneOffset("Asia/Kathmandu", Date.UTC(2026, 6, 10)), 345);
  assert.strictEqual(S.zoneOffset("Not/AZone", Date.UTC(2026, 6, 10)), null);
});

test("local time to UTC, including a daylight-saving day", () => {
  assert.strictEqual(S.localToUtc("2026-08-10", 16 * 60 + 30, "+03:00"), Date.UTC(2026, 7, 10, 13, 30));
  assert.strictEqual(S.localToUtc("2026-03-29", 12 * 60, "Europe/London"), Date.UTC(2026, 2, 29, 11, 0));   // after clocks go forward
  assert.strictEqual(S.localToUtc("2026-03-29", 0, "Europe/London"), Date.UTC(2026, 2, 29, 0, 0));
});

test("windows: the osint-visuals Nairobi example", () => {
  const q = { lat: -1.2864, lon: 36.8172, date: "2026-08-10", tz: "+03:00", shadowAz: 250, tolerance: 6, elev: null, ratioTolerance: 2 };
  const d = S.analyseDay(q);
  assert.ok(d.windows.length >= 1);
  for (const w of d.windows) for (const m of [w.from, w.to]) assert.ok(S.checkTime(q, m).fits);
  assert.ok(!S.checkTime(q, d.windows[0].from - 2).fits || !S.checkTime(q, d.windows[0].to + 2).fits);
  // a shadow pointing west-south-west means the sun is in the east-north-east: morning
  assert.ok(d.windows.every((w) => w.to < 12 * 60), JSON.stringify(d.windows.map((w) => [S.hm(w.from), S.hm(w.to)])));
});

test("height and shadow length fix the sun's elevation", () => {
  const q = { lat: 51.5, lon: -0.12, date: "2026-06-21", tz: "Europe/London", shadowAz: null, tolerance: 5, elev: 45, ratioTolerance: 1 };
  const d = S.analyseDay(q);
  assert.strictEqual(d.windows.length, 2, "length alone fits once in the morning and once in the afternoon");
});

test("clock display and clock-change days", () => {
  assert.strictEqual(S.hm(16 * 60 + 59 + 40 / 60), "16:59"); assert.strictEqual(S.hm(23 * 60 + 59.75), "23:59"); assert.strictEqual(S.hm(600), "10:00");
  assert.strictEqual(S.localStatus("2026-03-08", 150, "America/New_York"), "missing");   // 02:30 skipped
  assert.strictEqual(S.localStatus("2026-11-01", 90, "America/New_York"), "twice");     // 01:30 happens twice
  assert.strictEqual(S.localStatus("2026-06-01", 600, "Europe/Berlin"), "");
  assert.strictEqual(S.localStatus("2026-06-01", 600, "+03:00"), "");
});

test("the sun at the horizon counts as up (refraction)", () => {
  const q = { lat: -1.2864, lon: 36.8172, date: "2026-08-10", tz: "+03:00", shadowAz: 250, tolerance: 6, elev: null, ratioTolerance: 2 };
  const first = S.analyseDay(q).windows[0];
  assert.ok(first.el1 < 0 && first.el1 > S.HORIZON, `window starts at ${first.el1}°`);
  assert.strictEqual(S.checkInstant(q, Date.UTC(2026, 7, 10, 1, 0)).fits, false);   // 04:00 local: night
});

test("date ranges", () => {
  assert.strictEqual(S.addDays("2026-02-27", 2), "2026-03-01"); assert.strictEqual(S.daysBetween("2026-01-01", "2026-12-31"), 364);
  assert.deepStrictEqual(S.dateRuns(["2026-08-01", "2026-08-02", "2026-08-05"]), [["2026-08-01", "2026-08-02"], ["2026-08-05", "2026-08-05"]]);
  const q = { lat: -1.2864, lon: 36.8172, tz: "+03:00", shadowAz: 250, tolerance: 6, elev: null, ratioTolerance: 2 };
  const r = S.analyseRange(q, "2026-08-08", "2026-08-12");
  assert.strictEqual(r.length, 5);
  const one = S.analyseDay({ ...q, date: "2026-08-10" });
  assert.deepStrictEqual(r[2].windows, one.windows, "each day matches the single-day result");
});

test("measuring on a straight-down image", () => {
  // reference line pointing straight up the image, known to run due east (90°): the image is rotated so east is up
  const up = [[100, 200], [100, 100]];
  assert.strictEqual(S.measureOnImage([[0, 0], [100, 0]], up, 90).az, 180);    // shadow to the image's right = south
  assert.strictEqual(S.measureOnImage([[0, 0], [0, 100]], up, 90).az, 270);    // shadow down the image = west
  assert.strictEqual(S.measureOnImage([[0, 0], [0, -100]], [[0, 0], [100, 0]], 0).az, 270);   // ref to the right is north: up = west
  const m = S.measureOnImage([[0, 0], [400, 0]], [[0, 0], [0, -400]], 0);
  assert.ok(m.margin >= 2 && m.margin <= 3, String(m.margin));
  assert.ok(S.measureOnImage([[0, 0], [20, 0]], [[0, 0], [0, -20]], 0).margin > 20, "short lines give a wide margin");
});

test("the straight-down example gives back the time it was drawn for", () => {
  require(path.join(__dirname, "..", "examples.js")); const m = globalThis.PTC_EXAMPLES.measure;
  const r = S.measureOnImage(m.shadow, m.ref, m.bearing);
  assert.ok(S.angleDiff(r.az, m.truth.shadow_az) < 0.2, `${r.az} vs ${m.truth.shadow_az}`);
  const shadowM = r.shadowPx * m.refLen / r.refPx, el = Math.atan2(m.height, shadowM) * 180 / Math.PI;
  assert.ok(Math.abs(el - m.truth.sun_el) < 0.2, `${el} vs ${m.truth.sun_el}`);
  const q = { lat: -1.2864, lon: 36.8172, date: "2026-08-10", tz: "+03:00", shadowAz: r.az, tolerance: r.margin, elev: el, ratioTolerance: 3 };
  assert.ok(S.checkTime(q, 8 * 60 + 30).fits);
});
