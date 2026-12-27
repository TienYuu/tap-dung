import { indexMoves, loadCatalog } from './catalog.js';
import { findSample, loadSamples, workoutOf } from './samples.js';
import { findWorkout, itemFor, withKnownMoves } from './workouts.js';

const WHOLE = 'ca-bai-';

/** Bài liền (dưỡng sinh, võ thuật) ở dạng bài tập, để tập có ghi nhật ký: mỗi thức làm đủ số lượt gợi ý. */
export const wholeForms = (sections, moves) => sections.filter(section => section.chain).map(section => ({
  id: WHOLE + section.id, name: section.name, rounds: 1, roundRest: 0, last: null, items: section.moves.map(({ id }) => itemFor(moves.get(id))),
}));
export const wholeFormId = section => WHOLE + section.id;

/** Mọi thứ cần để tra một bài theo mã. */
export async function loadPlans() {
  const [{ sections }, samples] = await Promise.all([loadCatalog(), loadSamples()]);
  const moves = indexMoves({ sections });
  return { moves, samples, forms: wholeForms(sections, moves) };
}

/** Bài theo mã: bài tự soạn, bài mẫu hoặc cả bài liền. home là trang của bài đó. Không còn bài hoặc bài trống thì trả về null. */
export function findPlan(id, { moves, samples, forms }) {
  const mine = findWorkout(id), sample = mine ? null : findSample(samples, id), form = forms.find(item => item.id === id);
  const workout = mine ? withKnownMoves(mine, moves) : sample ? workoutOf(sample, moves) : form;
  return workout?.items.length ? { workout, home: mine ? `#bai-tap/${id}` : sample ? `#bai-mau/${id}` : `#${form.items[0].move}` } : null;
}
