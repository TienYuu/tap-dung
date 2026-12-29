import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

const store = new Map();
globalThis.localStorage = { getItem: key => store.get(key) ?? null, setItem: (key, value) => store.set(key, String(value)), removeItem: key => store.delete(key) };

const activity = await import('../src/core/cardio.js');
const { exportBackup, importBackup } = await import('../src/core/backup.js');
const { indexMoves } = await import('../src/core/catalog.js');
const { addDays, weekdayOf, weekOf } = await import('../src/core/dates.js');
const journals = await import('../src/core/journal.js');
const { findPlan, wholeForms } = await import('../src/core/plans.js');
const { saveProfile } = await import('../src/core/profile.js');
const { calendarFile, firstDate, googleLink } = await import('../src/core/reminder.js');
const { weekVolume } = await import('../src/core/volume.js');
const { adviceFor, chartsOf, historyOf, newRecords, recordsOf } = await import('../src/core/progress.js');
const schedules = await import('../src/core/schedule.js');
const { Session } = await import('../src/core/session.js');
const { setsOf } = await import('../src/core/workouts.js');
const { ROOT } = await import('../tools/files.mjs');

const json = file => JSON.parse(readFileSync(join(ROOT, file), 'utf8'));
const { sections } = json('data/catalog.json'), moves = indexMoves({ sections }), samples = json('data/samples.json');
const plans = { moves, samples, forms: wholeForms(sections, moves) };
const { cleanJournal, findRecord, recordOf, removeRecord, saveJournal, saveRecord } = journals;
const sets = (kg, ...amounts) => amounts.map(amount => ({ amount, kg }));
const buoi = (id, date, move, list, kind = 'reps') => ({ id, date, workout: 'a1', name: 'Thử', seconds: 60, total: 3, entries: [{ move, kind, sets: list }] });

test('ngày trong tuần bắt đầu từ thứ Hai, qua tháng và năm vẫn đúng', () => {
  assert.equal(weekdayOf('2026-12-27'), 6);
  assert.equal(addDays('2026-12-31', 1), '2027-01-01');
  assert.deepEqual(weekOf('2027-01-01').filter((_, i) => i % 6 === 0), ['2026-12-28', '2027-01-03']);
});

test('ghi buổi tập: số thật sự làm được, mức tạ theo hiệp trước, bỏ hiệp không tập', () => {
  saveJournal([]);
  const workout = { id: 'a1', name: 'Tạ', rounds: 2, roundRest: 60, items: [{ move: 'goblet', sets: 1, kind: 'reps', amount: 10, rest: 30 }, { move: 'plank', sets: 1, kind: 'time', amount: 40, rest: 30 }] };
  const session = new Session(setsOf(workout), { lastKg: move => (move === 'goblet' ? 8 : null) });
  session.next(); session.next(); // goblet, kg lấy của buổi trước
  session.log[0].kg = 9;
  session.next(); session.next({ amount: 25 });
  session.next(); session.next({ amount: 7 });
  session.jump(1);
  assert.equal(session.phase, 'done');
  assert.equal(session.done, 3);
  const record = recordOf(session, workout, '2026-12-27');
  assert.deepEqual(record.entries, [{ move: 'goblet', kind: 'reps', sets: [{ amount: 10, kg: 9 }, { amount: 7, kg: 9 }] }, { move: 'plank', kind: 'time', sets: [{ amount: 25, kg: null }] }]);
  assert.deepEqual([record.date, record.total], ['2026-12-27', 4]);
  saveRecord(record);
  saveRecord({ ...record, seconds: 99 });
  assert.equal(journals.journal.length, 1, 'ghi lại cùng buổi thì thay, không thêm');
  assert.equal(recordOf(session, workout, '2026-12-28').date, '2026-12-27', 'tập qua nửa đêm vẫn giữ ngày bắt đầu');
  removeRecord(record.id);
  assert.equal(findRecord(record.id), undefined);
});

test('nhật ký hỏng không làm hỏng app', () => {
  assert.deepEqual(cleanJournal('hỏng'), []);
  const ok = buoi('a', '2026-12-01', 'squat', [{ amount: 12, kg: -4 }, { amount: 0, kg: 5 }, { amount: 'x' }]);
  const list = cleanJournal([null, { id: 'x' }, { ...ok, id: 'b', entries: [{ move: '<img>', sets: sets(null, 3) }] }, ok, ok]);
  assert.equal(list.length, 1);
  assert.deepEqual(list[0].entries[0].sets, sets(null, 12));
});

test('kỷ lục và biểu đồ', () => {
  const journal = [buoi('a', '2026-12-01', 'goblet', sets(8, 12, 10)), buoi('b', '2026-12-03', 'goblet', sets(10, 8, 8)), buoi('c', '2026-12-05', 'goblet', sets(10, 9, 7)), buoi('d', '2026-12-05', 'goblet', sets(8, 11))];
  const history = historyOf('goblet', journal), { heaviest, longest } = recordsOf(history, 'reps');
  assert.deepEqual([heaviest.kg, heaviest.amount, heaviest.date], [10, 9, '2026-12-05']);
  assert.deepEqual([longest.kg, longest.amount], [8, 12]);
  assert.equal(recordsOf(history, 'time'), null);
  assert.deepEqual(journal.map(item => newRecords(item, journal).map(({ type }) => type)), [[], ['kg'], ['amount'], []]);
  assert.deepEqual(chartsOf(history).map(({ id, points }) => [id, points.map(point => point.value)]), [['kg', [8, 10, 10]], ['reps', [12, 8, 11]]]);
});

test('gợi ý buổi tới', () => {
  const advise = (id, lists, kind, careful) => adviceFor(moves.get(id), lists.map((list, i) => ({ id: String(i), date: `2026-12-0${i + 1}`, kind: kind ?? 'reps', sets: list })), careful);
  assert.equal(advise('goblet', []), null);
  assert.deepEqual(advise('goblet', [sets(10, 10, 9, 8)]), { type: 'more', goal: 9, kg: 10 });
  assert.deepEqual(advise('goblet', [sets(10, 15, 15, 15)]), { type: 'again' });
  assert.deepEqual(advise('goblet', [sets(10, 15, 15, 15), sets(10, 15, 16, 15)]), { type: 'load', from: 10.5, to: 11 });
  assert.deepEqual(advise('goblet', [sets(4, 15, 15), sets(4, 15, 15)]), { type: 'load', from: 4.5, to: 4.5 });
  assert.deepEqual(advise('goblet', [sets(8, 15, 15), sets(10, 15, 15)]), { type: 'again' }, 'vừa tăng tạ thì chờ đủ hai buổi ở mức mới');
  assert.deepEqual(advise('goblet', [sets(10, 6, 5), sets(10, 6, 6)]), { type: 'easier' });
  assert.deepEqual(advise('chong-day', [sets(null, 12, 12), sets(null, 12, 12)]), { type: 'harder' });
  assert.deepEqual(advise('chong-day', [sets(null, 12), sets(null, 12)]), { type: 'again' }, 'mới làm một hiệp thì chưa đủ');
  assert.deepEqual(advise('chong-day', [sets(null, 12, 12), sets(null, 12, 12)], 'reps', true), { type: 'careful' });
  assert.deepEqual(advise('plank', [sets(null, 58, 58)], 'time'), { type: 'more', goal: 60, kg: 0 });
  assert.equal(advise('plank', [sets(null, 10)], 'reps'), null, 'tính khác kiểu gợi ý thì không đoán');
});

test('chấm số lần còn dư: chỉ nhận số hợp lệ, và đổi gợi ý buổi tới', () => {
  const spare = (list, last) => list.map((set, i) => (i === list.length - 1 ? { ...set, spare: last } : set));
  const [kept] = cleanJournal([buoi('a', '2026-12-01', 'goblet', [{ amount: 9, kg: 10, spare: 2 }, { amount: 9, kg: 10, spare: 9 }, { amount: 9, kg: 10, spare: '1' }])]);
  assert.deepEqual(kept.entries[0].sets, [{ amount: 9, kg: 10, spare: 2 }, ...sets(10, 9, 9)]);
  assert.equal('spare' in cleanJournal([buoi('a', '2026-12-01', 'plank', [{ amount: 30, spare: 2 }], 'time')])[0].entries[0].sets[0], false);
  const advise = (id, list, careful) => adviceFor(moves.get(id), [{ id: 'a', date: '2026-12-01', kind: 'reps', sets: list }], careful);
  assert.deepEqual(advise('goblet', spare(sets(10, 10, 9, 9), 0)), { type: 'hold', goal: 9, kg: 10 });
  assert.deepEqual(advise('goblet', spare(sets(10, 10, 9, 9), 2)), { type: 'more', goal: 10, kg: 10 });
  assert.deepEqual(advise('goblet', spare(sets(10, 10, 10, 10), 4)), { type: 'more', goal: 12, kg: 10 });
  assert.deepEqual(advise('goblet', spare(sets(10, 15, 15, 15), 3)), { type: 'load', from: 10.5, to: 11 }, 'đủ số lần mà còn nhẹ thì khỏi chờ buổi nữa');
  assert.deepEqual(advise('goblet', spare(sets(10, 15, 15, 15), 1)), { type: 'again' });
  assert.deepEqual(advise('goblet', spare(sets(10, 15), 4)), { type: 'again' }, 'mới làm một hiệp thì chưa đủ');
  assert.deepEqual(advise('goblet', spare(sets(10, 15, 15, 15), 4), true), { type: 'careful' });
});

test('bài khó hơn đúng nhóm cơ, không dễ đi và không vòng lại', () => {
  for (const [id, list] of Object.entries(json('data/harder.json'))) {
    const move = moves.get(id);
    assert.ok(move?.equipment, id);
    for (const next of list.map(key => moves.get(key))) {
      assert.ok(next && next.level >= move.level, `${id}: bài kế không khó hơn`);
      assert.ok(move.muscles.main.some(muscle => [...next.muscles.main, ...next.muscles.support].includes(muscle)), `${id}, ${next.id}: khác nhóm cơ`);
    }
  }
  const walk = (id, path) => { assert.ok(!path.includes(id), `vòng lặp: ${[...path, id]}`); for (const next of moves.get(id).next ?? []) walk(next, [...path, id]); };
  for (const id of moves.keys()) walk(id, []);
});

test('số hiệp mỗi nhóm cơ trong 7 ngày: cơ phụ tính nửa hiệp, không tính ngày ngoài khoảng và động tác giãn cơ', () => {
  const list = [buoi('a', '2026-12-01', 'squat', sets(null, 10)), buoi('b', '2026-12-02', 'nhon-got-dung', sets(null, 10, 10, 10)), buoi('c', '2026-12-08', 'squat', sets(null, 10, 10, 10)), buoi('d', '2026-12-08', 'gc-bap-chan', sets(null, 20)), buoi('e', '2026-12-09', 'squat', sets(null, 9))];
  const sums = weekVolume(list, moves, '2026-12-08'), { main, support } = moves.get('squat').muscles;
  assert.deepEqual(sums.get(main[0]), { sets: 3, days: 1 });
  const extra = support.includes('bap_chan') ? { sets: 4.5, days: 2 } : { sets: 3, days: 1 };
  assert.deepEqual(sums.get('bap_chan'), extra);
  assert.equal(weekVolume(list, moves, '2026-11-01').size, 0);
});

test('xếp lịch: đủ số buổi, đúng dụng cụ và mức, tránh chỗ đau', () => {
  const all = ['xa-don', 'xa-kep', 'vong', 'ta'];
  for (const goal of ['lose', 'keep', 'gain']) for (const count of schedules.COUNTS) for (const level of [1, 2, 3]) for (const equipment of [[], ['ta'], ['xa-don'], ['xa-kep'], ['vong'], all]) {
    const name = JSON.stringify({ goal, count, level, equipment });
    const days = schedules.suggestWeek({ count, level, equipment, gentle: '' }, { goal, minutes: 30 }, plans);
    assert.equal(days.length, 7);
    assert.equal(days.filter(day => day.length).length, count, name);
    const kinds = days.map(([id]) => id && findPlan(id, plans).workout.items.map(({ move }) => moves.get(move)));
    for (const used of kinds.filter(Boolean)) assert.ok(used.every(move => move.level <= level && (move.equipment === 'tay-khong' || equipment.includes(move.equipment))), name);
  }
  const setup = { count: 4, level: 1, equipment: [], gentle: 'ca-bai-bat-doan-cam' };
  saveProfile({ issues: ['knee'] });
  const lower = schedules.suggestWeek({ ...setup, level: 2, equipment: ['ta'] }, { goal: 'gain', minutes: 30 }, plans)[1][0];
  assert.equal(lower, 'than-duoi-nhe-goi');
  saveProfile({ issues: [] });
  const days = schedules.suggestWeek(setup, { goal: 'gain', minutes: 30 }, plans);
  assert.deepEqual(days[2], ['ca-bai-bat-doan-cam']);
  assert.ok(findPlan(days[2][0], plans).workout.items.length === 8);
});

test('lịch hỏng, bài đã xoá và ngày tập kế tiếp', () => {
  assert.deepEqual(schedules.cleanSchedule(null), { days: [[], [], [], [], [], [], []], setup: null });
  assert.deepEqual(schedules.cleanSchedule({ days: [['a', 'a', '<b>', 'c', 'd', 'e'], 'x'] }).days.slice(0, 2), [['a', 'c', 'd'], []]);
  schedules.saveSchedule({ days: [['da-xoa'], ['toan-than-ta'], [], [], [], [], []] });
  const planOf = id => findPlan(id, plans);
  assert.equal(schedules.nextDay(1, planOf), 7);
  assert.equal(schedules.nextDay(6, planOf), 2, 'bài đã xoá thì bỏ qua');
  assert.deepEqual(schedules.dayPlans(0, planOf, []), []);
  assert.equal(schedules.dayPlans(1, planOf, [{ workout: 'toan-than-ta', id: 'x' }])[0].record.id, 'x');
});

test('sao lưu gồm nhật ký và lịch, mở file cũ không mất dữ liệu đang có', () => {
  saveJournal([buoi('a', '2026-12-01', 'squat', sets(null, 12))]);
  schedules.saveSchedule({ days: [['toan-than-ta']] });
  const file = exportBackup();
  saveJournal([buoi('b', '2026-12-02', 'squat', sets(null, 13))]);
  schedules.saveSchedule({ days: [] });
  assert.equal(importBackup(file), true);
  assert.deepEqual(journals.journal.map(item => item.id), ['a', 'b']);
  assert.deepEqual(schedules.schedule.days[0], ['toan-than-ta']);
  importBackup(JSON.stringify({ app: 'tap-dung', version: 2, profile: {}, workouts: [] }));
  assert.equal(journals.journal.length, 2);
  assert.equal(schedules.hasSchedule(), true);
});

test('số phút đi bộ, chạy, đạp xe: phút nặng tính gấp đôi, chỉ tính 7 ngày', () => {
  const at = (id, date, minutes, hard = false) => ({ id, date, type: 'di-bo', minutes, hard });
  const list = activity.cleanCardio([at('a', '2026-12-22', 60), at('b', '2026-12-23', 30), at('c', '2026-12-29', 20, true), at('c', '2026-12-29', 20), { ...at('d', '2026-12-29', 9999), type: 'x' }, at('e', 'hôm qua', 5), { id: '<b>', date: '2026-12-29', minutes: 5 }, null]);
  assert.deepEqual(list.map(({ id, type, minutes }) => [id, type, minutes]), [['a', 'di-bo', 60], ['b', 'di-bo', 30], ['c', 'di-bo', 20], ['d', 'khac', 600]]);
  assert.deepEqual(activity.weekMinutes(list.slice(0, 3), '2026-12-29'), { moderate: 30, hard: 20, total: 70 });
  activity.saveCardio(list.slice(0, 1));
  const file = exportBackup();
  activity.saveCardio(list.slice(1, 2));
  importBackup(file);
  assert.deepEqual(activity.cardio.map(({ id }) => id), ['a', 'b'], 'mở file sao lưu không mất lần đã ghi');
});

test('file lịch và đường dẫn Google Calendar', () => {
  const now = new Date(2026, 11, 29, 19, 0); // thứ Ba, 19 giờ
  assert.equal(firstDate(1, '18:00', now), '2027-01-05', 'hôm nay đã qua giờ thì sang tuần sau');
  assert.equal(firstDate(1, '20:00', now), '2026-12-29');
  assert.equal(firstDate(0, '18:00', now), '2027-01-04');
  const days = [{ day: 1, title: 'Thân trên với tạ tay, Cả bài; rất rất dài để phải xuống dòng trong file', minutes: 45 }, { day: 4, title: 'Toàn thân', minutes: 30 }];
  const options = { time: '23:30', before: 15, link: 'https://vi-du.vn/#lich', zone: 'Asia/Ho_Chi_Minh', now };
  const file = calendarFile(days, options), lines = file.split('\r\n'), whole = file.replaceAll('\r\n ', '');
  assert.ok(lines.every(line => Buffer.byteLength(line) <= 75), 'dòng quá 75 byte');
  assert.equal(whole.match(/BEGIN:VEVENT/g).length, 2);
  for (const part of ['DTSTART;TZID=Asia/Ho_Chi_Minh:20261229T233000', 'DTEND;TZID=Asia/Ho_Chi_Minh:20261230T001500', 'RRULE:FREQ=WEEKLY;BYDAY=FR', 'TRIGGER:-PT15M', 'SUMMARY:Tập: Thân trên với tạ tay\\, Cả bài\\; rất']) assert.ok(whole.includes(part), part);
  const link = new URL(googleLink(days, options)).searchParams;
  assert.deepEqual([link.get('dates'), link.get('recur')], ['20261229T233000/20261230T001500', 'RRULE:FREQ=WEEKLY;BYDAY=TU,FR']);
});
