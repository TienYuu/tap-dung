import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

globalThis.localStorage = { getItem: () => null, setItem() {}, removeItem() {} };
const { indexMoves } = await import('../src/core/catalog.js');
const { skillState, stepItems } = await import('../src/core/skills.js');
const { ROOT } = await import('../tools/files.mjs');

const json = file => JSON.parse(readFileSync(join(ROOT, file), 'utf8'));
const moves = indexMoves(json('data/catalog.json')), { skills } = json('data/skills.json'), find = id => skills.find(skill => skill.id === id);
const day = (move, kind, ...amounts) => ({ id: move, date: '2026-12-28', entries: [{ move, kind, sets: amounts.map(amount => ({ amount, kg: null })) }] });

test('lộ trình nào cũng trỏ tới động tác có thật, mốc nằm trong tầm số lần gợi ý, bậc cuối là khó nhất', () => {
  assert.equal(new Set(skills.map(({ id }) => id)).size, skills.length);
  for (const { id, cover, steps, sources, about, note } of skills) {
    assert.ok(moves.get(cover) && sources.length && about && note, id);
    assert.ok(steps.length >= 3 && new Set(steps.map(({ move }) => move)).size === steps.length, id);
    for (const { move, goal } of steps) assert.ok(moves.get(move)?.equipment && goal >= moves.get(move).range[0] && goal <= moves.get(move).range[1], `${id}: ${move}`);
    assert.equal(moves.get(steps.at(-1).move).level, 3, id);
  }
});

test('chưa có nhật ký thì ở bậc đầu, đạt mốc thì sang bậc sau, đạt bậc khó thì coi như qua các bậc dễ', () => {
  const skill = find('front-lever');
  assert.equal(skillState(skill, moves, []).at, 0);
  assert.equal(skillState(skill, moves, [day('treo-nguoi', 'time', 20, 29)]).at, 0);
  assert.equal(skillState(skill, moves, [day('treo-nguoi', 'time', 20, 30)]).at, 1);
  const { at, steps } = skillState(skill, moves, [day('front-lever-goi', 'time', 15)]);
  assert.equal(at, 4);
  assert.deepEqual(steps.map(({ passed }) => passed), [true, true, true, true, false, false]);
  assert.equal(skillState(skill, moves, [day('front-lever', 'time', 3)]).at, skill.steps.length);
});

test('ghi sai kiểu tính thì không lẫn: 30 lần không phải 30 giây', () => {
  assert.equal(skillState(find('front-lever'), moves, [day('treo-nguoi', 'reps', 30)]).at, 0);
});

test('bài tập cho một bậc gồm bậc đó và bậc ngay trước', () => {
  const skill = find('planche');
  assert.deepEqual(stepItems(skill, 0, moves).map(({ move }) => move), ['plank']);
  assert.deepEqual(stepItems(skill, 3, moves).map(({ move }) => move), ['planche-goi', 'tu-the-qua']);
});

test('thế giữ vài giây: thêm vào bài không bị nâng lên 5 giây, buổi tới chỉ tăng 2 giây', async () => {
  const { itemFor } = await import('../src/core/workouts.js'), { adviceFor } = await import('../src/core/progress.js');
  assert.equal(itemFor(moves.get('planche')).amount, 2);
  assert.equal(adviceFor(moves.get('front-lever'), [{ date: '2026-12-28', kind: 'time', sets: [{ amount: 3, kg: null }] }]).goal, 5);
});
