import { GOALS } from '../core/body.js';
import { EQUIPMENT, LEVELS, nameOf } from '../core/catalog.js';
import { loadMuscles } from '../core/data.js';
import { DAY_NAMES, dayMonth, today, weekdayOf, weekOf } from '../core/dates.js';
import { recordsOn } from '../core/journal.js';
import { findPlan, loadPlans } from '../core/plans.js';
import { profile, saveProfile } from '../core/profile.js';
import { COUNTS, countFor, dayPlans, gentleFlows, hasPull, hasSchedule, MOST_A_DAY, nextDay, saveSchedule, schedule, suggestWeek } from '../core/schedule.js';
import { titleOf, workouts } from '../core/workouts.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { nav, planNav } from './nav.js';
import { bindReminder, reminderView } from './reminder.js';
import { planRow, summary } from './workouts.js';

const NOT_SAVED = 'Máy không cho lưu lịch. Hãy tắt chế độ ẩn danh rồi thử lại.';

/** Bài hôm nay, hoặc buổi kế tiếp nếu hôm nay nghỉ. plans: từ loadPlans(). Dùng ở trang đầu và trang lịch. */
export function todayCard(plans) {
  if (!hasSchedule()) return `<section class="today"><p>Chưa có lịch tập.</p><a class="chain" href="#lich">${icons.calendar}<span>Xếp lịch tập tuần</span></a></section>`;
  const now = today(), weekday = weekdayOf(now), planOf = id => findPlan(id, plans), list = dayPlans(weekday, planOf, recordsOn(now));
  const title = `<h2>Hôm nay, ${DAY_NAMES[weekday]}</h2>`;
  if (list.length) return `<section class="today">${title}<ul class="plans">${list.map(({ plan, record }) => planRow(plan.workout, plans.moves, { href: plan.home, hint: 'Xem', record })).join('')}</ul></section>`;
  const by = nextDay(weekday, planOf);
  const next = by && schedule.days[(weekday + by) % 7].map(planOf).filter(Boolean).map(({ workout }) => titleOf(workout)).join(', ');
  return `<section class="today">${title}<p>Ngày nghỉ.${by ? ` Buổi kế tiếp: ${DAY_NAMES[(weekday + by) % 7]}, ${esc(next)}.` : ''}</p><p><a href="#bai-mau/duoi-5-phut">Xem bài dưới 5 phút để vận động nhẹ</a></p></section>`;
}

/** Lịch một tuần, hoặc trang xếp lịch khi chưa có lịch hay khi bấm Xếp lại. */
export async function schedulePage(action) {
  const [plans, { groups }] = await Promise.all([loadPlans(), loadMuscles()]);
  return action === 'xep' || !hasSchedule() ? setupPage(plans) : weekPage(plans, groups);
}

function weekPage(plans, groups) {
  const planOf = id => findPlan(id, plans), dates = weekOf(today());
  const row = (date, day) => {
    const records = recordsOn(date), list = dayPlans(day, planOf, records), others = records.filter(record => !list.some(({ id }) => id === record.workout));
    const line = (name, isDone) => `<span class="${isDone ? 'done-plan' : ''}">${isDone ? icons.check : ''}${esc(name)}${isDone ? '<i>, đã tập</i>' : ''}</span>`;
    return `<li><button type="button" data-day="${day}"${date === today() ? ' aria-current="date"' : ''}><b>${DAY_NAMES[day]}<small>${dayMonth(date)}</small></b>
      <span>${list.map(({ plan, record }) => line(titleOf(plan.workout), record)).join('')}${others.map(record => line(titleOf(record), true)).join('')}${list.length || others.length ? '' : '<span class="rest">Nghỉ</span>'}</span><em>Đổi</em></button></li>`;
  };
  const planned = () => dates.flatMap((date, day) => dayPlans(day, planOf, recordsOn(date)));
  const content = () => `${todayCard(plans)}<section class="group"><h2>Tuần này</h2><p>Đã tập ${planned().filter(item => item.record).length} trên ${planned().length} buổi. Bấm vào một ngày để đổi bài.</p><ul class="week">${dates.map(row).join('')}</ul></section>`;
  const choices = [
    ['Bài của tôi', workouts.map(({ id }) => planOf(id)).filter(Boolean).map(plan => plan.workout)],
    ['Dưỡng sinh và võ thuật', plans.forms],
    ...plans.samples.kinds.map(kind => [kind.name ?? nameOf(groups, kind.id), kind.samples.map(({ id }) => planOf(id).workout)]),
  ].filter(([, list]) => list.length);
  const picker = day => choices.map(([name, list]) => `<details${list.some(({ id }) => schedule.days[day].includes(id)) || name === choices[0][0] ? ' open' : ''}><summary>${esc(name)}</summary>${list.map(workout => `<button type="button" data-plan="${workout.id}" aria-pressed="${schedule.days[day].includes(workout.id)}"><span><b>${esc(titleOf(workout))}</b>${summary(workout, plans.moves)}</span><i>${icons.check}</i></button>`).join('')}</details>`).join('');
  return {
    title: 'Lịch tập',
    html: `<div class="home"><header class="home-head"><h1>Lịch tập</h1></header>${planNav('week')}<div class="content">${content()}</div>
      <a class="chain plain" href="#lich/xep">${icons.calendar}<span>Xếp lại theo mục tiêu</span></a>${reminderView()}</div>
      <dialog class="picker plan-picker" aria-label="Chọn bài cho ngày này"><header><h2></h2><button type="button" class="done">Xong</button></header><div class="picker-body"><p class="note" role="status"></p><div class="choices"></div></div></dialog>${nav('plan')}`,
    ready(root) {
      const find = selector => root.querySelector(selector), dialog = find('dialog');
      let day = 0;
      bindReminder(root, weekday => schedule.days[weekday].map(planOf).filter(Boolean).map(plan => plan.workout), plans.moves);
      const refresh = () => { find('.content').innerHTML = content(); };
      const note = text => { find('.note').textContent = text || `Chọn tối đa ${MOST_A_DAY} bài. Không chọn bài nào thì là ngày nghỉ.`; };
      root.addEventListener('click', event => {
        const button = event.target.closest('button');
        if (button?.dataset.day) {
          day = Number(button.dataset.day);
          find('dialog h2').textContent = DAY_NAMES[day];
          find('.choices').innerHTML = picker(day);
          note();
          dialog.showModal();
          find('.picker-body').scrollTop = 0;
        } else if (button?.matches('.done')) dialog.close();
        else if (button?.dataset.plan) {
          const { plan } = button.dataset, chosen = schedule.days[day].filter(planOf), isIn = chosen.includes(plan);
          if (!isIn && chosen.length >= MOST_A_DAY) { note(`Mỗi ngày tối đa ${MOST_A_DAY} bài. Bỏ bớt một bài trước.`); return; }
          const next = isIn ? chosen.filter(id => id !== plan) : [...chosen, plan];
          note(saveSchedule({ days: schedule.days.map((list, i) => (i === day ? next : list)) }) ? '' : NOT_SAVED);
          button.setAttribute('aria-pressed', !isIn);
        }
      });
      dialog.addEventListener('close', () => {
        if (!hasSchedule()) { dispatchEvent(new HashChangeEvent('hashchange')); return; } // bỏ hết bài thì về trang xếp lịch
        refresh();
        find(`[data-day="${day}"]`).focus({ preventScroll: true });
      });
      return watchDay(refresh);
    },
  };
}

/** App mở qua đêm thì vẽ lại khi người dùng quay lại vào ngày khác. */
export function watchDay(refresh) {
  let shown = today();
  const check = () => {
    if (document.hidden || today() === shown) return;
    shown = today();
    refresh();
  };
  document.addEventListener('visibilitychange', check);
  return { leave: () => document.removeEventListener('visibilitychange', check) };
}

const choice = (type, name, value, label, on) => `<label><input type="${type}" name="${name}" value="${value}"${on ? ' checked' : ''}><span>${label}</span></label>`;
const options = (list, chosen) => list.map(({ id, name }) => `<option value="${id}"${id === chosen ? ' selected' : ''}>${esc(name)}</option>`).join('');

function setupPage(plans) {
  const setup = schedule.setup ?? { count: countFor(profile), level: 1, equipment: [], gentle: plans.forms[0].id };
  const planOf = id => findPlan(id, plans), again = hasSchedule();
  const week = () => suggestWeek(setup, profile, plans);
  const preview = () => {
    const days = week(), lacks = !days.flat().some(id => hasPull(planOf(id).workout, plans.moves));
    return `<ul class="week">${days.map((list, day) => `<li><div><b>${DAY_NAMES[day]}</b><span>${list.map(id => planOf(id).workout).map(workout => `<span>${esc(titleOf(workout))}<small>${summary(workout, plans.moves)}</small></span>`).join('') || '<span class="rest">Nghỉ</span>'}</span></div></li>`).join('')}</ul>
      ${lacks ? '<p class="fine">Lịch này chưa có động tác kéo nên lưng xô tập được ít. Có tạ tay hoặc xà đơn thì app sẽ thêm vào.</p>' : ''}`;
  };
  return {
    title: 'Xếp lịch tập',
    html: `<div class="home setup">${again ? `<header class="compose-head"><a class="back" href="#lich" aria-label="Về lịch tập">${icons.back}</a><h1>Xếp lại lịch</h1></header>` : `<header class="home-head"><h1>Lịch tập</h1></header>${planNav('week')}`}
      <div class="health-grid"><div class="fields">
        <label class="field wide"><span>Mục tiêu, cũng là mục tiêu trong hồ sơ</span><select name="goal">${options(GOALS, profile.goal)}</select></label>
        <fieldset class="field wide"><legend>Số buổi tập mỗi tuần</legend><div class="checks">${COUNTS.map(count => choice('radio', 'count', count, count, count === setup.count)).join('')}</div></fieldset>
        <fieldset class="field wide"><legend>Dụng cụ bạn có</legend><div class="checks">${EQUIPMENT.filter(({ id }) => id !== 'tay-khong').map(({ id, name }) => choice('checkbox', 'equipment', id, name, setup.equipment.includes(id))).join('')}</div></fieldset>
        <fieldset class="field wide"><legend>Mức khó nhất</legend><div class="checks">${LEVELS.map(({ id, name }) => choice('radio', 'level', id, name, id === setup.level)).join('')}</div></fieldset>
        <label class="field wide"><span>Những ngày còn lại</span><select name="gentle">${options([{ id: '', name: 'Nghỉ hẳn' }], setup.gentle)}<optgroup label="Dưỡng sinh và võ thuật">${options(plans.forms, setup.gentle)}</optgroup><optgroup label="Animal Flow mức dễ">${options(gentleFlows(plans), setup.gentle)}</optgroup></select></label>
      </div>
      <section class="group" aria-live="polite"><h2>Lịch gợi ý</h2><div class="preview">${preview()}</div></section></div>
      <button type="button" class="chain use">${icons.check}<span>Dùng lịch này</span></button>${again ? '<p class="fine">Lịch này sẽ thay lịch đang dùng. Nhật ký vẫn giữ nguyên.</p>' : ''}
      <p class="save-note" role="status"></p>
      <section class="basis"><p>Bài được chọn theo dụng cụ, mức khó, chỗ cần giữ gìn và ${profile.minutes || 30} phút tập mỗi ngày trong <a href="#suc-khoe">hồ sơ</a>. App xếp để mỗi nhóm cơ lớn được tập khoảng 2 buổi một tuần theo <a href="https://acsm.org/resistance-training-guidelines-update-2026/" target="_blank" rel="noopener">khuyến nghị năm 2026 của ACSM (tiếng Anh)</a>, và nghỉ ít nhất một ngày giữa hai buổi. Lịch chưa có huấn luyện viên duyệt.</p></section></div>${nav('plan')}`,
    ready(root) {
      const find = selector => root.querySelector(selector);
      root.addEventListener('change', ({ target: { name, value } }) => {
        if (name === 'goal') {
          saveProfile({ goal: value });
          setup.count = countFor(profile);
          find(`[name=count][value="${setup.count}"]`).checked = true;
        } else if (name === 'equipment') setup.equipment = [...root.querySelectorAll('[name=equipment]:checked')].map(box => box.value);
        else if (name === 'gentle') setup.gentle = value;
        else setup[name] = Number(value);
        find('.preview').innerHTML = preview();
      });
      find('.use').addEventListener('click', () => {
        if (!saveSchedule({ days: week(), setup })) { find('.save-note').textContent = NOT_SAVED; return; }
        if (location.hash === '#lich') dispatchEvent(new HashChangeEvent('hashchange'));
        else location.replace('#lich');
      });
    },
  };
}
