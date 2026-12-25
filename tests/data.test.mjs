import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';
import { ISSUES as PROFILE_ISSUES } from '../src/core/profile.js';
import { EQUIPMENT as KINDS, filterMoves } from '../src/core/catalog.js';
import { createCatalog, createPrecache } from '../tools/build.mjs';
import { filesIn, ROOT } from '../tools/files.mjs';

const json = file => JSON.parse(readFileSync(join(ROOT, file), 'utf8'));
const ids = json('data/index.json').sections.flatMap(section => section.moves);
const groups = json('data/muscles.json').groups.map(group => group.id);

const HELD = ['ring', 'dumbbell']; // dụng cụ cầm tay trong src/stage/props.js
const EQUIPMENT = KINDS.map(kind => kind.id);
const ISSUES = PROFILE_ISSUES.map(issue => issue.id);

/** Phần đầu của tệp chuyển động. */
function motionHead(id) {
  const buffer = readFileSync(join(ROOT, `data/motion/${id}.bin`));
  const length = buffer.readUInt32LE(0);
  const head = JSON.parse(buffer.subarray(4, 4 + length));
  const size = 4 + length + head.frames * (12 + head.bones.length * 8 + head.props * 28);
  return { ...head, bones: [...head.bones, ...Object.keys(head.still)], duration: (head.frames - 1) / head.fps, fits: size === buffer.length };
}

test('mọi động tác trong thư mục đều có trong danh sách', () => {
  assert.deepEqual(filesIn('data/moves').map(file => file.slice(11, -5)).sort(), [...ids].sort());
});

for (const id of ids) {
  test(`${id}: đủ nội dung, ảnh và chuyển động khớp nhau`, () => {
    const move = json(`data/moves/${id}.json`), motion = motionHead(id);
    assert.equal(move.id, id);
    assert.ok(motion.fits, 'tệp chuyển động sai kích thước');
    assert.ok(existsSync(join(ROOT, `data/people/${move.person}.glb`)));
    assert.equal(motion.props, (move.props ?? []).reduce((sum, item) => sum + (HELD.includes(item.type) ? item.count ?? 1 : 0), 0));
    assert.ok(move.steps.length >= 4 && move.mistakes.length >= 3 && move.closeups.length === 3);
    for (const [i, step] of move.steps.entries()) {
      const [from, to] = step.time;
      assert.ok(from < to && to <= motion.duration, `${step.name}: thời gian nằm ngoài chuyển động`);
      if (i) assert.ok(from >= move.steps[i - 1].time[0], `${step.name}: sai thứ tự`);
      assert.ok(step.do.length && step.breath && step.gaze, `${step.name}: thiếu thuyết minh`);
      for (const bone of step.trails) assert.ok(motion.bones.includes(bone), `không có xương ${bone}`);
      assert.ok(existsSync(join(ROOT, `assets/moves/${id}/step-${i + 1}.webp`)));
    }
    for (const [i, closeup] of move.closeups.entries()) {
      assert.ok(motion.bones.includes(closeup.bone) && closeup.time <= motion.duration);
      assert.ok(existsSync(join(ROOT, `assets/moves/${id}/closeup-${i + 1}.webp`)));
    }
    assert.ok(existsSync(join(ROOT, `assets/moves/${id}/cover.webp`)));
    assert.ok((move.avoid ?? []).every(issue => ISSUES.includes(issue)), 'avoid có mã lạ');
    if (move.equipment) assert.ok(EQUIPMENT.includes(move.equipment) && [1, 2, 3].includes(move.level) && move.dose && move.muscles.main.length, 'thiếu dụng cụ, độ khó, số lần hoặc nhóm cơ');
    for (const group of [...move.muscles?.main ?? [], ...move.muscles?.support ?? []]) assert.ok(groups.includes(group), `không có nhóm cơ ${group}`);
  });
}

test('lọc bài theo dụng cụ, nhóm cơ và mức', () => {
  const { moves } = json('data/catalog.json').sections.find(section => section.id === 'calisthenics');
  assert.equal(filterMoves(moves, {}).length, moves.length);
  const back = filterMoves(moves, { equipment: ['xa-don', 'vong'], muscle: 'xo', level: 1 });
  assert.ok(back.length && back.every(move => ['xa-don', 'vong'].includes(move.equipment) && move.level === 1 && [...move.muscles.main, ...move.muscles.support].includes('xo')));
  const roles = filterMoves(moves, { muscle: 'bung' }).map(move => move.muscles.main.includes('bung'));
  assert.deepEqual(roles, roles.toSorted((a, b) => b - a), 'bài tập chính nhóm cơ phải đứng trước');
});

test('catalog.json và precache.js khớp với các file hiện tại (quên thì chạy npm run build)', () => {
  assert.equal(readFileSync(join(ROOT, 'data/catalog.json'), 'utf8'), createCatalog());
  assert.equal(readFileSync(join(ROOT, 'precache.js'), 'utf8'), createPrecache());
});
