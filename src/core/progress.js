// Tính tiến bộ của từng động tác từ nhật ký. Chỉ tính toán, không biết gì về giao diện.

const EASY = 3; // hiệp cuối còn dư từng này lần thì coi là nhẹ

const isSame = (a, b) => (a ?? 0) === (b ?? 0);
const most = list => Math.max(...list);

/** Các buổi có động tác này, cũ trước: [{ id, date, kind, sets }]. */
export const historyOf = (move, journal) => journal.flatMap(({ id, date, entries }) => entries.filter(entry => entry.move === move).map(({ kind, sets }) => ({ id, date, kind, sets })));

/** Hiệp tốt nhất: tạ nặng nhất, cùng mức tạ thì nhiều lần nhất. */
export const bestSet = sets => sets.reduce((best, set) => ((set.kg ?? 0) > (best.kg ?? 0) || (isSame(set.kg, best.kg) && set.amount > best.amount) ? set : best));

/** Kỷ lục của một kiểu tính: heaviest là hiệp nặng nhất, longest là hiệp nhiều lần (giây) nhất. Bằng nhau thì lấy ngày đạt được trước. */
export function recordsOf(history, kind) {
  const all = history.filter(item => item.kind === kind).flatMap(({ date, sets }) => sets.map(set => ({ ...set, date })));
  if (!all.length) return null;
  const heaviest = bestSet(all);
  return { heaviest: heaviest.kg ? heaviest : null, longest: all.reduce((best, set) => (set.amount > best.amount || (set.amount === best.amount && (set.kg ?? 0) > (best.kg ?? 0)) ? set : best)) };
}

/** Kỷ lục mới của một buổi so với các buổi trước: [{ move, kind, type: 'kg' hoặc 'amount', set }]. Lần đầu tập một động tác thì chưa tính. */
export function newRecords(record, journal) {
  const at = journal.findIndex(item => item.id === record.id), earlier = at < 0 ? journal : journal.slice(0, at);
  return record.entries.flatMap(({ move, kind, sets }) => {
    const before = historyOf(move, earlier).filter(item => item.kind === kind).flatMap(item => item.sets);
    if (!before.length) return [];
    const old = bestSet(before), now = bestSet(sets);
    if ((now.kg ?? 0) > (old.kg ?? 0)) return [{ move, kind, type: 'kg', set: now }];
    return isSame(now.kg, old.kg) && now.amount > old.amount ? [{ move, kind, type: 'amount', set: now }] : [];
  });
}

/** Các đường để vẽ. Mỗi ngày một điểm, chỉ lấy đường nào có số. */
export function chartsOf(history) {
  const pick = (id, items, valueOf) => {
    const days = new Map();
    for (const { date, sets } of items) days.set(date, Math.max(days.get(date) ?? 0, valueOf(sets)));
    return { id, points: [...days].map(([date, value]) => ({ date, value })) };
  };
  const of = kind => history.filter(item => item.kind === kind);
  return [
    pick('kg', history.filter(({ sets }) => sets.some(set => set.kg)), sets => most(sets.map(set => set.kg ?? 0))),
    pick('reps', of('reps'), sets => most(sets.map(set => set.amount))),
    pick('time', of('time'), sets => most(sets.map(set => set.amount))),
  ].filter(({ points }) => points.length);
}

/**
 * Buổi tới nên làm gì, theo cách tăng dần: đủ số lần cao nhất của mức gợi ý trong hai buổi liền thì mới tăng tạ hoặc đổi bài.
 * Tăng tạ 2 đến 10% là khuyến nghị của ACSM (2009). Ngưỡng hai buổi, và ngưỡng để xuống bài dễ hơn, là lựa chọn của app.
 * Người tập có chấm hiệp cuối còn dư mấy lần (`spare`) thì dùng thêm: hết sức thì giữ nguyên, còn dư nhiều thì tăng nhanh hơn. Người ta thường đoán thiếu
 * khoảng một lần (Halperin 2022), nên app chỉ cộng thêm phần dư sau khi chừa lại hai lần.
 * move: động tác trong danh mục, range là [thấp, cao]. isCareful: động tác dồn lực vào chỗ đau ghi trong hồ sơ.
 * Trả về { type } gồm 'load' (from, to), 'harder', 'easier', 'again', 'more' (goal, kg), 'hold' (goal, kg), 'careful', hoặc null khi chưa đủ dữ liệu.
 */
export function adviceFor(move, history, isCareful = false) {
  const { plan: { kind, sets: planned }, range: [low, top] } = move;
  const recent = history.filter(item => item.kind === kind).slice(-2).map(({ sets }) => {
    const kg = most(sets.map(set => set.kg ?? 0)), working = sets.filter(set => (set.kg ?? 0) === kg);
    return { kg, worst: Math.min(...working.map(set => set.amount)), spare: working.at(-1).spare ?? null, isEnough: working.length >= Math.min(2, planned) };
  });
  const last = recent.at(-1);
  if (!last) return null;
  const twice = recent.length === 2 && recent[0].kg === last.kg;
  if (twice && recent.every(item => item.worst < low)) return { type: 'easier' };
  if (isCareful) return { type: 'careful' };
  if (last.worst >= top) {
    const isEasy = last.isEnough && last.spare >= EASY;
    if (!isEasy && !(twice && recent.every(item => item.isEnough && item.worst >= top))) return { type: 'again' };
    if (move.equipment !== 'ta' || !last.kg) return { type: 'harder' };
    const from = Math.ceil(last.kg * 1.02 * 2) / 2; // tạ thường chênh nhau từng nửa cân
    return { type: 'load', from, to: Math.max(from, Math.floor(last.kg * 1.1 * 2) / 2) };
  }
  if (last.spare === 0) return { type: 'hold', goal: last.worst, kg: last.kg };
  return { type: 'more', goal: Math.min(top, last.worst + (kind === 'time' ? (top <= 15 ? 2 : 5) : Math.max(1, (last.spare ?? 0) - 2))), kg: last.kg };
}
