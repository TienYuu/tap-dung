import { indexMoves, loadCatalog } from '../core/catalog.js';
import { picture } from '../core/data.js';
import { unfinished } from '../core/session.js';
import { secondsOf, setsOf, titleOf, withKnownMoves, workouts } from '../core/workouts.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { nav } from './nav.js';

const THUMBS = 5;

/** "6 động tác, 18 hiệp, khoảng 32 phút" */
export function summary(workout, moves) {
  if (!workout.items.length) return 'Chưa có động tác nào';
  return `${workout.items.length} động tác, ${setsOf(workout).length} hiệp, khoảng ${Math.max(1, Math.round(secondsOf(workout, moves) / 60))} phút`;
}

function row(workout, moves) {
  const more = workout.items.length - THUMBS, title = esc(titleOf(workout));
  const last = workout.last ? `<span>Tập lần cuối ${workout.last.split('-').reverse().map(Number).join('/')}</span>` : '';
  const start = workout.items.length ? `<a class="start" href="#tap/${workout.id}" aria-label="${unfinished(workout.id, setsOf(workout).length) ? 'Tập tiếp' : 'Tập'} ${title}">${icons.play}<span>${unfinished(workout.id, setsOf(workout).length) ? 'Tập tiếp' : 'Tập'}</span></a>` : '';
  return `<li class="plan"><a class="plan-open" href="#bai-tap/${workout.id}" aria-label="Sửa ${title}"><h2>${title}</h2><p>${summary(workout, moves)}</p>${last}
    <span class="thumbs">${workout.items.slice(0, THUMBS).map(item => `<img src="${picture.cover(item.move)}" alt="" width="480" height="560" loading="lazy">`).join('')}${more > 0 ? `<b>+${more}</b>` : ''}</span></a>${start}</li>`;
}

export async function workoutsPage() {
  const moves = indexMoves(await loadCatalog());
  const list = workouts.map(workout => withKnownMoves(workout, moves));
  const intro = list.length ? '<p class="fine">Bấm vào tên để sửa. Bài tập chỉ lưu trên máy này, tải file sao lưu ở mục Sức khoẻ.</p>'
    : '<p>Chọn động tác bạn muốn, đặt số hiệp và thời gian nghỉ. Khi tập, người mẫu làm cùng bạn, app đếm giờ và báo khi sang động tác kế.</p>';
  return {
    title: 'Bài của tôi',
    html: `<div class="home"><header class="home-head"><h1>Bài của tôi</h1></header>
      <div class="plans-intro">${intro}<a class="chain" href="#bai-tap/moi">${icons.plus}<span>Soạn bài mới</span></a></div>
      <ul class="plans">${list.map(workout => row(workout, moves)).join('')}</ul></div>${nav('workouts')}`,
  };
}
