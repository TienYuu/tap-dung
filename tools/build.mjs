// Chạy sau mỗi lần sửa: npm run build
// Tạo data/catalog.json (danh mục cho trang đầu) và precache.js (danh sách file để chạy khi mất mạng).
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { appFiles, ROOT } from './files.mjs';

const json = file => JSON.parse(readFileSync(join(ROOT, file), 'utf8'));
const CATALOG = 'data/catalog.json';
const REPS_BY_FEEL = 6, RANGE_BY_FEEL = [3, 12]; // bài ghi "dừng khi còn sức làm thêm 1 đến 2 lần" không có con số cụ thể

/** "Bát đoạn cẩm, thức 1" còn "Thức 1", vì trang đầu đã chia theo phần. */
function captionOf(group) {
  const last = group.split(', ').at(-1);
  return last[0].toUpperCase() + last.slice(1);
}

/** Số giây của một chuyển động, đọc từ phần đầu của tệp. */
function secondsOf(id) {
  const buffer = readFileSync(join(ROOT, `data/motion/${id}.bin`));
  const { frames, fps } = JSON.parse(buffer.subarray(4, 4 + buffer.readUInt32LE(0)));
  return (frames - 1) / fps;
}

/** Số hiệp gợi ý khi thêm động tác vào bài tự soạn, đọc từ câu `dose`: "3 hiệp, mỗi hiệp 8 đến 15 lần mỗi chân. Nghỉ 1 phút." */
export function planOf(dose, isForm) {
  if (isForm) return { sets: 1, kind: 'reps', amount: dose.startsWith('Tập riêng') ? 1 : Number(dose.match(/\d+/)[0]), rest: 0 };
  const [, sets, eachSet] = dose.match(/^(\d+)(?: đến \d+)? (?:hiệp|lần|lượt)( mỗi bên)?, mỗi/);
  const [, amount, unit, each] = dose.match(/, mỗi (?:hiệp|lần|lượt)(?: hạ| giữ| đi)? (\d+)(?: đến \d+)? (lần|giây)(?: (mỗi (?:bên|chân|tay)))?/) ?? [null, REPS_BY_FEEL, 'lần'];
  const [, rest, restUnit] = dose.match(/Nghỉ (\d+)(?: đến \d+)? (phút|giây)/);
  return { sets: sets * (eachSet ? 2 : 1), kind: unit === 'giây' ? 'time' : 'reps', amount: Number(amount), each, rest: rest * (restUnit === 'phút' ? 60 : 1) };
}

/** Khoảng số lần hoặc số giây nên làm trong một hiệp, để biết khi nào tăng mức. Đọc từ `dose`, câu chỉ có một số thì hai đầu bằng nhau. */
export function rangeOf(dose) {
  const [, low, top = low] = dose.match(/, mỗi (?:hiệp|lần|lượt)(?: hạ| giữ| đi)? (\d+)(?: đến (\d+))? (?:lần|giây)/) ?? [null, ...RANGE_BY_FEEL];
  return [Number(low), Number(top)];
}

/** Thứ cần có ngoài dụng cụ chính, suy từ `props`. Xà có ghi độ cao riêng là xà hạ thấp. */
function needsOf(props = []) {
  const has = (type, fits = () => true) => props.some(item => item.type === type && fits(item));
  return [has('bar', item => item.y >= 0.4) && 'xà thấp', has('bar', item => item.y < 0.4) && 'chỗ móc gót chân', (has('box') || has('bench')) && 'ghế chắc', has('wall') && 'tường', has('door') && 'khung cửa', has('ladder') && 'thang gióng'].filter(Boolean);
}

export function createCatalog() {
  const harder = json('data/harder.json');
  const sections = json('data/index.json').sections.map(section => ({
    ...section,
    seconds: section.chain ? Math.round(section.moves.reduce((sum, id) => sum + secondsOf(id), 0)) : undefined,
    moves: section.moves.map(id => {
      const { name, origin, group, equipment, level, muscles, avoid, dose, harder: hint = '', props, use, hold } = json(`data/moves/${id}.json`);
      const seconds = equipment ? undefined : Math.round(secondsOf(id));
      return { id, name, origin, caption: captionOf(group), equipment, level, muscles, avoid, dose, needs: equipment && needsOf(props), seconds, plan: planOf(dose, !equipment), ...(equipment && { range: rangeOf(dose), loads: equipment === 'ta' || /tạ(?= |,|\.|$)/.test(hint) || undefined, next: harder[id] }), use, sides: hold && (hold.length > 1 ? hold.map(({ side }) => side) : ['']) };
    }),
  }));
  return `${JSON.stringify({ sections }).replaceAll('{"id"', '\n{"id"')}\n`;
}

// Phần tải sau, theo thứ tự cần tới. Mọi file khác thuộc phần lõi, phải có thì app mới mở được khi mất mạng.
const LATER = [/^assets\/moves\/.*\/cover\.webp$/, /^data\/people\//, /^data\/moves\//, /^data\/motion\//, /^assets\/moves\//];
const turnOf = file => LATER.findIndex(pattern => pattern.test(file));

export function createPrecache() {
  const names = appFiles().sort((a, b) => turnOf(a) - turnOf(b) || (a < b ? -1 : 1));
  const hashOf = file => createHash('sha256').update(readFileSync(join(ROOT, file))).digest('hex').slice(0, 12);
  const content = { core: names.filter(file => turnOf(file) < 0), files: Object.fromEntries(names.map(file => [file, hashOf(file)])) };
  return `// File này được tạo tự động, đừng sửa tay. Chạy: npm run build\nself.PRECACHE = ${JSON.stringify(content, null, 1)};\n`;
}

if (process.argv[1]?.endsWith('build.mjs')) {
  writeFileSync(join(ROOT, CATALOG), createCatalog());
  writeFileSync(join(ROOT, 'precache.js'), createPrecache());
  console.log(`${CATALOG}, precache.js`);
}
