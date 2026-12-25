import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

const store = new Map();
globalThis.localStorage = { getItem: key => store.get(key) ?? null, setItem: (key, value) => store.set(key, String(value)), removeItem: key => store.delete(key) };

const { filterMoves, indexMoves } = await import('../src/core/catalog.js');
const { exportBackup, importBackup } = await import('../src/core/backup.js');
const { keepSession, Session, unfinished } = await import('../src/core/session.js');
const { amountText, clamp, cleanWorkouts, findWorkout, itemFor, LIMITS, removeWorkout, saveWorkout, secondsOf, setsOf, withKnownMoves } = await import('../src/core/workouts.js');
const { planOf } = await import('../tools/build.mjs');
const { ROOT } = await import('../tools/files.mjs');

const catalog = JSON.parse(readFileSync(join(ROOT, 'data/catalog.json'), 'utf8'));
const moves = indexMoves(catalog);
const item = (move, sets, kind, amount, rest) => ({ move, sets, kind, amount, rest });
const workout = { id: 'a1', name: 'Thử', rounds: 2, roundRest: 90, last: null, items: [item('squat', 2, 'reps', 12, 60), item('plank', 1, 'time', 30, 20)] };

test('số hiệp gợi ý đọc đúng từ câu dose', () => {
  assert.deepEqual(planOf('3 hiệp, mỗi hiệp 8 đến 15 lần mỗi chân. Nghỉ 1 đến 2 phút.'), { sets: 3, kind: 'reps', amount: 8, each: 'mỗi chân', rest: 60 });
  assert.deepEqual(planOf('3 lần mỗi bên, mỗi lần 15 đến 45 giây. Nghỉ 30 giây.'), { sets: 6, kind: 'time', amount: 15, each: undefined, rest: 30 });
  assert.equal(planOf('3 hiệp, mỗi hiệp dừng khi còn sức làm thêm 2 lần. Nghỉ 2 phút.').amount, 6);
  assert.deepEqual(planOf('Mỗi bên 3 lần, trái phải xen kẽ.', true), { sets: 1, kind: 'reps', amount: 3, rest: 0 });
});

test('động tác nào cũng thêm được vào bài mà không bị sửa số', () => {
  for (const move of moves.values()) {
    const { each, ...plan } = move.plan;
    assert.deepEqual(itemFor(move), { move: move.id, ...plan }, move.id);
    assert.ok(secondsOf({ ...workout, items: [itemFor(move)] }, moves) > 0, move.id);
    assert.match(amountText(itemFor(move), move), /^\d+ (lần|lượt|giây)/);
  }
});

test('trải bài thành từng hiệp, nghỉ đúng chỗ', () => {
  const sets = setsOf(workout);
  assert.deepEqual(sets.map(set => [set.move, set.set, set.round, set.rest]), [
    ['squat', 1, 1, 60], ['squat', 2, 1, 60], ['plank', 1, 1, 90], ['squat', 1, 2, 60], ['squat', 2, 2, 60], ['plank', 1, 2, 0],
  ]);
  assert.equal(secondsOf(workout, moves), 4 * 12 * 3.5 + 2 * 30 + 4 * 60 + 90);
});

test('buổi tập đi đúng thứ tự và tự hết giờ', () => {
  const session = new Session(setsOf(workout));
  assert.equal(session.phase, 'ready');
  assert.equal(session.tick(9), false);
  assert.equal(session.tick(1), true);
  assert.deepEqual([session.phase, session.left], ['work', null], 'tính theo lần thì chờ người tập bấm');
  assert.equal(session.tick(40), false);
  session.next();
  assert.deepEqual([session.phase, session.left, session.index], ['rest', 60, 1]);
  session.extend(15);
  assert.equal(session.left, 75);
  session.paused = true;
  assert.equal(session.tick(500), false);
  session.paused = false;
  session.tick(3000); // máy ngủ quên: chỉ sang một pha
  assert.deepEqual([session.phase, session.index], ['work', 1]);
  session.next();
  session.next();
  assert.deepEqual([session.phase, session.left], ['work', 30]);
  session.jump(-1);
  assert.deepEqual([session.phase, session.index], ['ready', 1]);
  session.jump(4);
  session.next();
  session.tick(30);
  assert.deepEqual([session.phase, session.done], ['done', 3]);
  const last = new Session(setsOf(workout), { index: 5 });
  last.jump(1);
  assert.equal(last.phase, 'done', 'bỏ qua hiệp cuối thì xong bài');
});

test('tập tiếp được buổi dở, trừ khi bài đã sửa hoặc đã lâu', () => {
  const session = new Session(setsOf(workout));
  session.next();
  keepSession('a1', session, 1000);
  assert.equal(unfinished('a1', 6, 2000), null, 'chưa xong hiệp nào thì coi như chưa tập');
  session.next();
  keepSession('a1', session, 1000);
  assert.deepEqual(unfinished('a1', 6, 2000), { index: 1, done: 1, spent: 0 });
  assert.equal(unfinished('a1', 7, 2000), null);
  assert.equal(unfinished('b2', 6, 2000), null);
  assert.equal(unfinished('a1', 6, 1000 + 4 * 3600 * 1000), null);
  session.enter('done', null);
  keepSession('a1', session, 1000);
  assert.equal(unfinished('a1', 6, 2000), null);
});

test('dữ liệu hỏng không làm hỏng danh sách bài', () => {
  assert.deepEqual(cleanWorkouts('hỏng'), []);
  const [only, ...others] = cleanWorkouts([null, { id: '../x' }, { id: 'ok', name: 5, rounds: 999, items: [{ move: '<img>' }, { move: 'squat', sets: 'nhiều', kind: 'x', amount: -4 }] }, { id: 'ok' }]);
  assert.equal(others.length, 0);
  assert.deepEqual(only, { id: 'ok', name: '', rounds: LIMITS.rounds[1], roundRest: 60, last: null, items: [item('squat', 3, 'reps', 1, 60)] });
  assert.equal(clamp('', 'sets', 3), 3);
  assert.equal(clamp('4.4', 'sets', 3), 4);
  assert.equal(withKnownMoves({ items: [item('khong-co', 1, 'reps', 1, 0), item('squat', 1, 'reps', 1, 0)] }, moves).items.length, 1);
});

test('sao lưu gồm cả bài tập, mở lại không mất bài đang có', () => {
  saveWorkout(workout);
  const file = exportBackup();
  removeWorkout('a1');
  saveWorkout({ ...workout, id: 'b2', name: 'Bài khác' });
  assert.equal(importBackup(file), true);
  assert.deepEqual(findWorkout('a1'), workout);
  assert.equal(findWorkout('b2').name, 'Bài khác');
  assert.equal(importBackup(JSON.stringify({ app: 'tap-dung', version: 1, profile: {} })), true, 'file bản cũ chưa có bài tập');
  assert.ok(findWorkout('a1'));
  assert.throws(() => importBackup('{"app":"khác"}'));
});

test('tìm theo tên không cần gõ dấu', () => {
  const names = text => filterMoves([...moves.values()], { text }).map(move => move.id);
  assert.equal(names('keo xa')[0], 'keo-xa');
  assert.ok(names('chong day').includes('chong-day'));
  assert.ok(names('ĐƠN TIÊN').includes('don-tien'));
  assert.deepEqual(names('không có đâu'), []);
});
