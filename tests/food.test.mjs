import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';
import { ROOT } from '../tools/files.mjs';

const store = new Map();
globalThis.localStorage = { getItem: key => store.get(key) ?? null, setItem: (key, value) => store.set(key, String(value)) };

const core = await import('../src/core/food.js');
const { exportBackup, importBackup } = await import('../src/core/backup.js');
const { addDays, today } = await import('../src/core/dates.js');
const data = JSON.parse(readFileSync(join(ROOT, 'data/foods.json'), 'utf8'));
const byId = new Map(data.foods.map(item => [item.id, item]));
const near = (value, expected, gap = 0.5) => assert.ok(Math.abs(value - expected) <= gap, `${value} khác ${expected}`);
const ALCOHOL = ['bia', 'ruou'];

test('bảng thực phẩm: đủ trường, mã không trùng, calo khớp với đạm, béo, bột đường', () => {
  const ids = [...data.foods, ...data.dishes].map(({ id }) => id), groups = data.groups.map(({ id }) => id);
  assert.equal(new Set(ids).size, ids.length);
  for (const { id, name, group, from, per100, portions, cooked = 1 } of data.foods) {
    assert.ok(name && groups.includes(group) && /^(VN \d{4,5}|US \d{5})$/.test(from) && portions.length, id);
    assert.ok(portions.every(([label, grams]) => label && grams > 0) && cooked > 0.5 && cooked <= 1, id);
    const [kcal, protein, fat, carb] = per100, sum = 4 * protein + 9 * fat + 4 * carb;
    assert.ok(protein + fat + carb <= 101, id);
    if (!ALCOHOL.includes(id)) assert.ok(Math.abs(kcal - sum) <= Math.max(16, kcal * 0.1), `${id}: ${kcal} kcal nhưng cộng ra ${sum}`);
  }
  for (const dish of data.dishes) assert.ok(dish.parts.every(([id, grams]) => byId.has(id) && grams > 0) && dish.portion.startsWith('1 '), dish.id);
});

test('tính theo gam, đổi từ cân lúc chín về lúc sống', () => {
  near(core.sumParts([[byId.get('com-trang'), 150]]).kcal, 195);
  near(core.sumParts([[byId.get('ba-chi'), 100]]).kcal, 260);
  near(core.sumParts([[byId.get('ba-chi'), 75, true]]).kcal, 260);
  near(core.sumParts([[byId.get('com-trang'), 100, true]]).kcal, 130);
  const pho = core.sumParts(core.dishParts(data.dishes.find(({ id }) => id === 'pho-bo'), byId)).kcal;
  assert.ok(pho >= 350 && pho <= 400, 'phở bò nằm trong khoảng 350 đến 400 kcal của Viện Dinh dưỡng');
});

test('tìm không cần gõ dấu, tên khớp đứng trước, hiểu tiếng miền Nam', () => {
  const first = text => core.findFoods(data, { text })[0]?.id;
  for (const [text, id] of [['cơm trắng', 'com-trang'], ['trung', 'trung-ga'], ['ba chi', 'ba-chi'], ['thịt thăn', 'than-lon'], ['phở bò', 'pho-bo'], ['cá lóc', 'ca-qua'], ['heo ba rọi', 'ba-chi']]) assert.equal(first(text), id, text);
  assert.equal(core.findFoods(data, { text: 'xyz' }).length, 0);
  assert.deepEqual(core.findFoods(data, {}), data.dishes);
});

test('nhãn: theo 100 g, theo gói, đổi kJ, ô trống, báo số lạ', () => {
  const biscuit = { base: 'g', kcal: 480, protein: 6, carb: 66, fat: 21, sodium: 300 };
  const part = core.readLabel(biscuit, 50);
  near(part.kcal, 240);
  near(part.sodium, 150);
  assert.equal(part.warning, '');
  assert.ok(!('sugar' in part), 'dòng nhãn không ghi thì không hiện');
  near(core.readLabel({ ...biscuit, base: 'goi' }, 0.5).kcal, 240);
  near(core.readLabel({ ...biscuit, kcal: 2008, isKj: true }, 100).kcal, 480, 1);
  assert.equal(core.readLabel({ ...biscuit, kcal: 2008 }, 100).warning, 'kj');
  assert.equal(core.readLabel({ ...biscuit, kcal: 48 }, 100).warning, 'off');
  const guess = core.readLabel({ base: 'g', kcal: null, protein: 6, carb: 66, fat: 21 }, 100);
  assert.equal(guess.isGuess, true);
  near(guess.kcal, 477);
  assert.equal(core.readLabel({ base: 'g', kcal: null, sodium: 5 }, 100), null);
  near(core.readLabel({ base: 'ml', kcal: 42 }, 330).kcal, 138.6);
});

test('ngày mới bắt đầu lại, nhãn đã lưu thì còn; file sao lưu giữ nhãn', () => {
  core.addEaten({ name: 'Cơm', amount: '150 g', kcal: 195 });
  core.addEaten({ name: 'Trứng', amount: '48 g', kcal: 80 });
  assert.equal(core.eatenToday().length, 2);
  core.removeEaten(core.eatenToday()[0].id);
  assert.deepEqual(core.eatenToday().map(({ name }) => name), ['Trứng']);
  core.addProduct({ name: 'Bánh A', base: 'g', kcal: 480, sugar: null });
  core.addProduct({ name: 'bánh a', base: 'g', kcal: 500 });
  assert.deepEqual(core.food.products.map(({ kcal }) => kcal), [500], 'trùng tên thì thay');
  core.saveFood({ date: addDays(today(), -1) });
  assert.equal(core.eatenToday().length, 0);
  const file = exportBackup();
  core.saveFood({ products: [] });
  assert.equal(importBackup(file), true);
  assert.equal(core.food.products[0].name, 'bánh a');
  importBackup(JSON.stringify({ app: 'tap-dung', version: 4, profile: {} }));
  assert.equal(core.food.products.length, 1, 'file cũ không làm mất nhãn');
  const messy = core.cleanFood({ date: 'x', items: [{ id: 'a', kcal: 'nhiều' }, { id: '<b>', kcal: 1 }, null], products: [{ id: 'c', base: 'z', kcal: -1 }] });
  assert.deepEqual([messy.items.length, messy.products[0].base, 'kcal' in messy.products[0]], [0, 'g', false]);
});
