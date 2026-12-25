import { loadIndex, loadMove, picture } from '../core/data.js';
import { canInstall, install } from '../core/offline.js';
import { esc } from './html.js';
import { nav } from './nav.js';

const card = move => `<a class="card" href="#${move.id}">
  <img src="${picture.cover(move.id)}" alt="" width="480" height="560" loading="lazy">
  <span class="card-name">${esc(move.name)}</span><span class="card-group">${esc(move.group)}</span></a>`;

export async function homePage() {
  const { sections } = await loadIndex();
  const blocks = await Promise.all(sections.map(async section => {
    const moves = await Promise.all(section.moves.map(loadMove));
    return `<section class="group"><h2>${esc(section.name)}</h2><p>${esc(section.note)}</p><div class="cards">${moves.map(card).join('')}</div></section>`;
  }));
  return {
    title: 'Tập Đúng',
    html: `<div class="home"><header class="home-head"><h1>Tập Đúng</h1><button class="install" type="button" hidden>Cài lên điện thoại</button></header>
      ${blocks.join('')}<footer><a href="#nguon">Nguồn và giấy phép</a></footer></div>${nav('moves')}`,
    ready(root) {
      const button = root.querySelector('.install');
      const refresh = () => { button.hidden = !canInstall(); };
      button.onclick = async () => { await install(); refresh(); };
      refresh();
      return { refresh };
    },
  };
}
