import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize } from 'node:path';
import { ROOT } from './files.mjs';

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2' };

/** Máy chủ tĩnh nhỏ cho công cụ chụp ảnh và kiểm tra. base: chạy trong thư mục con, giống github.io/<repo>/. */
export async function serve(base = '/') {
  const server = createServer(async (request, response) => {
    const path = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
    try {
      if (!path.startsWith(base)) throw new Error('ngoài thư mục');
      const file = normalize(path.slice(base.length)) || '.';
      const body = await readFile(join(ROOT, file === '.' || file.endsWith('/') ? `${file}/index.html` : file));
      response.writeHead(200, { 'content-type': TYPES[extname(file) || '.html'] ?? 'application/octet-stream' });
      response.end(body);
    } catch { response.writeHead(404).end(); }
  });
  await new Promise(resolve => server.listen(0, resolve));
  return { url: `http://localhost:${server.address().port}${base}`, close: () => server.close() };
}
