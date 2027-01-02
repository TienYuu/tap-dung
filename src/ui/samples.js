import { EQUIPMENT, indexMoves, LEVELS, loadCatalog, nameOf } from '../core/catalog.js';
import { loadMuscles, picture } from '../core/data.js';
import { worriesOf } from '../core/profile.js';
import { demandsOf, findSample, loadSamples, muscleSets, workoutOf } from '../core/samples.js';
import { amountText, createWorkout, groupsOf, isShort, saveWorkout } from '../core/workouts.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { nav } from './nav.js';
import { planRow, summary } from './workouts.js';
import { bindWrap, wrapView } from './wrap.js';

const SOURCES = [
  ['Khuyến nghị tập sức mạnh năm 2026 của ACSM', 'https://acsm.org/resistance-training-guidelines-update-2026/'],
  ['Tổng hợp 19 nghiên cứu về tập ghép cặp (2025)', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12011898/'],
  ['Recommended Routine của cộng đồng Bodyweight Fitness', 'https://redditbwf.github.io/wiki/recommended_routine.html'],
  ['Bài xoay vòng 7 phút, 12 trạm (Topend Sports)', 'https://www.topendsports.com/fitness/programs/7min-workout.htm'],
  ['Vận động cho người từ 65 tuổi (NHS)', 'https://www.nhs.uk/live-well/exercise/physical-activity-guidelines-older-adults/'],
  ['Bài tập rings cho người mới (REP Fitness)', 'https://repfitness.com/blogs/training/gymnastics-rings-workout'],
  ['Sáu phần của Animal Flow', 'https://animalflow.com/flowist_post/understanding-the-6-components-of-animal-flow/'],
  ['Tổng hợp 11 thử nghiệm về các buổi tập từ 5 phút trở xuống (2025)', 'https://bmjgroup.com/exercise-snacks-may-boost-cardiorespiratory-fitness-of-physically-inactive-adults/'],
];
const picked = { kind: '' }; // giữ để quay lại từ một bài thì vẫn ở loại đang xem

/** "Mức vừa. Cần xà đơn, tạ tay, ghế chắc" */
function demandText(workout, moves) {
  const { level, equipment, needs } = demandsOf(workout, moves);
  const things = [...EQUIPMENT.filter(item => item.id !== 'tay-khong' && equipment.has(item.id)).map(item => item.name.toLowerCase()), ...needs];
  return `Mức ${nameOf(LEVELS, level).toLowerCase()}. ${things.length ? `Cần ${things.join(', ')}` : 'Không cần dụng cụ'}`;
}

/** Danh sách bài mẫu, trang xem trước khi có mã bài, hoặc danh sách của một loại khi có mã loại (mã nhóm cơ). */
export async function samplesPage(id) {
  const [catalog, samples, { groups }] = await Promise.all([loadCatalog(), loadSamples(), loadMuscles()]);
  const moves = indexMoves(catalog);
  if (!id) return listPage(samples.kinds, groups, moves);
  if (samples.kinds.some(kind => kind.id === id)) { picked.kind = id; return listPage(samples.kinds, groups, moves); }
  const sample = findSample(samples, id);
  if (!sample) return { title: 'Bài mẫu', html: '<div class="about"><h1>Không tìm thấy bài mẫu này</h1><p><a href="#bai-mau">Về danh sách bài mẫu</a></p></div>' };
  return previewPage(sample, groups, moves);
}

function listPage(kinds, groups, moves) {
  const regions = kinds.filter(kind => kind.name && !kind.way), ways = kinds.filter(kind => kind.way), muscles = kinds.filter(kind => !kind.name);
  const nameOfKind = kind => kind.name ?? nameOf(groups, kind.id);
  const current = () => kinds.find(kind => kind.id === picked.kind) ?? kinds[0];
  const results = () => {
    const kind = current();
    return `<h2>${esc(nameOfKind(kind))}</h2>${kind.note ? `<p>${esc(kind.note)}</p>` : ''}<ul class="plans">${kind.samples.map(sample => {
      const workout = workoutOf(sample, moves);
      return planRow(workout, moves, { href: `#bai-mau/${sample.id}`, hint: 'Xem', note: demandText(workout, moves) });
    }).join('')}</ul>`;
  };
  const chips = (label, list) => `<div class="chips" role="group" aria-label="${label}"><p>${label}</p>${list.map(kind => `<button type="button" data-kind="${kind.id}" aria-pressed="${kind === current()}">${kind.name}</button>`).join('')}</div>`;
  return {
    title: 'Bài mẫu',
    html: `<div class="home samples"><header class="compose-head"><a class="back" href="#bai-tap" aria-label="Về bài của tôi">${icons.back}</a><h1>Bài mẫu</h1></header>
      <div class="filters">${chips('Phần thân', regions)}${chips('Cách tập', ways)}
        <label class="field">Hoặc theo nhóm cơ<select name="kind"><option value="">Chọn nhóm cơ</option>${muscles.map(kind => `<option value="${kind.id}"${kind === current() ? ' selected' : ''}>${esc(nameOfKind(kind))}</option>`).join('')}</select></label></div>
      <section class="group" aria-live="polite">${results()}</section>
      <section class="basis"><p>Mỗi nhóm cơ nên tập ít nhất 2 buổi một tuần, tổng cộng khoảng 10 hiệp. Tập xong một nhóm cơ thì để nhóm đó nghỉ ít nhất một ngày. App tự soạn các bài này dựa trên các nguồn sau (tiếng Anh):</p><ul>${SOURCES.map(([name, url]) => `<li><a href="${url}" target="_blank" rel="noopener">${name}</a></li>`).join('')}</ul></section></div>${nav('workouts')}`,
    ready(root) {
      const select = root.querySelector('select');
      const show = id => {
        picked.kind = id;
        for (const chip of root.querySelectorAll('[data-kind]')) chip.setAttribute('aria-pressed', chip.dataset.kind === current().id);
        if (current().name) select.value = '';
        root.querySelector('.group').innerHTML = results();
      };
      select.addEventListener('change', () => show(select.value));
      root.querySelector('.filters').addEventListener('click', event => {
        const chip = event.target.closest('[data-kind]');
        if (chip) show(chip.dataset.kind);
      });
    },
  };
}

function previewPage(sample, groups, moves) {
  const workout = workoutOf(sample, moves);
  const names = (role, withSets) => muscleSets(workout, moves, role).filter(([muscle]) => withSets || !muscleSets(workout, moves, 'main').some(([main]) => main === muscle))
    .map(([muscle, sets]) => `${nameOf(groups, muscle).toLowerCase()}${withSets ? ` ${sets} hiệp` : ''}`).join(', ');
  const support = names('support', false);
  const row = item => {
    const move = moves.get(item.move), worries = worriesOf(move);
    return `<li><a href="#${item.move}"><img src="${picture.cover(item.move)}" alt="" width="480" height="560"><span><b>${esc(move.name)}</b>${item.sets > 1 ? `${item.sets} hiệp, mỗi hiệp ` : ''}${amountText(item, move)}. Nghỉ ${item.rest} giây${worries.length ? `<span class="card-warn">Cẩn thận: ${worries.join(', ')}</span>` : ''}</span></a></li>`;
  };
  return {
    title: sample.name,
    html: `<div class="compose"><header class="compose-head"><a class="back" href="#bai-mau" aria-label="Về danh sách bài mẫu">${icons.back}</a><h1>${esc(sample.name)}</h1></header>
      <p>${esc(sample.about)}</p>
      <p class="sum">${summary(workout, moves)}. ${demandText(workout, moves)}.${workout.rounds > 1 ? ` Lặp cả bài ${workout.rounds} vòng, nghỉ ${workout.roundRest} giây giữa các vòng.` : ''}</p>
      <div class="compose-end"><a class="chain" href="#tap/${sample.id}">${icons.play}<span>Tập ngay</span></a><button type="button" class="chain plain keep">${icons.plus}<span>Lưu về để sửa</span></button></div>
      <p class="save-note" role="status"></p>
      ${isShort(workout, moves) ? '<p class="fine">Bài ngắn nên app không ghép khởi động và giãn cơ. Động tác đầu làm chậm cho nóng người.</p>' : ''}<section class="wrap">${wrapView(workout, moves)}</section>
      <ol class="sample-items">${groupsOf(workout.items).map(group => (group.length < 2 ? row(workout.items[group[0]]) : `<li class="joined"><p>${group.length === 2 ? 'Ghép cặp' : `Cụm ${group.length} động tác`}: xen kẽ từng hiệp</p><ol>${group.map(place => row(workout.items[place])).join('')}</ol></li>`)).join('')}</ol>
      <p class="legend"><b class="main">Cơ chính:</b> ${names('main', true)}.${support ? ` <b class="support">Cơ phụ:</b> ${support}.` : ''}</p>
      <p class="caution">Số lần ghi ở đây là mức bắt đầu. Khi hiệp cuối vẫn còn dư sức thì tăng dần, theo mục Luyện tập của từng động tác.</p></div>`,
    ready(root) {
      const wrap = root.querySelector('.wrap');
      bindWrap(wrap, () => { wrap.innerHTML = wrapView(workout, moves); });
      root.querySelector('.keep').addEventListener('click', () => {
        const { id: _, ...rest } = workout, copy = { ...createWorkout(), ...rest };
        if (saveWorkout(copy)) location.hash = `#bai-tap/${copy.id}`;
        else root.querySelector('.save-note').textContent = 'Máy không cho lưu. Hãy tắt chế độ ẩn danh rồi thử lại.';
      });
    },
  };
}
