import { ageFrom, dailyEnergy } from './body.js';
import { plain } from './catalog.js';
import { loadJson } from './data.js';
import { isDate, today } from './dates.js';
import { currentWeight, profile } from './profile.js';

const KEY = 'tap-dung-do-an';
const MOST = { items: 100, products: 200 };
export const GRAMS = [0, 5000];
/** kcal mỗi gam đạm, bột đường, chất béo. Cùng hệ số với Bảng thành phần thực phẩm Việt Nam 2007 và Codex. */
const PER_GRAM = { protein: 4, carb: 4, fat: 9 };
const KJ = 4.184;

/** Giá trị dinh dưỡng tham chiếu một ngày, Phụ lục II Thông tư 30/2026/TT-BYT. Đường tổng số chưa có mức. */
export const REFERENCE = { kcal: 2000, protein: 50, carb: 325, fat: 56, saturated: 20, sodium: 2000 };
/** Các dòng trên nhãn, đúng tên và đơn vị ở Điều 5, Điều 6 Thông tư 30/2026/TT-BYT. extra: chỉ một số loại thực phẩm phải ghi. */
export const NUTRIENTS = [
  { id: 'protein', name: 'Chất đạm', unit: 'g' }, { id: 'carb', name: 'Carbohydrat', unit: 'g' }, { id: 'sugar', name: 'Đường tổng số', unit: 'g', extra: true },
  { id: 'fat', name: 'Chất béo', unit: 'g' }, { id: 'saturated', name: 'Chất béo bão hoà', unit: 'g', extra: true }, { id: 'sodium', name: 'Natri', unit: 'mg' },
];
/** Nhãn ghi số cho bao nhiêu. size: lượng ứng với số trên nhãn, eaten: lượng ăn điền sẵn. */
export const BASES = [
  { id: 'g', name: '100 g', size: 100, unit: 'g', eaten: 100 }, { id: 'ml', name: '100 ml', size: 100, unit: 'ml', eaten: 100 },
  { id: 'phan', name: '1 khẩu phần', size: 1, unit: 'khẩu phần', eaten: 1 }, { id: 'goi', name: '1 gói, hộp, lon', size: 1, unit: 'gói, hộp, lon', eaten: 1 },
];
export const baseOf = id => BASES.find(base => base.id === id) ?? BASES[0];

export async function loadFoods() {
  const data = await loadJson('data/foods.json');
  return { ...data, byId: new Map([...data.dishes, ...data.foods].map(item => [item.id, item])) };
}

/** Lọc theo nhóm, hoặc tìm theo tên trong mọi nhóm, không cần gõ dấu. Tên có đúng cụm từ đứng trước. Nhóm 'mon' là các món đã nấu. */
export function findFoods({ dishes, foods }, { group = 'mon', text = '' }) {
  const phrase = plain(text).trim();
  if (!phrase) return group === 'mon' ? dishes : foods.filter(food => food.group === group);
  const words = phrase.split(/\s+/);
  const rank = item => (plain(item.name).startsWith(phrase) ? 0 : plain(item.name).includes(phrase) ? 1 : 2);
  return [...foods, ...dishes].filter(item => words.every(word => plain(`${item.name} ${item.also ?? ''}`).split(/[^a-z0-9]+/).some(part => part.startsWith(word)))).sort((a, b) => rank(a) - rank(b));
}

/** Cộng các nguyên liệu: parts là [món trong bảng, số gam, đã cân lúc chín]. Cân lúc chín thì đổi về gam sống bằng tỉ lệ `cooked`. */
export function sumParts(parts) {
  const total = [0, 0, 0, 0];
  for (const [food, grams, isCooked] of parts) {
    const raw = isCooked && food.cooked ? grams / food.cooked : grams;
    food.per100.forEach((value, i) => { total[i] += value * raw / 100; });
  }
  const [kcal, protein, fat, carb] = total;
  return { kcal, protein, fat, carb };
}
export const dishParts = (dish, byId) => dish.parts.map(([id, grams]) => [byId.get(id), grams]);

const isNumber = value => typeof value === 'number' && Number.isFinite(value) && value >= 0;
const energyOf = values => Object.entries(PER_GRAM).reduce((sum, [id, factor]) => sum + (values[id] ?? 0) * factor, 0);

/**
 * Tính phần đã ăn từ số trên nhãn. label: { base, kcal, isKj, protein, carb… }, ô trống là null.
 * Nhãn được phép bỏ dòng có lượng rất nhỏ, nên ô trống tính là 0. Không có năng lượng thì suy từ đạm, carbohydrat, chất béo.
 * Trả về null nếu chưa đủ số để tính. warning: 'kj' khi có vẻ nhầm đơn vị, 'off' khi các số không khớp nhau.
 */
export function readLabel(label, eaten) {
  const guess = energyOf(label), isGuess = !isNumber(label.kcal);
  if (isGuess && !guess) return null;
  const kcal = isGuess ? guess : label.isKj ? label.kcal / KJ : label.kcal, share = eaten / baseOf(label.base).size;
  const isFull = Object.keys(PER_GRAM).every(id => isNumber(label[id]));
  const isNear = (value, goal) => Math.abs(value - goal) <= Math.max(20, goal * 0.25);
  const warning = isGuess || !isFull || isNear(kcal, guess) ? '' : !label.isKj && isNear(kcal / KJ, guess) ? 'kj' : 'off';
  const values = Object.fromEntries(NUTRIENTS.filter(({ id }) => isNumber(label[id])).map(({ id }) => [id, label[id] * share]));
  return { ...values, kcal: kcal * share, isGuess, warning };
}

/** Mức năng lượng nên ăn theo hồ sơ sức khoẻ. Chưa đủ hồ sơ thì null. */
export function energyTarget() {
  const weight = currentWeight();
  if (!weight || !profile.height || !profile.birthYear) return null;
  return dailyEnergy({ ...profile, weight, age: ageFrom(profile.birthYear) }).target;
}

const text = (value, most) => (typeof value === 'string' ? value.trim().slice(0, most) : '');
const isId = id => typeof id === 'string' && /^[a-z0-9]+$/.test(id);
const unique = list => list.filter((item, i) => list.findIndex(other => other.id === item.id) === i);

/** Chỉ giữ phần đúng kiểu. items là những thứ đã ăn trong ngày `date`, products là nhãn đã lưu. */
export function cleanFood(raw) {
  const list = value => (Array.isArray(value) ? value : []).filter(item => isId(item?.id));
  const numbers = (item, ids) => Object.fromEntries(ids.filter(id => isNumber(item[id])).map(id => [id, item[id]]));
  return {
    date: isDate(raw?.date) ? raw.date : today(),
    items: unique(list(raw?.items).filter(item => isNumber(item.kcal))).slice(0, MOST.items)
      .map(item => ({ id: item.id, name: text(item.name, 80) || 'Món không tên', amount: text(item.amount, 40), kcal: item.kcal, ...numbers(item, ['protein', 'carb', 'fat']) })),
    products: unique(list(raw?.products)).slice(-MOST.products)
      .map(item => ({ id: item.id, name: text(item.name, 80) || 'Sản phẩm không tên', base: baseOf(item.base).id, isKj: item.isKj === true, ...numbers(item, ['kcal', ...NUTRIENTS.map(({ id }) => id)]) })),
  };
}

function read() {
  try { return cleanFood(JSON.parse(localStorage.getItem(KEY))); } catch { return cleanFood(null); }
}

export let food = read();

/** Trả về false nếu máy không cho lưu. */
export function saveFood(changes) {
  food = cleanFood({ ...food, ...changes });
  try { localStorage.setItem(KEY, JSON.stringify(food)); return true; } catch { return false; }
}

const newId = list => {
  let time = Date.now();
  while (list.some(({ id }) => id === time.toString(36))) time += 1;
  return time.toString(36);
};
/** Những thứ đã ăn hôm nay. Sang ngày mới thì bắt đầu lại từ đầu. */
export const eatenToday = () => (food.date === today() ? food.items : []);
export const addEaten = item => saveFood({ date: today(), items: [...eatenToday(), { ...item, id: newId(eatenToday()) }] });
export const removeEaten = id => saveFood({ date: today(), items: eatenToday().filter(item => item.id !== id) });
/** Trùng tên thì thay nhãn cũ. */
export const addProduct = product => {
  const kept = food.products.filter(item => plain(item.name) !== plain(product.name));
  return saveFood({ products: [...kept, { ...product, id: newId(kept) }] });
};
export const removeProduct = id => saveFood({ products: food.products.filter(item => item.id !== id) });
