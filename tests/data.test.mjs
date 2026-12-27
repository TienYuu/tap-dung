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

/** Phần đầu của tệp chuyển động, và tư thế ở khung đầu, khung cuối. */
function readMotion(id) {
  const buffer = readFileSync(join(ROOT, `data/motion/${id}.bin`));
  const length = buffer.readUInt32LE(0);
  const head = JSON.parse(buffer.subarray(4, 4 + length));
  const size = 4 + length + head.frames * (12 + head.bones.length * 8 + head.props * 28);
  const pose = frame => {
    const turns = 4 + length + head.frames * 12 + frame * head.bones.length * 8;
    const moving = head.bones.map((bone, i) => [bone, [0, 1, 2, 3].map(k => buffer.readInt16LE(turns + i * 8 + k * 2) / 32767)]);
    return { height: buffer.readFloatLE(4 + length + frame * 12 + 4), turns: { ...head.still, ...Object.fromEntries(moving) } };
  };
  return { ...head, bones: [...head.bones, ...Object.keys(head.still)], duration: (head.frames - 1) / head.fps, fits: size === buffer.length, first: pose(0), last: pose(head.frames - 1) };
}

/** Góc lệch lớn nhất giữa hai tư thế, tính bằng độ. */
function gapBetween(a, b) {
  return Math.max(...Object.keys(a.turns).map(bone => {
    const dot = a.turns[bone].reduce((sum, value, k) => sum + value * b.turns[bone][k], 0) / Math.hypot(...a.turns[bone]) / Math.hypot(...b.turns[bone]);
    return 2 * Math.acos(Math.min(1, Math.abs(dot))) * 180 / Math.PI;
  }));
}

test('mọi động tác trong thư mục đều có trong danh sách', () => {
  assert.deepEqual(filesIn('data/moves').map(file => file.slice(11, -5)).sort(), [...ids].sort());
});

for (const id of ids) {
  test(`${id}: đủ nội dung, ảnh và chuyển động khớp nhau`, () => {
    const move = json(`data/moves/${id}.json`), motion = readMotion(id);
    assert.equal(move.id, id);
    assert.ok(motion.fits, 'tệp chuyển động sai kích thước');
    assert.equal(motion.props, (move.props ?? []).reduce((sum, item) => sum + (HELD.includes(item.type) ? item.count ?? 1 : 0), 0));
    assert.ok(move.steps.length >= 4 && move.mistakes.length >= 3 && move.closeups.length === 3);
    assert.ok(!move.lead || move.steps[0].time[1] === move.lead, 'lead phải bằng cuối bước vào thế');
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
    if (move.use === 'stretch') assert.ok([1, 2].includes(move.hold?.length), 'giãn cơ phải có chỗ giữ');
    for (const { from, loop: [start, end], side } of move.hold ?? []) {
      assert.ok(from < start && start < end && end <= motion.duration && (move.hold.length === 1) === !side, 'hold sai');
    }
    if (move.equipment) assert.ok(EQUIPMENT.includes(move.equipment) && [1, 2, 3].includes(move.level) && move.dose && move.muscles.main.length, 'thiếu dụng cụ, độ khó, số lần hoặc nhóm cơ');
    for (const group of [...move.muscles?.main ?? [], ...move.muscles?.support ?? []]) assert.ok(groups.includes(group), `không có nhóm cơ ${group}`);
  });
}

for (const { id, name, moves } of json('data/index.json').sections.filter(section => section.chain)) {
  test(`${id}: thức sau bắt đầu đúng tư thế cuối thức trước`, () => {
    const motions = moves.map(readMotion);
    for (const [i, motion] of motions.entries()) {
      const before = motions.at(i - 1); // thức đầu nối với thức cuối, để chạy lại cả bài cũng liền
      assert.ok(gapBetween(before.last, motion.first) < 0.5, `${name}: ${moves.at(i - 1)} sang ${moves[i]} bị lệch tư thế`);
      assert.ok(Math.abs(before.last.height - motion.first.height) < 0.002, `${name}: ${moves.at(i - 1)} sang ${moves[i]} bị lệch độ cao`);
    }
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

test('người mẫu có đủ khối cơ cho mọi nhóm cơ của app', () => {
  const buffer = readFileSync(join(ROOT, 'data/people/khung.glb'));
  const { meshes } = JSON.parse(buffer.subarray(20, 20 + buffer.readUInt32LE(12)));
  const { co: muscles, nhom: groups } = meshes.find(mesh => mesh.name === 'co').extras;
  assert.ok(muscles.length > 150);
  for (const { id } of JSON.parse(readFileSync(join(ROOT, 'data/muscles.json'))).groups) {
    const index = groups.findIndex(group => group.ma === id);
    assert.ok(index >= 0 && muscles.some(muscle => muscle.nhom === index), id);
  }
});
