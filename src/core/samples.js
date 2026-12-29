import { loadJson } from './data.js';
import { itemFor } from './workouts.js';

/** Bài mẫu xếp theo loại: ba phần thân, Animal Flow rồi tới từng nhóm cơ. Loại không có `name` thì mã là mã nhóm cơ trong data/muscles.json. */
export const loadSamples = () => loadJson('data/samples.json');

/** Mã bài mẫu luôn có dấu gạch ngang nên không trùng với mã bài tự soạn. */
export const findSample = ({ kinds }, id) => kinds.flatMap(kind => kind.samples).find(sample => sample.id === id);

/** Bài mẫu ở dạng bài tự soạn. Số nào không ghi trong bài mẫu thì lấy số gợi ý của động tác. */
export const workoutOf = ({ id, name, items, rounds = 1, roundRest = 60, short }, moves) => ({
  id, name, rounds, roundRest, last: null, ...(short && { short }), items: items.map(item => ({ ...itemFor(moves.get(item.move)), ...item })),
});

/** Số hiệp của từng nhóm cơ trong cả bài, nhiều trước: [[mã nhóm cơ, số hiệp]]. role: 'main' hoặc 'support'. */
export function muscleSets({ items, rounds }, moves, role) {
  const sum = new Map();
  for (const item of items) for (const muscle of moves.get(item.move).muscles[role]) sum.set(muscle, (sum.get(muscle) ?? 0) + item.sets * rounds);
  return [...sum].sort((a, b) => b[1] - a[1]);
}

/** Mức khó nhất trong bài, dụng cụ và những thứ khác cần có. */
export function demandsOf({ items }, moves) {
  const used = items.map(item => moves.get(item.move));
  return { level: Math.max(...used.map(move => move.level)), equipment: new Set(used.map(move => move.equipment)), needs: new Set(used.flatMap(move => move.needs)) };
}
