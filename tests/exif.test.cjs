// node --test tests/   The metadata reader on small files with known, invented fields.
const test = require("node:test"), assert = require("node:assert"), fs = require("node:fs"), path = require("node:path");
require(path.join(__dirname, "..", "exif.js")); const E = globalThis.EXIF;
const read = (f) => { const b = fs.readFileSync(path.join(__dirname, "files", f)); return E.readMeta(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };

for (const [f, fmt] of [["exif.jpg", "JPEG"], ["exif.png", "PNG"], ["exif.webp", "WebP"]]) {
  test(`reads time and place fields from ${fmt}`, () => {
    const m = read(f);
    assert.strictEqual(m.format, fmt);
    const x = m.fields;
    assert.strictEqual(x.make, "TestCam"); assert.strictEqual(x.model, "Model X"); assert.strictEqual(x.software, "Editor 2.0");
    assert.strictEqual(x.taken, "2026:08:10 16:31:05"); assert.strictEqual(x.offsetTaken, "+03:00"); assert.strictEqual(x.modified, "2026:08:11 09:00:00");
    assert.ok(Math.abs(x.gps.lat - -(1 + 17 / 60 + 11.04 / 3600)) < 1e-9); assert.ok(Math.abs(x.gps.lon - (36 + 49 / 60 + 1.92 / 3600)) < 1e-9);
    assert.strictEqual(x.gps.utcMs, Date.UTC(2026, 7, 10, 13, 31, 4));
    assert.strictEqual(x.gps.heading, 250.5);
  });
}

test("no metadata, a damaged file, and 3,000 randomly damaged or cut-short copies never throw", () => {
  assert.deepStrictEqual(read("none.jpg").fields, {});
  assert.doesNotThrow(() => read("damaged.jpg"));
  const good = fs.readFileSync(path.join(__dirname, "files", "exif.jpg"));
  let seed = 1; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  for (let i = 0; i < 3000; i++) {
    const b = Buffer.from(good); const n = 1 + Math.floor(rnd() * 8);
    for (let k = 0; k < n; k++) b[Math.floor(rnd() * b.length)] = Math.floor(rnd() * 256);
    const cut = b.subarray(0, Math.floor(rnd() * b.length) + 1);
    assert.doesNotThrow(() => E.readMeta(cut.buffer.slice(cut.byteOffset, cut.byteOffset + cut.length)));
  }
});

test("Exif date strings", () => {
  assert.deepStrictEqual(E.parseExifDate("2026:08:10 16:31:05"), { date: "2026-08-10", minute: 16 * 60 + 31, second: 5 });
  assert.strictEqual(E.parseExifDate("0000:00:00 00:00:00"), null);
  assert.strictEqual(E.parseExifDate(""), null);
  assert.strictEqual(E.parseExifDate("2026:02:31 10:00:00"), null);
  assert.strictEqual(E.parseExifDate("2026:13:01 10:00:00"), null);
});

test("big-endian (Motorola) Exif", () => {
  const x = read("bigendian.jpg").fields;
  assert.strictEqual(x.taken, "2025:12:31 23:59:58"); assert.strictEqual(x.offsetTaken, "-05:00");
});

test("hostile text in metadata is read as-is and escaped for display", () => {
  const x = read("hostile.jpg").fields;
  assert.ok(x.make.includes("<img"), "the reader returns the raw text");
  for (const v of [x.make, x.software, x.offsetTaken]) {
    const shown = E.escapeHtml(v);
    assert.ok(!/[<>"']/.test(shown), shown);
  }
});
