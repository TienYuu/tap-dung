import { readdirSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

export const ROOT = fileURLToPath(new URL('..', import.meta.url));

export function filesIn(folder, extension = '') {
  return readdirSync(join(ROOT, folder), { withFileTypes: true, recursive: true })
    .filter(entry => entry.isFile() && entry.name.endsWith(extension))
    .map(entry => relative(ROOT, join(entry.parentPath, entry.name)).split(sep).join('/'))
    .sort();
}

const SOURCE_ONLY = ['data/index.json', 'data/harder.json']; // chỉ dùng để tạo data/catalog.json

/** Những file app cần khi chạy. Sách hướng dẫn, công cụ và kiểm tra không nằm trong đây. */
export const appFiles = () => ['index.html', 'manifest.webmanifest', ...['assets', 'css', 'data', 'src', 'vendor'].flatMap(folder => filesIn(folder))]
  .filter(file => !SOURCE_ONLY.includes(file));
