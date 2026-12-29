const KEY = 'tap-dung-bai-tap';

/** Giới hạn khi nhập. reps là số lần, time, rest và roundRest là giây. */
export const LIMITS = { sets: [1, 20], reps: [1, 200], time: [5, 3600], rest: [0, 600], rounds: [1, 20], roundRest: [0, 900] };
const MOST_ITEMS = 60, MOST_WORKOUTS = 100;
const REP_SECONDS = 3.5; // ước lượng một lần làm của bài calisthenics

export function clamp(value, name, fallback) {
  const [low, high] = LIMITS[name], number = Math.round(Number(value));
  return value === '' || value === null || !Number.isFinite(number) ? fallback : Math.min(high, Math.max(low, number));
}

function cleanItem(raw) {
  if (typeof raw?.move !== 'string' || !/^[a-z0-9-]+$/.test(raw.move)) return null;
  const kind = raw.kind === 'time' ? 'time' : 'reps';
  return { move: raw.move, sets: clamp(raw.sets, 'sets', 3), kind, amount: clamp(raw.amount, kind, kind === 'time' ? 30 : 10), rest: clamp(raw.rest, 'rest', 60) };
}

/** Chỉ giữ phần đúng kiểu, để dữ liệu hỏng không làm hỏng app. */
export function cleanWorkouts(raw) {
  const seen = new Set();
  return (Array.isArray(raw) ? raw : []).filter(item => typeof item?.id === 'string' && /^[a-z0-9]+$/.test(item.id) && !seen.has(item.id) && seen.add(item.id)).slice(0, MOST_WORKOUTS).map(item => ({
    id: item.id,
    name: typeof item.name === 'string' ? item.name.slice(0, 60) : '',
    items: (Array.isArray(item.items) ? item.items : []).map(cleanItem).filter(Boolean).slice(0, MOST_ITEMS),
    rounds: clamp(item.rounds, 'rounds', 1),
    roundRest: clamp(item.roundRest, 'roundRest', 60),
    last: /^\d{4}-\d{2}-\d{2}$/.test(item.last) ? item.last : null,
    ...(item.short === true && { short: true }), // lấy từ bài mẫu dưới 5 phút, xem isShort
  }));
}

function read() {
  try { return cleanWorkouts(JSON.parse(localStorage.getItem(KEY))); } catch { return []; }
}

export let workouts = read();

/** Trả về false nếu máy không cho lưu. */
export function saveWorkouts(list) {
  workouts = cleanWorkouts(list);
  try { localStorage.setItem(KEY, JSON.stringify(workouts)); return true; } catch { return false; }
}

export const findWorkout = id => workouts.find(item => item.id === id);
export const titleOf = workout => workout.name.trim() || 'Bài chưa đặt tên';
export const createWorkout = () => ({ id: Date.now().toString(36), name: '', items: [], rounds: 1, roundRest: 60, last: null });
export const saveWorkout = workout => saveWorkouts(findWorkout(workout.id) ? workouts.map(item => (item.id === workout.id ? workout : item)) : [...workouts, workout]);
export const removeWorkout = id => saveWorkouts(workouts.filter(item => item.id !== id));

/** Động tác mới thêm vào bài, với số hiệp gợi ý lấy từ data/catalog.json. */
export const itemFor = move => cleanItem({ move: move.id, ...move.plan });

/** Thức dưỡng sinh tính theo lượt của người mẫu, calisthenics tính theo lần. */
export const isForm = move => !move.equipment;
export const unitOf = (move, kind) => (kind === 'time' ? 'giây' : isForm(move) ? 'lượt' : 'lần');
export const amountText = (item, move) => `${item.amount} ${unitOf(move, item.kind)}${item.kind === 'reps' && move.plan.each ? ` ${move.plan.each}` : ''}`;

/** Trải bài tập thành từng hiệp theo đúng thứ tự tập. rest là số giây nghỉ sau hiệp đó. */
export function setsOf({ items, rounds, roundRest }) {
  const list = [];
  for (let round = 1; round <= rounds; round++) {
    items.forEach((item, place) => {
      for (let set = 1; set <= item.sets; set++) {
        const endsRound = place === items.length - 1 && set === item.sets;
        list.push({ ...item, place, set, round, rest: endsRound ? (round < rounds ? roundRest : 0) : item.rest });
      }
    });
  }
  return list;
}

/** Ước lượng số giây của cả bài. moves: Map từ mã sang động tác trong danh mục. */
export function secondsOf(workout, moves) {
  return setsOf(workout).reduce((sum, { move, kind, amount, rest }) => {
    const info = moves.get(move);
    const one = isForm(info) ? info.seconds : REP_SECONDS * (info.plan.each ? 2 : 1);
    return sum + rest + (kind === 'time' ? amount : amount * one);
  }, 0);
}

/** Bài dưới 5 phút, tập xen trong ngày: không ghép khởi động và giãn cơ. Sửa cho dài ra thì tính như bài thường. */
export const isShort = (workout, moves) => workout.short === true && secondsOf(workout, moves) <= 300;

/** Bỏ động tác không còn trong app, ví dụ từ file sao lưu cũ. */
export const withKnownMoves = (workout, moves) => ({ ...workout, items: workout.items.filter(item => moves.has(item.move)) });
