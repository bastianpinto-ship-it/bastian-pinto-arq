import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import { expandPublic, groupPublic, publicGeoJSON, publicCSV } from '../src/explorer/publicData.ts';
import { metrics, selectRecords, initialFilters } from '../src/domain.ts';
test('public aggregates preserve totals, filters and spatial generalization', () => {
  const data = JSON.parse(fs.readFileSync('public/data/public/explorer.json', 'utf8'));
  const rows = expandPublic(data);
  assert.equal(rows.length, 23971);
  assert.equal(metrics(rows).alerts, 482);
  assert.equal(selectRecords(rows, { ...initialFilters }, true).length, 3819);
  assert.equal(
    selectRecords(rows, { ...initialFilters, region: 'Metropolitana de Santiago' }).length,
    11087,
  );
  assert.equal(
    groupPublic(rows).reduce((n, g) => n + g.count, 0),
    23971,
  );
  for (const r of rows)
    for (const c of r.geometry.coordinates)
      assert.ok(Math.abs(c * 100 - Math.round(c * 100)) < 1e-8);
  const exported = publicGeoJSON(rows);
  assert.equal(
    exported.features.reduce((n, f) => n + f.properties.recuento, 0),
    23971,
  );
  assert.doesNotMatch(
    JSON.stringify(exported),
    /objectid|codigo_vu|excel_row|cantidad_t_raw|retc_code/,
  );
  assert.doesNotMatch(publicCSV(rows), /objectid|codigo_vu|excel_row/);
});
test('public release hashes and strict payload fields', () => {
  const authorization = JSON.parse(
    fs.readFileSync('public/data/public/authorization.json', 'utf8'),
  );
  assert.equal(authorization.autorizado, true);
  for (const [file, hash] of Object.entries(authorization.datasets)) {
    const bytes = fs.readFileSync('public/data/public/' + file);
    assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'), hash);
    assert.doesNotMatch(
      bytes.toString(),
      /"(?:rut|titular|codigo_vu_|objectid|excel_row|code|retc_code|cantidad_t_raw)"\s*:/i,
    );
  }
});
