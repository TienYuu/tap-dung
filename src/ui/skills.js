import { indexMoves, loadCatalog } from '../core/catalog.js';
import { picture } from '../core/data.js';
import { journal } from '../core/journal.js';
import { worriesOf } from '../core/profile.js';
import { loadSkills, skillState, stepItems } from '../core/skills.js';
import { createWorkout, saveWorkout, unitOf } from '../core/workouts.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { nav } from './nav.js';

const bar = (part, whole) => `<span class="volume-bar${part >= whole ? ' enough' : ''}"><i style="width:${Math.round(100 * Math.min(1, part / whole))}%"></i></span>`;
const goalText = ({ goal }, move) => `${goal} ${unitOf(move, move.plan.kind)}${move.plan.kind === 'reps' && move.plan.each ? ` ${move.plan.each}` : ''}`;

/** Danh sách lộ trình, hoặc một lộ trình khi có mã. */
export async function skillsPage(id) {
  const [catalog, { skills }] = await Promise.all([loadCatalog(), loadSkills()]), moves = indexMoves(catalog);
  if (!id) return listPage(skills, moves);
  const skill = skills.find(item => item.id === id);
  if (!skill) return { title: 'Lộ trình kỹ năng', html: '<div class="about"><h1>Không tìm thấy lộ trình này</h1><p><a href="#ky-nang">Về danh sách lộ trình</a></p></div>' };
  return skillPage(skill, moves);
}

function listPage(skills, moves) {
  const row = skill => {
    const { steps, at } = skillState(skill, moves, journal);
    const now = at === steps.length ? '<span class="card-up">Đã đi hết lộ trình</span>' : `Bậc ${at + 1} trên ${steps.length}: ${esc(moves.get(steps[at].move).name)}`;
    return `<li><a href="#ky-nang/${skill.id}"><img src="${picture.cover(skill.cover)}" alt="" width="480" height="560" loading="lazy"><span><b>${esc(skill.name)}</b>${now}${bar(at, steps.length)}</span></a></li>`;
  };
  return {
    title: 'Lộ trình kỹ năng',
    html: `<div class="home skills"><header class="compose-head"><a class="back" href="#" aria-label="Về danh sách động tác">${icons.back}</a><h1>Lộ trình kỹ năng</h1></header>
      <p class="lead">Chọn một kỹ năng muốn đạt. Mỗi lộ trình đi từ bậc dễ tới bậc khó, app xem nhật ký để biết bạn đang ở bậc nào.</p>
      <ol class="sample-items">${skills.map(row).join('')}</ol></div>${nav('moves')}`,
  };
}

function skillPage(skill, moves) {
  const { steps, at } = skillState(skill, moves, journal), isDone = at === steps.length;
  const row = (step, i) => {
    const move = moves.get(step.move), worries = worriesOf(move), isNow = i === at;
    const best = step.best ? `Tốt nhất của bạn: ${step.best} ${unitOf(move, move.plan.kind)}.` : step.passed ? 'Đã qua, vì bạn làm được bậc khó hơn.' : 'Chưa có trong nhật ký.';
    return `<li${isNow ? ' aria-current="step"' : ''}><a href="#${move.id}"><img src="${picture.cover(move.id)}" alt="" width="480" height="560" loading="lazy"><span><b>${step.passed ? icons.check : `${i + 1}. `}${esc(move.name)}</b>${isNow ? '<em>Bậc đang tập</em>' : ''}Mốc để qua bậc: ${goalText(step, move)} trong một hiệp. ${best}${isNow ? bar(step.best, step.goal) : ''}${worries.length ? `<span class="card-warn">Cẩn thận: ${worries.join(', ')}</span>` : ''}</span></a></li>`;
  };
  return {
    title: skill.name,
    html: `<div class="compose skill"><header class="compose-head"><a class="back" href="#ky-nang" aria-label="Về danh sách lộ trình">${icons.back}</a><h1>${esc(skill.name)}</h1></header>
      <p>${esc(skill.about)}</p>
      <p class="sum">${isDone ? 'Bạn đã đạt mốc của mọi bậc.' : `Đang ở bậc ${at + 1} trên ${steps.length}.`}</p>
      ${isDone ? '' : `<div class="compose-end"><button type="button" class="chain keep">${icons.plus}<span>Tạo bài tập cho bậc này</span></button></div><p class="save-note" role="status"></p>`}
      <ol class="sample-items steps">${steps.map(row).join('')}</ol>
      <p class="caution">${esc(skill.note)}</p>
      <section class="basis"><p>Thứ tự các bậc lấy từ các nguồn dưới đây. Mốc để qua bậc do app chọn dựa trên các nguồn đó, chưa có huấn luyện viên xem lại, nên thấy chưa chắc thì cứ ở lại thêm vài buổi.</p><ul>${skill.sources.map(({ name, url }) => `<li><a href="${url}" rel="noopener">${esc(name)}</a></li>`).join('')}</ul></section></div>`,
    ready(root) {
      root.querySelector('.keep')?.addEventListener('click', () => {
        const workout = { ...createWorkout(), name: `${skill.name}, bậc ${at + 1}`, items: stepItems(skill, at, moves) };
        if (saveWorkout(workout)) location.hash = `#bai-tap/${workout.id}`;
        else root.querySelector('.save-note').textContent = 'Máy không cho lưu. Hãy tắt chế độ ẩn danh rồi thử lại.';
      });
    },
  };
}
