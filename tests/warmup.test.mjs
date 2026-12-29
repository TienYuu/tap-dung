import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

const store = new Map();
globalThis.localStorage = { getItem: key => store.get(key) ?? null, setItem: (key, value) => store.set(key, String(value)), removeItem: key => store.delete(key) };

const { indexMoves } = await import('../src/core/catalog.js');
const { recordOf } = await import('../src/core/journal.js');
const { wholeForms } = await import('../src/core/plans.js');
const { setPref } = await import('../src/core/prefs.js');
const { saveProfile } = await import('../src/core/profile.js');
const { findSample, muscleSets, workoutOf } = await import('../src/core/samples.js');
const { Session } = await import('../src/core/session.js');
const { secondsOfSets, sessionSets, wrapOf } = await import('../src/core/warmup.js');
const { cleanWorkouts, setsOf } = await import('../src/core/workouts.js');
const { ROOT } = await import('../tools/files.mjs');

const read = file => JSON.parse(readFileSync(join(ROOT, file), 'utf8'));
const catalog = read('data/catalog.json'), samples = read('data/samples.json'), moves = indexMoves(catalog);
const plan = (...ids) => ({ id: 'a1', name: '', rounds: 1, roundRest: 0, last: null, items: ids.map(move => ({ move, sets: 3, kind: 'reps', amount: 10, rest: 60 })) });
const namesOf = list => list.map(({ id }) => id);

test('bài mẫu nào cũng được khởi động và giãn đúng nhóm cơ tập nhiều nhất', () => {
  for (const sample of samples.kinds.flatMap(kind => kind.samples).filter(({ short }) => !short)) {
    const workout = workoutOf(sample, moves), { warm, stretch } = wrapOf(workout, moves), [top] = muscleSets(workout, moves, 'main')[0];
    assert.ok(warm.length >= 3 && warm.length <= 6, `${sample.id}: ${warm.length} động tác khởi động`);
    assert.ok(stretch.length >= 1 && stretch.length <= 5, `${sample.id}: ${stretch.length} động tác giãn cơ`);
    assert.ok(stretch.some(({ muscles }) => [...muscles.main, ...muscles.support].includes(top)), `${sample.id}: chưa giãn ${top}`);
    const sets = sessionSets(workout, moves), minutes = part => secondsOfSets(sets.filter(set => set.part === part)) / 60;
    assert.ok(minutes('warm') < 7 && minutes('stretch') < 7, `${sample.id}: phần ghép thêm quá dài`);
  }
});

test('chọn theo nhóm cơ của bài', () => {
  const legs = wrapOf(plan('squat', 'lunge'), moves), push = wrapOf(plan('chong-day'), moves);
  assert.ok(namesOf(legs.stretch).includes('gc-dui-truoc') && !namesOf(legs.stretch).includes('gc-nguc-cua'));
  assert.ok(namesOf(push.stretch).includes('gc-nguc-cua') && !namesOf(push.stretch).includes('gc-dui-sau'));
  assert.equal(push.warm[0].id, 'kd-nang-goi');
  assert.ok(namesOf(push.warm).includes('af-co-tay') && !namesOf(legs.warm).includes('af-co-tay'), 'chỉ bài chống tay mới cần lắc cổ tay');
});

test('không ghép khi không cần', () => {
  for (const form of wholeForms(catalog.sections, moves)) assert.deepEqual(sessionSets(form, moves), setsOf(form));
  assert.deepEqual(wrapOf(plan('kd-vong-tay', 'squat'), moves).warm, []);
  assert.ok(wrapOf(plan('kd-vong-tay', 'squat'), moves).stretch.length);
  assert.deepEqual(wrapOf(plan('gc-co'), moves), { warm: [], stretch: [] });
  setPref('warmup', false); setPref('stretch', false);
  assert.deepEqual(sessionSets(plan('squat'), moves), setsOf(plan('squat')));
  setPref('warmup', true); setPref('stretch', true);
});

test('bài dưới 5 phút không ghép gì, sửa cho dài ra thì ghép lại', () => {
  for (const sample of samples.kinds.flatMap(kind => kind.samples).filter(({ short }) => short)) {
    const workout = workoutOf(sample, moves), [kept] = cleanWorkouts([{ ...workout, id: 'a1' }]);
    assert.deepEqual(sessionSets(workout, moves), setsOf(workout));
    assert.equal(kept.short, true, 'lưu về vẫn là bài ngắn');
    assert.ok(wrapOf({ ...kept, rounds: 4 }, moves).stretch.length);
  }
});

test('bỏ động tác dồn lực vào chỗ đau', () => {
  saveProfile({ issues: ['knee', 'elbow', 'balance'] });
  const { warm, stretch } = wrapOf(plan('squat', 'chong-day'), moves);
  assert.ok([...warm, ...stretch].every(({ avoid = [] }) => !avoid.some(id => ['knee', 'elbow', 'balance'].includes(id))));
  assert.ok(warm.length && stretch.length);
  saveProfile({ issues: [] });
});

test('khởi động và giãn cơ không tính vào số hiệp và nhật ký', () => {
  const sets = sessionSets(plan('squat'), moves), session = new Session(sets, { entry: 'x' }), first = sets.findIndex(set => !set.part);
  session.next(); session.next();
  assert.deepEqual([session.done, session.total, session.index], [0, 3, 1]);
  session.skipPart();
  assert.deepEqual([session.index, session.phase], [first, 'ready']);
  for (let i = 0; i < 3; i++) { session.next(); session.next(); }
  assert.equal(session.current.part, 'stretch');
  assert.equal(session.left, 30);
  session.next(); session.next();
  session.skipPart();
  assert.equal(session.phase, 'done');
  const record = recordOf(session, { id: 'a1', name: 'Thử' }, '2026-12-27');
  assert.equal(record.total, 3);
  assert.deepEqual(record.entries.map(({ move, sets: list }) => [move, list.length]), [['squat', 3]]);
});

test('giãn từng bên thì mỗi bên một lượt', () => {
  const sides = sessionSets(plan('squat'), moves).filter(set => set.move === 'gc-dui-truoc').map(({ side, turn }) => [side, turn]);
  assert.deepEqual(sides, [['Bên trái', 0], ['Bên phải', 1]]);
});
