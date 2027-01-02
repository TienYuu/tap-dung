import { beep, buzz, keepAwake } from '../core/cues.js';
import { loadMove, picture } from '../core/data.js';
import { hasClothes, isDressed, layerFor, prefs, setPref, toggleClothes } from '../core/prefs.js';
import { today } from '../core/dates.js';
import { findRecord, journal, recordOf, saveRecord } from '../core/journal.js';
import { findPlan, loadPlans } from '../core/plans.js';
import { worriesOf } from '../core/profile.js';
import { historyOf } from '../core/progress.js';
import { dropSession, keepSession, Session, unfinished } from '../core/session.js';
import { speak, stopSpeaking } from '../core/speech.js';
import { sessionSets } from '../core/warmup.js';
import { amountText, findWorkout, isForm, saveWorkout, titleOf, unitOf } from '../core/workouts.js';
import { setsText } from './format.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { recordEditor, saveProblem } from './record.js';
import { asksSpare, bindSetEditors, setEditor, spareButtons } from './stepper.js';

const VIEWS = [0, Math.PI / 2, Math.PI]; // trước, bên, sau
const PHASES = { ready: 'Chuẩn bị', work: 'Tập', rest: 'Nghỉ' };
const PARTS = { // hai phần app ghép thêm vào đầu và cuối bài, xem core/warmup.js
  warm: { name: 'Khởi động', skip: 'Bỏ khởi động, vào bài luôn', opening: 'Khởi động trước.' },
  stretch: { name: 'Giãn cơ', skip: 'Bỏ giãn cơ, kết thúc buổi tập', opening: 'Xong phần tập. Giờ giãn cơ.' },
};
const TICK = 200, WARN = 3, MORE = 15; // mili giây mỗi nhịp đồng hồ; số giây cuối có tiếng bíp; giây nghỉ thêm

const clock = seconds => (seconds < 60 ? String(seconds) : `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`);
const swapSides = text => text.replace(/trái|phải/g, side => (side === 'trái' ? 'phải' : 'trái'));
const control = (id, icon, label) => `<button type="button" data-control="${id}">${icons[icon]}<span>${label}</span></button>`;

function template(workout, home, isResumed) {
  return `<article class="move train">
    <div class="stage-side">
      <header class="move-head"><a class="back" href="${home}" aria-label="Thoát buổi tập">${icons.back}</a><div><h1></h1><p class="where"></p></div></header>
      <div class="stage"><p class="stage-note" hidden></p></div>
      <div class="controls" role="group" aria-label="Điều khiển buổi tập">
        ${control('play', 'pause', 'Dừng')}${control('previous', 'previous', 'Lùi')}${control('skip', 'skip', 'Bỏ qua')}${control('view', 'view', 'Góc nhìn')}${control('layer', 'body', 'Da')}${control('clothes', 'shirt', 'Áo')}${control('muscles', 'muscle', 'Nhóm cơ')}${control('sound', 'speak', 'Tiếng')}
      </div>
    </div>
    <div class="text-side">
      <div class="bar" role="progressbar" aria-label="Đã tập" aria-valuemin="0"><i></i></div>
      <section class="now"><p class="phase" role="status"></p><p class="clock"></p>
        <div class="now-buttons"><button type="button" class="go"></button><button type="button" class="more">Thêm ${MORE} giây</button></div>
        <button type="button" class="skip-part" hidden></button>
        <div class="did" hidden></div>
        <p class="upcoming"></p><p class="before" hidden></p></section>
      ${isResumed ? '<p class="caution resumed">Đang tập tiếp từ chỗ dừng lần trước. <button type="button" class="restart">Tập lại từ đầu</button></p>' : ''}
      <p class="caution warn worries" hidden></p>
      <section class="step-text"></section>
      <p class="details"><a></a></p>
    </div></article>`;
}

function finishedPage(workout, session, editor, saved) {
  const minutes = Math.max(1, Math.round(session.spent / 60));
  return `<div class="about finished"><h1>Đã tập xong</h1><p>${esc(titleOf(workout))}</p>
    <dl class="rows"><dt>Thời gian</dt><dd>${minutes} phút</dd><dt>Số hiệp đã tập</dt><dd>${session.done} trên ${session.total}</dd></dl>
    ${saveProblem(saved)}
    <p>Đi lại nhẹ nhàng vài phút, thở đều rồi mới ngồi nghỉ. Uống nước từng ngụm nhỏ.</p>
    ${editor?.html ?? ''}
    <div class="compose-end"><a class="chain" href="#">${icons.check}<span>Xong</span></a><a class="chain plain" href="#nhat-ky">${icons.calendar}<span>Xem nhật ký</span></a></div></div>`;
}

/** Mức tạ của lần tập gần nhất, để điền sẵn. */
const lastKg = move => historyOf(move, journal).at(-1)?.sets.at(-1).kg ?? null;

/** Trang tập theo một bài đã soạn, một bài mẫu hoặc cả bài liền. getStage giống ở movePage. */
export async function trainPage(id, getStage) {
  const plans = await loadPlans(), plan = findPlan(id, plans);
  if (!plan) return { title: 'Bài của tôi', html: '<div class="about"><h1>Bài tập này chưa có động tác nào</h1><p><a href="#bai-tap">Về bài của tôi</a></p></div>' };
  const { workout, home } = plan, sets = sessionSets(workout, plans.moves), kept = unfinished(id, sets.length);
  return { title: titleOf(workout), html: template(workout, home, kept), ready: root => start(root, workout, plans.moves, new Session(sets, { ...kept, lastKg }), getStage) };
}

function start(root, workout, moves, session, getStage) {
  const find = selector => root.querySelector(selector);
  const host = find('.stage'), note = find('.stage-note');
  const release = keepAwake();
  const infoOf = set => moves.get(set.move);
  let stage = null, open = true, view = 0, shown = null, loading = '', before = '', turns = 0, last = performance.now(), beeped = 0, step = -1, saved = true, kept = null, partBefore = '';

  const press = (name, on) => find(`[data-control=${name}]`).setAttribute('aria-pressed', on);
  /** Thức dưỡng sinh tính theo lượt: người mẫu làm đủ số lượt thì tự sang hiệp sau. */
  const isGuided = () => session.phase === 'work' && session.current.kind === 'reps' && isForm(infoOf(session.current));
  /** "hiệp 2, 12 lần" khi vẫn là động tác vừa tập, còn không thì gọi tên động tác. */
  const taskOf = index => {
    const set = session.sets[index], info = infoOf(set);
    if (set.part) return `${set.turn ? set.side.toLowerCase() : [info.name, set.side.toLowerCase()].filter(Boolean).join(', ')}, ${set.amount} giây`;
    return `${set.set > 1 && session.sets[index - 1]?.move === set.move ? `hiệp ${set.set}` : info.name}, ${amountText(set, info)}`;
  };
  const say = text => { if (prefs.sound) speak(text); };

  function label(set) {
    if (set.part) return [PARTS[set.part].name, `Động tác ${set.place + 1} trên ${set.count}`, set.side].filter(Boolean).join(' · ');
    const parts = [`Hiệp ${set.set} trên ${workout.items[set.place].sets}`];
    if (workout.items.length > 1) parts.unshift(`Động tác ${set.place + 1} trên ${workout.items.length}`);
    if (workout.rounds > 1) parts.push(`Vòng ${set.round} trên ${workout.rounds}`);
    return parts.join(' · ');
  }

  function showCount() {
    const { phase, left, current } = session, info = infoOf(current);
    let number, unit;
    if (left !== null) [number, unit] = [clock(Math.max(0, Math.ceil(left))), left > 59 ? '' : 'giây'];
    else if (isGuided() && stage) [number, unit] = [`${Math.min(turns + 1, current.amount)}/${current.amount}`, 'lượt'];
    else [number, unit] = [current.amount, `${unitOf(info, current.kind)}${info.plan.each ? ` ${info.plan.each}` : ''}`];
    const text = `<b>${number}</b> ${unit}`;
    if (find('.clock').innerHTML !== text) find('.clock').innerHTML = text;
    root.firstElementChild.dataset.phase = phase;
  }

  function showStep(index) {
    const move = shown?.steps ? shown : null;
    if (!move || step === index) return;
    step = index;
    const { name, do: lines, breath } = move.steps[index], turned = session.current.turn ? swapSides : text => text;
    find('.step-text').innerHTML = turned(`<h2>${esc(name)}</h2><ol>${lines.map(line => `<li>${esc(line)}</li>`).join('')}</ol><dl><div><dt>Nhịp thở</dt><dd>${esc(breath)}</dd></div></dl>`);
  }

  function showPlay() {
    find('[data-control=play]').innerHTML = `${session.paused ? icons.play : icons.pause}<span>${session.paused ? 'Tiếp' : 'Dừng'}</span>`;
    root.firstElementChild.classList.toggle('paused', session.paused);
  }

  /** Lúc nghỉ: sửa số vừa làm của hiệp trước. Lúc chuẩn bị và tập: nhắc số của buổi trước. */
  function showDone() {
    const at = session.index - 1, done = session.phase === 'rest' && !session.sets[at].part && session.log[at], info = done && infoOf(session.sets[at]);
    find('.did').hidden = !done || isForm(info);
    if (done && !isForm(info)) find('.did').innerHTML = `<div data-set="${at}"><p>Hiệp vừa rồi làm được</p><div class="set-row">${setEditor(done, session.sets[at].kind, info, 'hiệp vừa rồi')}</div>${asksSpare(info, session.sets[at].kind) ? spareButtons(done.spare) : ''}</div>`;
    const { move, kind } = session.current, past = historyOf(move, journal).filter(item => item.id !== session.entry && item.kind === kind).at(-1), line = find('.before');
    line.hidden = !past || session.current.part || isForm(infoOf(session.current));
    line.textContent = line.hidden ? '' : `Buổi trước: ${setsText(past.sets, kind, infoOf(session.current))}`;
  }

  /** Hiện chữ theo pha hiện tại. */
  function show() {
    const { phase, current, index, sets, left } = session, info = infoOf(current), next = sets[index + 1];
    find('h1').textContent = info.name;
    find('.where').textContent = label(current);
    find('.phase').textContent = current.part && phase === 'rest' && sets[index - 1]?.part ? (current.turn ? 'Đổi bên' : 'Đổi động tác') : PHASES[phase];
    const part = PARTS[current.part], skip = find('.skip-part');
    skip.hidden = !part;
    skip.textContent = part?.skip ?? '';
    find('.go').textContent = phase === 'work' ? (left === null ? 'Xong hiệp này' : 'Xong sớm') : current.part ? 'Làm luôn' : 'Tập luôn';
    find('.more').hidden = phase !== 'rest';
    find('.upcoming').textContent = phase !== 'work' ? `Tiếp theo: ${taskOf(index)}` : next ? `Sau đó: ${current.part && next.part ? '' : current.rest ? `nghỉ ${clock(current.rest)}${current.rest < 60 ? ' giây' : ''}, rồi ` : ''}${taskOf(index + 1)}` : 'Đây là hiệp cuối.';
    find('.bar').setAttribute('aria-valuemax', sets.length);
    find('.bar').setAttribute('aria-valuenow', index);
    find('.bar i').style.width = `${100 * index / sets.length}%`;
    const worries = worriesOf(info), warning = find('.worries');
    warning.hidden = !worries.length;
    warning.textContent = worries.length ? `Hồ sơ của bạn có ghi: ${worries.join(', ')}. Làm chậm và dừng ngay khi thấy đau.` : '';
    Object.assign(find('.details a'), { href: `#${current.move}`, textContent: `Xem kỹ ${info.name}` });
    find('[data-control=muscles]').hidden = !info.muscles;
    find('[data-control=clothes]').hidden = !hasClothes(info);
    showLayer();
    showCount();
    showPlay();
    showDone();
  }

  /** Lớp da hay lớp cơ, có tô nhóm cơ không. */
  function showLayer() {
    const info = infoOf(session.current), layer = layerFor(info);
    press('layer', layer === 'skin');
    press('muscles', layer !== 'skin' && prefs.muscles);
    press('clothes', layer === 'skin' && isDressed(info));
    if (!loading) stage?.showBody(layer, prefs.muscles, isDressed(info));
  }

  /** Người mẫu đứng chờ ở thế đầu (thức dưỡng sinh) hoặc làm mẫu trước (calisthenics). */
  function direct() {
    if (!stage || shown?.id !== session.current.move || loading) return;
    const waits = isForm(infoOf(session.current)) && session.phase !== 'work';
    stage.chained = isGuided() && turns >= session.current.amount - 1;
    stage.playing = !session.paused && !waits;
  }

  /** Cho người mẫu làm từ đầu. Giãn cơ thì vào thế của bên đang tập rồi giữ. */
  function restart() {
    const { part, turn } = session.current;
    kept = part === 'stretch' ? turn : null;
    step = -1;
    if (kept === null) stage?.setStep(-1); else stage?.keep(turn);
    showStep(0);
  }

  /** Đưa động tác của hiệp hiện tại lên sân khấu. */
  async function load() {
    const id = session.current.move;
    turns = 0;
    if (loading === id) return; // tải xong sẽ tự theo pha lúc đó
    if (shown?.id === id && !loading) {
      // Giãn cơ: người mẫu đã vào thế từ lúc đổi động tác, tới giờ giữ thì đứng yên đó
      if (session.current.part !== 'stretch' || kept !== session.current.turn) restart();
      direct();
      return;
    }
    loading = id;
    // Thức sau liền ngay thức trước trong bài thì nối cảnh, không ngắt hình
    const continues = Boolean(stage?.finished) && session.phase === 'work';
    host.style.backgroundImage = `url("${new URL(picture.cover(id), document.baseURI).href}")`;
    if (!continues) host.classList.remove('ready');
    try {
      const move = await loadMove(id);
      if (loading !== id || !open) return;
      shown = move;
      step = -1;
      showStep(0);
      const ready = getStage();
      if (!ready) throw new Error('Máy không chạy được WebGL');
      if (!stage) {
        ready.mount(host);
        stage = ready;
        stage.onStep = showStep;
        stage.onLoop = () => { turns++; direct(); showCount(); };
        stage.onEnd = () => { if (isGuided()) advance(); };
      }
      if (!await stage.open(move, continues) || loading !== id || !open) return;
      note.hidden = true;
      host.classList.add('ready');
      host.style.backgroundImage = '';
      loading = '';
      if (session.current.part === 'stretch') restart();
      showLayer();
      direct();
      const next = session.sets.slice(session.index + 1).find(set => set.move !== id);
      if (next) { stage.prepare(next.move); loadMove(next.move).catch(() => {}); }
    } catch (error) {
      console.error(error);
      if (loading !== id || !open) return;
      loading = '';
      note.hidden = false;
      note.textContent = navigator.onLine ? 'Không mở được hình 3D trên máy này. Bạn vẫn tập theo được.' : 'Chưa tải được hình vì đang mất mạng. Bạn vẫn tập theo được.';
    }
  }

  /** Ghi vào nhật ký sau từng hiệp, nên thoát giữa chừng vẫn còn phần đã tập. */
  function store() {
    if (session.done) saved = saveRecord(recordOf(session, { id: workout.id, name: titleOf(workout) }));
    keepSession(workout.id, session);
  }

  /** Số đã làm khi bấm xong trước lúc hết giờ hoặc hết lượt. */
  function doneEarly() {
    if (session.phase !== 'work') return {};
    if (session.left !== null) return { amount: Math.max(1, Math.round(session.current.amount - session.left)) };
    return isGuided() && stage ? { amount: Math.max(1, turns) } : {};
  }

  /** Sau mỗi lần đổi pha. */
  function changed() {
    beeped = 0;
    store();
    const { phase } = session;
    if (phase === 'done') { finish(); return; }
    const task = taskOf(session.index), { part = '' } = session.current, opening = part !== partBefore ? (PARTS[part]?.opening ?? 'Khởi động xong. Vào bài.') : '';
    partBefore = part;
    if (opening) say(`${opening} Chuẩn bị: ${task}.`);
    else if (part && phase === 'rest') say(`Tiếp theo: ${task}.`);
    else if (phase === 'ready') say(`Chuẩn bị. ${task}.`);
    else if (phase === 'rest') say(`Nghỉ ${session.left} giây. Tiếp theo: ${task}.`);
    else if (before === 'work') say(task);
    before = phase;
    show();
    load();
  }

  function advance(done) {
    session.next(done);
    buzz();
    if (prefs.sound && session.phase !== 'done') beep(true);
    changed();
  }

  function finish() {
    const mine = findWorkout(workout.id);
    if (session.done && mine) saveWorkout({ ...mine, last: today() });
    say('Xong bài tập.');
    leave();
    const record = findRecord(session.entry), editor = record && recordEditor(record, moves, true);
    root.innerHTML = finishedPage(workout, session, editor, saved);
    editor?.ready(root);
    scrollTo(0, 0);
  }

  const timer = setInterval(() => {
    const now = performance.now(), passed = (now - last) / 1000;
    last = now;
    if (session.tick(passed)) {
      buzz();
      if (prefs.sound && session.phase !== 'done') beep(true);
      changed();
      return;
    }
    const left = Math.ceil(session.left ?? Infinity);
    if (!session.paused && left <= WARN && left > 0 && left !== beeped) {
      beeped = left;
      if (prefs.sound) beep();
    }
    showCount();
  }, TICK);

  const actions = {
    play() {
      session.paused = !session.paused;
      if (session.paused) stopSpeaking();
      direct();
      showPlay();
    },
    previous() { session.jump(-1); changed(); },
    skip() { session.jump(1); changed(); },
    view() {
      view = (view + 1) % VIEWS.length;
      stage?.setView(VIEWS[view]);
    },
    layer() { setPref('layer', layerFor(infoOf(session.current)) === 'skin' ? 'muscles' : 'skin'); showLayer(); },
    clothes() { toggleClothes(infoOf(session.current)); showLayer(); },
    muscles() { // lớp da không tô màu, nên bấm nút này thì chuyển sang lớp cơ
      if (layerFor(infoOf(session.current)) === 'skin') { setPref('layer', 'muscles'); setPref('muscles', true); } else setPref('muscles', !prefs.muscles);
      showLayer();
    },
    sound() {
      setPref('sound', !prefs.sound);
      press('sound', prefs.sound);
      if (!prefs.sound) stopSpeaking();
    },
  };

  root.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (button?.dataset.control) actions[button.dataset.control]();
    else if (button?.matches('.go')) { const done = doneEarly(); session.paused = false; advance(done); }
    else if (button?.matches('.skip-part')) { session.paused = false; session.skipPart(); changed(); }
    else if (button?.matches('.more')) { session.extend(MORE); showCount(); }
    else if (button?.matches('.restart')) {
      dropSession();
      Object.assign(session, new Session(session.sets, { lastKg }));
      find('.resumed').remove();
      changed();
    }
  });

  bindSetEditors(root, (row, change) => {
    if (!open) return; // đã xong bài, phần sửa ở trang tổng kết tự lo
    Object.assign(session.log[row.dataset.set], change);
    store();
  });

  function leave() {
    if (!open) return;
    open = false;
    store();
    clearInterval(timer);
    release();
    stopSpeaking();
    if (!stage) return;
    stage.unmount();
    stage.onStep = stage.onLoop = stage.onEnd = () => {};
    stage.chained = false;
    stage.clear();
  }

  press('sound', prefs.sound);
  changed();
  return { leave };
}
