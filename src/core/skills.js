import { loadJson } from './data.js';
import { historyOf, recordsOf } from './progress.js';
import { itemFor } from './workouts.js';

/** Lộ trình kỹ năng: [{ id, name, about, note, cover, steps: [{ move, goal }], sources }]. goal là số lần hoặc giây cần đạt trong một hiệp, tính theo kiểu gợi ý của động tác. */
export const loadSkills = () => loadJson('data/skills.json');

/**
 * Người tập đang ở bậc nào, tính từ nhật ký. Đã đạt một bậc thì coi như qua mọi bậc trước nó, vì không phải ai cũng bắt đầu từ bậc đầu.
 * Trả về { steps: [{ move, goal, best, passed }], at }: best là số tốt nhất trong một hiệp (0 là chưa tập), at là bậc đang tập, bằng số bậc khi đã xong hết.
 */
export function skillState({ steps }, moves, journal) {
  const list = steps.map(({ move, goal }) => ({ move, goal, best: recordsOf(historyOf(move, journal), moves.get(move).plan.kind)?.longest.amount ?? 0 }));
  const at = list.findLastIndex(({ best, goal }) => best >= goal) + 1;
  return { steps: list.map((step, i) => ({ ...step, passed: i < at })), at };
}

/** Các động tác của một buổi tập cho bậc này: bậc đang tập, rồi bậc ngay trước để tập thêm sức. */
export const stepItems = ({ steps }, at, moves) => [at, at - 1].filter(i => i in steps).map(i => itemFor(moves.get(steps[i].move)));
