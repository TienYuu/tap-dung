import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';
import { ROOT } from '../tools/files.mjs';
import { checkTechnique, readMotion, Skeleton, TECHNIQUE } from '../vendor/three.min.js';

const read = file => readFileSync(join(ROOT, file));
const model = read('data/people/nguoi-mau.glb'), skeleton = Skeleton.fromGltf(JSON.parse(model.subarray(20, 20 + model.readUInt32LE(12))));
const moves = JSON.parse(read('data/catalog.json')).sections.flatMap(section => section.moves).filter(move => move.muscles);

test('bài calisthenics nào cũng có quy chuẩn kỹ thuật', () => {
  assert.deepEqual(moves.filter(({ id }) => !TECHNIQUE.moves[id]).map(({ id }) => id), []);
});

test('mọi bài calisthenics đạt quy chuẩn kỹ thuật (KY-THUAT.md ở kho nguoi-mau-3d)', () => {
  const wrong = [];
  for (const { id } of moves) {
    const file = read(`data/motion/${id}.bin`), { results } = checkTechnique(skeleton, readMotion(file.buffer.slice(file.byteOffset, file.byteOffset + file.length)), id);
    for (const { at, measure, value, min, max, time, ok } of results) if (!ok) wrong.push(`${id}: ${at} ${measure} ${value.toFixed(1)}, cần ${min ?? ''}..${max ?? ''}, lúc ${time.toFixed(1)} giây`);
  }
  assert.deepEqual(wrong, []);
});
