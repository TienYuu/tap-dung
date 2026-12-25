// Chạy sau mỗi lần sửa: npm run build
// Tạo data/catalog.json (danh mục cho trang đầu) và precache.js (danh sách file để chạy khi mất mạng).
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { appFiles, ROOT } from './files.mjs';

const json = file => JSON.parse(readFileSync(join(ROOT, file), 'utf8'));
const CATALOG = 'data/catalog.json';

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

export function createCatalog() {
  const sections = json('data/index.json').sections.map(section => ({
    ...section,
    seconds: section.chain ? Math.round(section.moves.reduce((sum, id) => sum + secondsOf(id), 0)) : undefined,
    moves: section.moves.map(id => {
      const { name, group, equipment, level, muscles, avoid } = json(`data/moves/${id}.json`);
      return { id, name, caption: captionOf(group), equipment, level, muscles, avoid };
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
