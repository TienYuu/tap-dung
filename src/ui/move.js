import { journal } from '../core/journal.js';
import { historyOf } from '../core/progress.js';
import { LEVELS, loadCatalog, nameOf } from '../core/catalog.js';
import { loadMove, loadMuscles, picture } from '../core/data.js';
import { hasClothes, isDressed, layerFor, prefs, setPref, toggleClothes } from '../core/prefs.js';
import { worriesOf } from '../core/profile.js';
import { speak, stopSpeaking } from '../core/speech.js';
import { esc } from './html.js';
import { icons } from './icons.js';

const VIEWS = [0, Math.PI / 2, Math.PI]; // trước, bên, sau
const VOICE_PROBLEM = 'Máy chưa có giọng đọc tiếng Việt. Vào Cài đặt, tìm "Chuyển văn bản thành giọng nói", rồi tải giọng Tiếng Việt.';

const control = (id, icon, label) => `<button type="button" data-control="${id}">${icons[icon]}<span>${label}</span></button>`;
const stepCard = (image, label, index) => `<button type="button" data-step="${index}"><img src="${image}" alt="" width="360" height="450"><span>${esc(label)}</span></button>`;
const spoken = (step, index) => `Bước ${index + 1}. ${step.name}. ${step.do.join(' ')} Nhịp thở: ${step.breath} Mắt và đầu: ${step.gaze}`;

/** Nhắc khi hồ sơ có ghi chỗ đau mà bài này dồn lực vào. */
function warning(move) {
  const worries = worriesOf(move);
  return worries.length ? `<p class="caution warn"><b>Hồ sơ của bạn có ghi: ${worries.join(', ')}.</b> Chọn bản dễ hơn, làm chậm và dừng ngay khi thấy đau hoặc khó chịu.</p>` : '';
}

function template(move, muscleNames, next, isSet) {
  const [main, support] = move.use === 'stretch' ? ['Cơ được giãn', 'Giãn thêm'] : ['Cơ chính', 'Cơ phụ'];
  const legend = move.muscles ? `<p class="legend"><b class="main">${main}:</b> ${muscleNames(move.muscles.main)}.${move.muscles.support.length ? ` <b class="support">${support}:</b> ${muscleNames(move.muscles.support)}.` : ''}</p>` : '';
  const levels = [['Tập bao nhiêu', move.dose], ['Dễ hơn', move.easier], ['Khó hơn', move.harder]].filter(([, text]) => text);
  const sources = move.sources.map(source => `<li><a href="${esc(source.url)}" target="_blank" rel="noopener">${esc(source.name)}</a></li>`).join('');
  return `<article class="move">
    <div class="stage-side">
      <header class="move-head${isSet ? ' set' : ''}"><a class="back" href="#" aria-label="Về danh sách">${icons.back}</a><div><h1>${esc(move.name)} <span lang="${/[a-z]/i.test(move.origin) ? 'en' : 'zh'}">${esc(move.origin)}</span></h1><p>${esc(move.group)}${move.level ? `, mức ${nameOf(LEVELS, move.level).toLowerCase()}` : ''}</p></div></header>
      <div class="stage"><p class="stage-note">Đang tải người mẫu…</p></div>
      <div class="controls" role="group" aria-label="Điều khiển hình">
        ${control('play', 'pause', 'Dừng')}${isSet ? control('chain', 'chain', 'Liền bài') : ''}${control('slow', 'slow', 'Chậm')}${control('view', 'view', 'Góc nhìn')}${control('mirror', 'mirror', 'Gương')}${control('layer', 'body', 'Da')}${hasClothes(move) ? control('clothes', 'shirt', 'Áo') : ''}${move.muscles ? control('muscles', 'muscle', 'Nhóm cơ') : ''}${control('speak', 'speak', 'Nghe')}
      </div>
    </div>
    <div class="text-side">
      <div class="strip">${stepCard(picture.cover(move.id), 'Cả bài', -1)}${move.steps.map((step, i) => stepCard(picture.step(move.id, i), `${i + 1}. ${step.name}`, i)).join('')}</div>
      <p class="voice-note" role="status" hidden>${VOICE_PROBLEM}</p>
      ${warning(move)}
      <section class="step-text" aria-live="polite"></section>
      ${legend}
      ${move.caution ? `<p class="caution">${esc(move.caution)}</p>` : ''}
      <section><h2>Nhìn gần</h2><div class="closeups">${move.closeups.map((item, i) => `<figure><img src="${picture.closeup(move.id, i)}" alt="" width="480" height="480" loading="lazy"><figcaption><b>${esc(item.name)}</b>${esc(item.note)}</figcaption></figure>`).join('')}</div></section>
      <section><h2>Lỗi hay gặp</h2><dl class="mistakes">${move.mistakes.map(item => `<dt>${esc(item.wrong)}</dt><dd>${esc(item.fix)}</dd>`).join('')}</dl></section>
      <section><h2>Luyện tập</h2><dl class="levels">${levels.map(([name, text]) => `<dt>${name}</dt><dd>${esc(text)}</dd>`).join('')}</dl>${move.level && historyOf(move.id, journal).length ? `<p class="details"><a href="#tien-bo/${move.id}">Xem tiến bộ của bạn</a></p>` : ''}</section>
      ${next ? `<a class="next" href="#${next.id}"><img src="${picture.cover(next.id)}" alt="" width="480" height="560" loading="lazy"><span>Tiếp theo<b>${esc(next.name)}</b></span></a>` : ''}
      <section class="basis"><p>${esc(move.basis)}</p>${sources ? `<ul>${sources}</ul>` : ''}</section>
    </div></article>`;
}

function stepText(step, index) {
  return `<h2>Bước ${index + 1}. ${esc(step.name)}</h2><ol>${step.do.map(line => `<li>${esc(line)}</li>`).join('')}</ol>
    <dl><div><dt>Nhịp thở</dt><dd>${esc(step.breath)}</dd></div><div><dt>Mắt và đầu</dt><dd>${esc(step.gaze)}</dd></div></dl>`;
}

/** Trang một động tác. getStage trả về sân khấu 3D dùng chung, hoặc null nếu máy không chạy được WebGL. chained: đang chạy liền cả bài. */
export async function movePage(id, getStage, chained = false) {
  const [move, { sections }] = await Promise.all([loadMove(id), loadCatalog()]);
  const { moves, chain: isSet = false } = sections.find(section => section.moves.some(item => item.id === id));
  const next = moves[moves.findIndex(item => item.id === id) + 1];
  const groups = move.muscles ? (await loadMuscles()).groups : [];
  const muscleNames = ids => ids.map(key => groups.find(group => group.id === key).name.toLowerCase()).join(', ');
  return { title: move.name, html: template(move, muscleNames, next, isSet), ready: root => start(root, move, getStage, isSet && { on: chained, next, first: moves[0] }) };
}

/** chain: bài nhiều thức thì có { on, next, first }, bài lẻ thì là false. */
function start(root, move, getStage, chain) {
  const find = selector => root.querySelector(selector);
  const host = find('.stage'), note = find('.stage-note'), cards = [...root.querySelectorAll('[data-step]')];
  let stage = null, selected = -1, shown = -1, view = 0, reading = false, open = true, joining = false;

  function press(name, on) { find(`[data-control=${name}]`)?.setAttribute('aria-pressed', on); }

  function showText(index) {
    if (shown === index) return;
    shown = index;
    find('.step-text').innerHTML = stepText(move.steps[index], index);
  }

  /** Đánh dấu bước đang chọn. Khi chạy cả bài, bước đang diễn ra có viền riêng. */
  function markCards(playing) {
    for (const card of cards) {
      const index = Number(card.dataset.step);
      card.setAttribute('aria-pressed', index === selected);
      card.classList.toggle('now', selected < 0 && index === playing);
    }
  }

  function showStill(index) {
    const image = index < 0 ? picture.cover(move.id) : picture.step(move.id, index);
    host.style.backgroundImage = `url("${new URL(image, document.baseURI).href}")`;
  }

  function showPlay() {
    const button = find('[data-control=play]');
    const playing = Boolean(stage?.playing);
    button.innerHTML = `${playing ? icons.pause : icons.play}<span>${playing ? 'Dừng' : 'Phát'}</span>`;
  }

  function select(index) {
    selected = index;
    if (stage) { stage.setStep(index); stage.playing = true; } else showStill(index);
    showText(Math.max(0, index));
    markCards(0);
    showPlay();
    const card = cards.find(item => Number(item.dataset.step) === index), strip = find('.strip');
    strip.scrollTo({ left: card.offsetLeft - strip.offsetLeft - (strip.clientWidth - card.clientWidth) / 2, behavior: 'smooth' });
  }

  function stopReading() {
    if (!reading) return;
    reading = false;
    press('speak', false);
    stopSpeaking();
  }

  /** Đọc bước đang chọn, xong thì sang bước kế, tới hết bài. */
  async function readAloud() {
    reading = true;
    press('speak', true);
    for (let index = Math.max(0, selected); reading && index < move.steps.length; index++) {
      if (selected !== index) select(index);
      const result = await speak(spoken(move.steps[index], index));
      if (result === 'stopped' || !open) return;
      find('.voice-note').hidden = result === 'done';
      if (result !== 'done') break;
    }
    stopReading();
  }

  /** Sang thức khác trong bài mà hình vẫn chạy tiếp. */
  function join(item) {
    joining = true;
    location.replace(`#${item.id}/lien`);
  }

  function applyChain() {
    press('chain', chain.on);
    if (!stage) return;
    stage.chained = Boolean(chain.on);
    if (chain.on && chain.next) { stage.prepare(chain.next.id); loadMove(chain.next.id).catch(() => {}); }
  }

  const actions = {
    play() {
      if (chain.on && stage?.finished) { join(chain.first); return; }
      if (stage) stage.playing = !stage.playing;
      showPlay();
    },
    chain() {
      chain.on = !chain.on;
      history.replaceState(null, '', `#${move.id}${chain.on ? '/lien' : ''}`);
      applyChain();
      if (chain.on && selected >= 0) { stopReading(); select(-1); }
    },
    slow() { setPref('slow', !prefs.slow); applyPrefs(); },
    view() {
      view = (view + 1) % VIEWS.length;
      stage?.setView(VIEWS[view]);
    },
    mirror() { setPref('mirror', !prefs.mirror); applyPrefs(); },
    layer() { setPref('layer', layerFor(move) === 'skin' ? 'muscles' : 'skin'); applyPrefs(); },
    clothes() { toggleClothes(move); applyPrefs(); },
    muscles() { // lớp da không tô màu, nên bấm nút này thì chuyển sang lớp cơ
      if (layerFor(move) === 'skin') { setPref('layer', 'muscles'); setPref('muscles', true); } else setPref('muscles', !prefs.muscles);
      applyPrefs();
    },
    speak() { if (reading) stopReading(); else readAloud(); },
  };

  function applyPrefs() {
    const layer = layerFor(move);
    for (const name of ['slow', 'mirror']) press(name, prefs[name]);
    press('layer', layer === 'skin');
    press('muscles', layer !== 'skin' && prefs.muscles);
    press('clothes', layer === 'skin' && isDressed(move));
    if (!stage) return;
    stage.speed = prefs.slow ? 0.5 : 1;
    stage.showBody(layer, prefs.muscles, isDressed(move));
    stage.canvas.classList.toggle('mirrored', prefs.mirror);
    stage.controls.rotateSpeed = prefs.mirror ? -1 : 1;
  }

  root.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (button?.dataset.control) actions[button.dataset.control]();
    if (button?.dataset.step) { stopReading(); select(Number(button.dataset.step)); }
  });

  press('speak', false);
  if (chain) applyChain();
  applyPrefs();
  showText(0);
  markCards(0);
  showStill(-1);

  (async () => {
    try {
      const ready = getStage();
      const continues = Boolean(ready.actor); // thức trước còn trên sân khấu
      host.classList.toggle('ready', continues);
      note.hidden = continues;
      ready.mount(host);
      if (!await ready.open(move, continues) || !open) return;
      stage = ready;
      stage.onEnd = () => { if (chain.next) join(chain.next); else showPlay(); };
      if (chain) applyChain();
      stage.onStep = index => { showText(index); markCards(index); };
      note.hidden = true;
      host.classList.add('ready');
      host.style.backgroundImage = '';
      applyPrefs();
      if (selected >= 0) stage.setStep(selected);
      stage.playing = chain.on || !matchMedia('(prefers-reduced-motion: reduce)').matches;
      showPlay();
    } catch (error) {
      console.error(error);
      if (open) note.textContent = navigator.onLine ? 'Không mở được hình 3D trên máy này. Bạn vẫn xem được ảnh từng bước.' : 'Chưa tải được hình 3D vì đang mất mạng.';
    }
  })();

  return {
    leave() {
      open = false;
      stopReading();
      if (!stage) return;
      stage.unmount();
      stage.onStep = stage.onEnd = () => {};
      stage.chained = false;
      if (!joining) stage.clear();
    },
  };
}
