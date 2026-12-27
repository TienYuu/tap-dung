import { worriesOf } from './profile.js';
import { demandsOf, findSample, workoutOf } from './samples.js';
import { secondsOf } from './workouts.js';

const KEY = 'tap-dung-lich';
export const MOST_A_DAY = 3;
export const COUNTS = [2, 3, 4, 5, 6];
const EMPTY = { days: Array.from({ length: 7 }, () => []), setup: null };

const isId = value => typeof value === 'string' && /^[a-z0-9-]+$/.test(value);

function cleanSetup(raw) {
  if (!raw || typeof raw !== 'object') return null;
  return {
    count: COUNTS.includes(raw.count) ? raw.count : 3,
    level: [1, 2, 3].includes(raw.level) ? raw.level : 1,
    equipment: (Array.isArray(raw.equipment) ? raw.equipment : []).filter(isId),
    gentle: isId(raw.gentle) ? raw.gentle : '',
  };
}

/** days: bảy ngày từ thứ Hai, mỗi ngày là các mã bài. setup: lựa chọn lần xếp gần nhất. */
export function cleanSchedule(raw) {
  const days = EMPTY.days.map((_, i) => [...new Set((Array.isArray(raw?.days?.[i]) ? raw.days[i] : []).filter(isId))].slice(0, MOST_A_DAY));
  return { days, setup: cleanSetup(raw?.setup) };
}

function read() {
  try { return cleanSchedule(JSON.parse(localStorage.getItem(KEY))); } catch { return cleanSchedule(null); }
}

export let schedule = read();
export const hasSchedule = () => schedule.days.some(day => day.length);

/** Trả về false nếu máy không cho lưu. */
export function saveSchedule(changes) {
  schedule = cleanSchedule({ ...schedule, ...changes });
  try { localStorage.setItem(KEY, JSON.stringify(schedule)); return true; } catch { return false; }
}

/** Số buổi gợi ý: theo mục tiêu, nhưng không vượt sức của người đang ít vận động. */
export const countFor = ({ goal, activity }) => Math.min({ lose: 3, keep: 2, gain: 4 }[goal], { sedentary: 2, light: 3, moderate: 4, high: 5 }[activity]);

/** Ngày tập trong tuần (0 là thứ Hai). Từ 4 buổi thì tách thân trên và thân dưới, để nhóm cơ vừa tập được nghỉ ít nhất một ngày. */
const WEEKS = {
  2: { 0: 'toan-than', 3: 'toan-than' },
  3: { 0: 'toan-than', 2: 'toan-than', 4: 'toan-than' },
  4: { 0: 'than-tren', 1: 'than-duoi', 3: 'than-tren', 4: 'than-duoi' },
  5: { 0: 'than-tren', 1: 'than-duoi', 3: 'than-tren', 4: 'than-duoi', 5: 'than-tren' },
  6: { 0: 'than-tren', 1: 'than-duoi', 2: 'than-tren', 3: 'than-duoi', 4: 'than-tren', 5: 'than-duoi' },
};
const QUICK = 'toan-than-nhanh'; // bài xoay vòng, nghỉ ngắn
const CHEST = 'nguc', BACK = 'xo'; // chưa có bài thân trên nào hợp thì lấy bài ngực, và thêm bài lưng xô nếu có dụng cụ để kéo

/** Có động tác lấy lưng xô làm chính. */
export const hasPull = ({ items }, moves) => items.some(({ move }) => moves.get(move).muscles?.main.includes(BACK));

/** Bài mẫu hợp nhất trong các loại này, xét theo thứ tự: dụng cụ, chỗ đau, mức, rồi thời gian. */
function pick(samples, moves, setup, minutes) {
  const scored = samples.map(sample => {
    const workout = workoutOf(sample, moves), { level, equipment } = demandsOf(workout, moves);
    if ([...equipment].some(id => id !== 'tay-khong' && !setup.equipment.includes(id))) return null;
    const gap = secondsOf(workout, moves) / 60 - minutes, used = workout.items.map(item => moves.get(item.move));
    return {
      id: sample.id,
      score: used.filter(move => worriesOf(move).length).length * 100 + (level > setup.level ? 1000 : 0) + (setup.level - level) * 12 + (gap > 0 ? gap : -gap / 2) - (hasPull(workout, moves) ? 15 : 0),
    };
  }).filter(Boolean).sort((a, b) => a.score - b.score);
  return scored.find(({ score }) => score < 900)?.id ?? null;
}

/** Xếp một tuần từ bài mẫu. Cùng loại buổi thì giữ cùng một bài, để so được buổi này với buổi trước. person: hồ sơ. */
export function suggestWeek(setup, person, { moves, samples }) {
  const kindOf = id => samples.kinds.find(kind => kind.id === id).samples.filter(sample => sample.id !== QUICK);
  const minutes = person.minutes || 30;
  const best = Object.fromEntries(['toan-than', 'than-tren', 'than-duoi'].map(kind => [kind, pick(kindOf(kind), moves, setup, minutes)]));
  best['than-tren'] ??= pick(kindOf(CHEST), moves, setup, minutes);
  const back = pick(kindOf(BACK), moves, setup, minutes);
  /** Bài của một buổi, thêm bài lưng xô khi bài chính chưa có động tác kéo. */
  const planFor = kind => {
    const main = best[kind], lacks = main && kind !== 'than-duoi' && back && !hasPull(findSample(samples, main), moves);
    return [main, lacks && back].filter(Boolean);
  };
  const week = WEEKS[setup.count];
  const quick = findSample(samples, QUICK), hurts = sample => sample.items.filter(item => worriesOf(moves.get(item.move)).length).length;
  const mixes = person.goal === 'lose' && best['toan-than'] && hurts(quick) <= hurts(findSample(samples, best['toan-than']));
  let whole = 0;
  return EMPTY.days.map((_, day) => {
    const kind = week[day];
    if (!kind) return setup.gentle ? [setup.gentle] : [];
    // Giảm cân: xen một buổi xoay vòng nghỉ ngắn vào giữa các buổi toàn thân
    if (kind === 'toan-than' && mixes && whole++ % 2) return [QUICK];
    return planFor(kind);
  });
}

/** Bài Animal Flow mức dễ, đủ nhẹ để xen vào những ngày không tập nặng. */
export const gentleFlows = ({ moves, samples }) => samples.kinds.find(kind => kind.id === 'animal-flow').samples.filter(sample => demandsOf(workoutOf(sample, moves), moves).level === 1);

/** Bài của một ngày kèm việc đã tập hay chưa. planOf(id) trả về bài hoặc null. records: các buổi trong ngày đó. */
export const dayPlans = (weekday, planOf, records) => schedule.days[weekday].map(id => ({ id, plan: planOf(id), record: records.find(item => item.workout === id) })).filter(item => item.plan);

/** Ngày tập kế tiếp sau hôm nay: số ngày nữa, hoặc null khi lịch trống. */
export function nextDay(weekday, planOf) {
  for (let by = 1; by <= 7; by++) if (schedule.days[(weekday + by) % 7].some(planOf)) return by;
  return null;
}
