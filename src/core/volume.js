import { addDays } from './dates.js';

export const DAYS = 7;
export const ENOUGH = 10; // số hiệp mỗi tuần ACSM 2026 gợi ý cho một nhóm cơ khi muốn tăng cơ
const INDIRECT = 0.5; // hiệp dùng nhóm cơ làm phụ tính nửa hiệp, cách đếm khớp số liệu nhất theo Pelland 2024

/** Số hiệp và số ngày tập của từng nhóm cơ trong 7 ngày tính tới `end`: Map mã nhóm cơ -> { sets, days }. Khởi động và giãn cơ không tính. */
export function weekVolume(journal, moves, end) {
  const start = addDays(end, 1 - DAYS), sum = new Map();
  for (const { date, entries } of journal) {
    if (date < start || date > end) continue;
    for (const { move: id, sets } of entries) {
      const move = moves.get(id);
      if (!move?.muscles || move.use) continue;
      for (const [role, weight] of [['main', 1], ['support', INDIRECT]]) for (const muscle of move.muscles[role]) {
        const item = sum.get(muscle) ?? { sets: 0, dates: new Set() };
        item.sets += sets.length * weight;
        sum.set(muscle, { ...item, dates: item.dates.add(date) });
      }
    }
  }
  return new Map([...sum].map(([muscle, { sets, dates }]) => [muscle, { sets, days: dates.size }]));
}
