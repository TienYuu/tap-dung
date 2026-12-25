// Chụp ảnh bìa, ảnh từng bước, ảnh nhìn gần và biểu tượng app từ người mẫu 3D.
// Chạy: node tools/pictures.mjs [mã bài ...]. Cần Chrome và gói puppeteer-core (npm i --no-save puppeteer-core).
// CHROME: đường dẫn Chrome, mặc định /usr/bin/google-chrome.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
import { ROOT } from './files.mjs';
import { serve } from './serve.mjs';

/** Thời điểm và góc chụp ảnh bìa. */
const COVERS = { 'giuong-cung': { time: 8 }, 'ho-vo-moi': { time: 16.7, angle: 1.05 }, 'don-tien': { time: 10.8 }, 'keo-xa': { time: 4.9 }, 'dip-vong': { time: 3.9 } };

const server = await serve();
const browser = await puppeteer.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage();
page.on('pageerror', error => console.log('lỗi', error.message));
await page.goto(`${server.url}tools/pictures.html`);
await page.waitForFunction('window.ready');

async function save(file, options) {
  const data = await page.evaluate(input => window.shoot(input), options);
  writeFileSync(join(ROOT, file), Buffer.from(data.split(',')[1], 'base64'));
}

const index = JSON.parse(readFileSync(join(ROOT, 'data/index.json')));
const all = index.sections.flatMap(section => section.moves);
const chosen = process.argv.slice(2);
for (const id of chosen.length ? chosen : all) {
  const move = await page.evaluate(name => window.openMove(name), id);
  const folder = `assets/moves/${id}`;
  mkdirSync(join(ROOT, folder), { recursive: true });
  await save(`${folder}/cover.webp`, { width: 480, height: 560, angle: move.view, ...COVERS[id] });
  for (const [i, step] of move.steps.entries()) await save(`${folder}/step-${i + 1}.webp`, { width: 360, height: 450, time: step.still ?? step.time[1], trail: i, angle: step.view ?? move.view });
  for (const [i, closeup] of move.closeups.entries()) await save(`${folder}/closeup-${i + 1}.webp`, { width: 480, height: 480, time: closeup.time, closeup });
  console.log(id);
}
if (!chosen.length) {
  await page.evaluate(() => window.openMove('giuong-cung'));
  mkdirSync(join(ROOT, 'assets/icons'), { recursive: true });
  const icon = { time: 8, angle: 0.15, type: 'image/png' };
  await save('assets/icons/icon-192.png', { ...icon, width: 192, height: 192, crop: [0.05, 0.1, 0.88, 0.88] });
  await save('assets/icons/icon-512.png', { ...icon, width: 512, height: 512, crop: [0.05, 0.1, 0.88, 0.88] });
  await save('assets/icons/icon-maskable.png', { ...icon, width: 512, height: 512 });
}
await browser.close();
server.close();
