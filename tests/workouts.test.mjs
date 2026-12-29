import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

const store = new Map();
globalThis.localStorage = { getItem: key => store.get(key) ?? null, setItem: (key, value) => store.set(key, String(value)), removeItem: key => store.delete(key) };

const { filterMoves, indexMoves } = await import('../src/core/catalog.js');
const { exportBackup, importBackup } = await import('../src/core/backup.js');
const { keepSession, Session, unfinished } = await import('../src/core/session.js');
const { demandsOf, findSample, muscleSets, workoutOf } = await import('../src/core/samples.js');
const { amountText, clamp, cleanWorkouts, findWorkout, itemFor, LIMITS, removeWorkout, saveWorkout, secondsOf, setsOf, withKnownMoves } = await import('../src/core/workouts.js');
const { planOf, rangeOf } = await import('../tools/build.mjs');
const { ROOT } = await import('../tools/files.mjs');

const catalog = JSON.parse(readFileSync(join(ROOT, 'data/catalog.json'), 'utf8'));
const moves = indexMoves(catalog);
const samples = JSON.parse(readFileSync(join(ROOT, 'data/samples.json'), 'utf8'));
const groups = JSON.parse(readFileSync(join(ROOT, 'data/muscles.json'), 'utf8')).groups.map(group => group.id);
const item = (move, sets, kind, amount, rest) => ({ move, sets, kind, amount, rest });
const workout = { id: 'a1', name: 'Thử', rounds: 2, roundRest: 90, last: null, items: [item('squat', 2, 'reps', 12, 60), item('plank', 1, 'time', 30, 20)] };

test('số hiệp gợi ý đọc đúng từ câu dose', () => {
  assert.deepEqual(planOf('3 hiệp, mỗi hiệp 8 đến 15 lần mỗi chân. Nghỉ 1 đến 2 phút.'), { sets: 3, kind: 'reps', amount: 8, each: 'mỗi chân', rest: 60 });
  assert.deepEqual(planOf('3 lần mỗi bên, mỗi lần 15 đến 45 giây. Nghỉ 30 giây.'), { sets: 6, kind: 'time', amount: 15, each: undefined, rest: 30 });
  assert.equal(planOf('3 hiệp, mỗi hiệp dừng khi còn sức làm thêm 2 lần. Nghỉ 2 phút.').amount, 6);
  assert.deepEqual(planOf('Mỗi bên 3 lần, trái phải xen kẽ.', true), { sets: 1, kind: 'reps', amount: 3, rest: 0 });
});

test('khoảng số lần đọc đúng từ câu dose', () => {
  assert.deepEqual(rangeOf('3 hiệp, mỗi hiệp 8 đến 15 lần mỗi chân. Nghỉ 1 phút.'), [8, 15]);
  assert.deepEqual(rangeOf('5 lần, mỗi lần giữ 5 đến 20 giây. Nghỉ 1 phút.'), [5, 20]);
  assert.deepEqual(rangeOf('2 lần, mỗi lần 30 giây. Nghỉ 15 giây.'), [30, 30]);
  assert.deepEqual(rangeOf('3 hiệp, mỗi hiệp dừng khi còn sức làm thêm 2 lần. Nghỉ 2 phút.'), [3, 12]);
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
  assert.deepEqual(unfinished('a1', 6, 2000), { index: 1, spent: 0, log: [{ amount: 12, kg: null }], entry: session.entry });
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

test('có bài mẫu cho toàn thân, thân trên, thân dưới, Animal Flow và từng nhóm cơ', () => {
  assert.deepEqual(samples.kinds.map(kind => kind.id).sort(), ['toan-than', 'than-tren', 'than-duoi', 'animal-flow', 'duoi-5-phut', ...groups].sort());
  const all = samples.kinds.flatMap(kind => kind.samples);
  assert.equal(new Set(all.map(sample => sample.id)).size, all.length, 'trùng mã');
  assert.equal(new Set(all.map(sample => sample.name)).size, all.length, 'trùng tên');
  for (const kind of samples.kinds) assert.ok(kind.samples.length >= 2, `${kind.id}: quá ít bài`);
  for (const sample of all) {
    assert.match(sample.id, /^[a-z]+(-[a-z]+)+$/, 'mã phải có gạch ngang để không trùng bài tự soạn');
    assert.equal(findSample(samples, sample.id), sample);
    assert.ok(sample.items.every(({ move }) => moves.get(move)?.equipment), `${sample.id}: có động tác lạ`);
    assert.equal(new Set(sample.items.map(({ move }) => move)).size, sample.items.length, `${sample.id}: lặp động tác`);
    const made = workoutOf(sample, moves);
    assert.deepEqual(cleanWorkouts([{ ...made, id: 'a1' }]), [{ ...made, id: 'a1' }], `${sample.id}: lưu về bị đổi số`);
  }
});

test('bài mẫu đánh đúng chỗ ghi trên tên', () => {
  const UPPER = ['nguc', 'xo', 'thang', 'vai_sau', 'vai', 'tay_truoc', 'tay_sau', 'cang_tay'], LOWER = ['lung_duoi', 'mong', 'dui_truoc', 'dui_sau', 'dui_trong', 'bap_chan'];
  const LACKING = ['dui_trong', 'bap_chan']; // app có rất ít động tác lấy nhóm này làm chính
  for (const { id: kind, samples: list } of samples.kinds) {
    for (const sample of list) {
      const made = workoutOf(sample, moves), main = new Map(muscleSets(made, moves, 'main')), all = new Set([...main.keys(), ...muscleSets(made, moves, 'support').map(([muscle]) => muscle)]);
      const total = setsOf(made).length, needs = (...muscles) => assert.ok(muscles.some(muscle => main.has(muscle)), `${sample.id}: thiếu ${muscles.join(' hoặc ')}`);
      if (kind === 'toan-than') {
        needs('dui_truoc'); needs('mong'); needs('nguc', 'vai');
        assert.ok(all.has('bung'), `${sample.id}: thiếu bụng`);
        if (made.items.some(({ move }) => moves.get(move).equipment !== 'tay-khong')) needs('xo');
      } else if (kind === 'than-tren') {
        needs('xo'); needs('nguc'); needs('vai', 'tay_sau');
        assert.ok(UPPER.every(muscle => all.has(muscle)), `${sample.id}: bỏ sót nhóm cơ thân trên`);
      } else if (kind === 'than-duoi') {
        needs('mong'); needs('bap_chan');
        assert.ok(LOWER.every(muscle => all.has(muscle)), `${sample.id}: bỏ sót nhóm cơ thân dưới`);
      } else if (kind === 'duoi-5-phut') {
        const minutes = secondsOf(made, moves) / 60;
        assert.ok(made.short && minutes >= 3 && minutes < 5, `${sample.id}: dài ${minutes} phút`);
        assert.ok(moves.get(made.items[0].move).use === 'warm', `${sample.id}: phải mở đầu nhẹ vì không ghép khởi động`);
        assert.ok(made.items.every(({ move }) => moves.get(move).equipment === 'tay-khong'), `${sample.id}: cần dụng cụ`);
      } else if (kind === 'animal-flow') {
        assert.ok(made.items.every(({ move }) => move.startsWith('af-')), `${sample.id}: có động tác ngoài Animal Flow`);
        assert.ok(made.items[0].move === 'af-co-tay' || /cổ tay/.test(sample.about), `${sample.id}: chưa nhắc làm ấm cổ tay`);
      } else {
        assert.ok(made.items.every(({ move }) => [...moves.get(move).muscles.main, ...moves.get(move).muscles.support].includes(kind)), `${sample.id}: có động tác không dùng ${kind}`);
        assert.ok(main.get(kind) >= total * (LACKING.includes(kind) ? 0.4 : 0.6), `${sample.id}: ít hiệp chính cho ${kind}`);
      }
    }
  }
  assert.ok(findSample(samples, 'than-duoi-nhe-goi').items.every(({ move }) => !moves.get(move).avoid?.includes('knee')));
});

test('bài mẫu ghi đủ mức và thứ cần có', () => {
  const demands = id => { const { level, equipment, needs } = demandsOf(workoutOf(findSample(samples, id), moves), moves); return [level, [...equipment], [...needs]]; };
  assert.deepEqual(demands('xo-chua-keo-duoc-xa'), [1, ['xa-don'], ['xà thấp']]);
  assert.deepEqual(demands('dui-truoc-nang-cao'), [3, ['tay-khong', 'ta'], ['ghế chắc']]);
  assert.deepEqual(demands('bung-tren-san'), [1, ['tay-khong'], []]);
});
