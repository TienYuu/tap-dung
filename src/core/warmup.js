import { prefs } from './prefs.js';
import { worriesOf } from './profile.js';
import { isShort, setsOf } from './workouts.js';

const WARM = 'warm', STRETCH = 'stretch';
const MOST = { [WARM]: 6, [STRETCH]: 5 }; // khởi động chừng 5 phút, giãn cơ chừng 4 đến 5 phút
const GENERAL = 'kd-nang-goi'; // luôn mở đầu bằng động tác làm nóng cả người
const WRISTS = 'af-co-tay', FLOOR = 'kd-meo-bo'; // bài chống tay thì lắc cổ tay trước, xếp ngay trước động tác sát sàn đầu tiên
const PUSHING = ['nguc', 'vai', 'tay_sau']; // bài tay không lấy các nhóm này làm chính thì hai tay chống sàn
const WARM_SECONDS = 30; // động tác khởi động tính theo số lần thì tập theo giờ, để khỏi phải bấm
const SWITCH = 8, INTO_MAIN = 20, OUT_OF_MAIN = 30; // giây đổi động tác, và nghỉ trước, sau phần tập chính
const SUPPORT = 0.4, STILL_MAIN = 0.15, STILL_SUPPORT = 0.6; // nhóm cơ phụ nặng bao nhiêu so với cơ chính; phần còn lại của một nhóm cơ sau khi đã có động tác lo

/** Nhóm cơ của bài và sức nặng của từng nhóm: số hiệp tập chính, cộng một phần số hiệp dùng phụ. */
function loadOf({ items, rounds }, moves) {
  const load = new Map(), add = (muscle, amount) => load.set(muscle, (load.get(muscle) ?? 0) + amount);
  for (const { move, sets } of items) {
    const { muscles } = moves.get(move);
    for (const muscle of muscles?.main ?? []) add(muscle, sets * rounds);
    for (const muscle of muscles?.support ?? []) add(muscle, sets * rounds * SUPPORT);
  }
  return load;
}

/** Chọn lần lượt động tác lo được nhiều nhóm cơ nặng nhất mà chưa động tác nào lo, rồi xếp lại theo thứ tự trong danh mục. */
function pick(pool, load, most, first) {
  const left = new Map(load), chosen = [];
  const worth = ({ muscles }) => muscles.main.reduce((sum, id) => sum + (left.get(id) ?? 0), 0) + muscles.support.reduce((sum, id) => sum + (left.get(id) ?? 0) * SUPPORT, 0);
  const take = move => {
    chosen.push(move);
    for (const id of move.muscles.main) left.set(id, (left.get(id) ?? 0) * STILL_MAIN);
    for (const id of move.muscles.support) left.set(id, (left.get(id) ?? 0) * STILL_SUPPORT);
  };
  if (first) take(first);
  while (chosen.length < most) {
    const best = pool.filter(move => !chosen.includes(move)).reduce((top, move) => (!top || worth(move) > worth(top) ? move : top), null);
    if (!best || worth(best) <= 0) break;
    take(best);
  }
  return pool.filter(move => chosen.includes(move));
}

/**
 * Động tác khởi động và giãn cơ hợp với một bài, theo nhóm cơ của bài đó. Trả về { warm, stretch }, mỗi phần là danh sách động tác trong danh mục.
 * Bài dưỡng sinh, võ thuật không ghi nhóm cơ nên không ghép. Bài đã tự có động tác khởi động (hoặc giãn cơ) thì không ghép thêm phần đó.
 * Bài dưới 5 phút cũng không ghép. Động tác dồn lực vào chỗ đau ghi trong hồ sơ thì bỏ qua.
 */
export function wrapOf(workout, moves) {
  const used = workout.items.map(({ move }) => moves.get(move)), main = used.filter(move => !move.use);
  const load = loadOf({ ...workout, items: workout.items.filter(({ move }) => !moves.get(move).use) }, moves);
  if (!load.size || isShort(workout, moves)) return { warm: [], stretch: [] };
  const poolOf = use => [...moves.values()].filter(move => move.use === use && !worriesOf(move).length);
  const choose = use => {
    if (used.some(move => move.use === use)) return [];
    const pool = poolOf(use), wrists = moves.get(WRISTS);
    if (use === STRETCH) return pick(pool, load, MOST[use]);
    const onHands = main.some(({ equipment, muscles }) => equipment === 'tay-khong' && PUSHING.some(id => muscles.main.includes(id))) && !used.includes(wrists) && !worriesOf(wrists).length;
    const list = pick(pool, load, MOST[use] - onHands, pool.find(({ id }) => id === GENERAL));
    if (!onHands) return list;
    const order = [...moves.keys()], place = list.findIndex(({ id }) => order.indexOf(id) >= order.indexOf(FLOOR));
    return list.toSpliced(place < 0 ? list.length : place, 0, wrists);
  };
  return { warm: choose(WARM), stretch: choose(STRETCH) };
}

/** Trải một phần khởi động hoặc giãn cơ thành từng lượt. Động tác giãn từng bên thì mỗi bên một lượt. */
function partSets(list, part, lastRest) {
  const sets = list.flatMap((move, place) => (part === STRETCH ? move.sides : ['']).map((side, turn) => ({
    move: move.id, part, place, count: list.length, side, turn, set: 1, round: 1, kind: 'time', amount: move.plan.kind === 'time' ? move.plan.amount : WARM_SECONDS, rest: SWITCH,
  })));
  if (sets.length) sets.at(-1).rest = lastRest;
  return sets;
}

export const secondsOfSets = sets => sets.reduce((sum, { amount, rest }) => sum + amount + rest, 0);
/** Số phút của một phần, để ghi trước khi tập. */
export const minutesOf = (list, part) => Math.max(1, Math.round(secondsOfSets(partSets(list, part, 0)) / 60));

/** Cả buổi tập: khởi động, bài chính rồi giãn cơ. Hiệp của bài chính không có `part`. Phần nào tắt trong prefs thì không ghép. */
export function sessionSets(workout, moves) {
  const { warm, stretch } = wrapOf(workout, moves), main = setsOf(workout);
  const before = prefs.warmup ? partSets(warm, WARM, INTO_MAIN) : [], after = prefs.stretch ? partSets(stretch, STRETCH, 0) : [];
  if (after.length) main[main.length - 1] = { ...main.at(-1), rest: OUT_OF_MAIN };
  return [...before, ...main, ...after];
}
