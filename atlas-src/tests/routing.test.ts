import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseRoute, requestedFormat, sheetPath } from '../src/laminas/routing.ts';
test('Rutas de láminas, explorador y portada', () => {
  assert.deepEqual(parseRoute('#/'), { kind: 'home' });
  for (let id = 0; id < 6; id++)
    assert.deepEqual(parseRoute(sheetPath(id) + '?formato=v'), { kind: 'sheet', id });
  assert.deepEqual(parseRoute('#/explorar/Calidad'), { kind: 'explorer' });
  assert.deepEqual(parseRoute('#/lamina/99'), { kind: 'home' });
});
test('Formato explícito en query y hash', () => {
  assert.equal(requestedFormat('?formato=v', '#/'), 'v');
  assert.equal(requestedFormat('?formato=v', '#/lamina/02?formato=h'), 'h');
  assert.equal(requestedFormat('?formato=otro', '#/'), null);
});
