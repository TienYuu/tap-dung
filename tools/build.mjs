// Chạy sau mỗi lần sửa: npm run build
// Tạo precache.js: danh sách file để chạy khi mất mạng và mã phiên bản tính từ nội dung các file.
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { appFiles, ROOT } from './files.mjs';

export function createPrecache() {
  const files = appFiles();
  const hash = createHash('sha256');
  for (const file of files) hash.update(file).update(readFileSync(join(ROOT, file)));
  const content = { version: hash.digest('hex').slice(0, 12), files: ['./', ...files] };
  return `// File này được tạo tự động, đừng sửa tay. Chạy: npm run build\nself.PRECACHE = ${JSON.stringify(content, null, 2)};\n`;
}

if (process.argv[1]?.endsWith('build.mjs')) {
  writeFileSync(join(ROOT, 'precache.js'), createPrecache());
  console.log('precache.js');
}
