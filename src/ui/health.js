import {
  ACTIVITY, ageFrom, bmi, BMI_LEVELS, bmiLevel, dailyEnergy, GOALS, healthyWeight, SEASONS, seasonOf, waistIsHigh, water, WORKOUTS, workoutEnergy,
} from '../core/body.js';
import { exportBackup, importBackup } from '../core/backup.js';
import { dayMonth as shortDate } from '../core/dates.js';
import { currentWeight, ISSUES, profile, removeWeight, saveProfile, saveWeight } from '../core/profile.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { nav } from './nav.js';

const number = (value, digits = 0) => value.toLocaleString('vi-VN', { minimumFractionDigits: digits, maximumFractionDigits: digits });
const kcal = value => number(Math.round(value / 10) * 10);
const LIMITS = { birthYear: [1920, new Date().getFullYear() - 19], height: [120, 220], weight: [30, 250], waist: [40, 200], pulse: [30, 200], minutes: [0, 300] };

const field = (id, label, unit, value, step = 1) => `<label class="field"><span>${label}</span><span class="input"><input id="${id}" type="number" inputmode="decimal" min="${LIMITS[id][0]}" max="${LIMITS[id][1]}" step="${step}" value="${value ?? ''}"><i>${unit}</i></span></label>`;
const options = (items, chosen) => items.map(item => `<option value="${item.id}"${item.id === chosen ? ' selected' : ''}>${item.name}</option>`).join('');

function form() {
  return `<section class="panel"><h2>Hồ sơ của bạn</h2>
    <div class="fields">
      <fieldset class="field"><legend>Giới tính</legend><div class="segment">${[['male', 'Nam'], ['female', 'Nữ']].map(([id, name]) => `<label><input type="radio" name="sex" value="${id}"${profile.sex === id ? ' checked' : ''}><span>${name}</span></label>`).join('')}</div></fieldset>
      ${field('birthYear', 'Năm sinh', '', profile.birthYear)}
      ${field('height', 'Chiều cao', 'cm', profile.height)}
      ${field('weight', 'Cân nặng hôm nay', 'kg', currentWeight(), 0.1)}
      ${field('waist', 'Vòng eo, nếu có', 'cm', profile.waist)}
      ${field('pulse', 'Nhịp tim lúc nghỉ, nếu có', 'lần/phút', profile.pulse)}
      <label class="field wide"><span>Mức vận động</span><select id="activity">${options(ACTIVITY, profile.activity)}</select></label>
      <label class="field"><span>Mục tiêu</span><select id="goal">${options(GOALS, profile.goal)}</select></label>
      ${field('minutes', 'Thời gian tập mỗi ngày', 'phút', profile.minutes)}
      <fieldset class="field wide"><legend>Chỗ cần giữ gìn</legend><div class="checks">${ISSUES.map(issue => `<label><input type="checkbox" name="issues" value="${issue.id}"${profile.issues.includes(issue.id) ? ' checked' : ''}><span>${issue.name}</span></label>`).join('')}</div></fieldset>
      <label class="field wide"><span>Ghi chú: chấn thương, thuốc đang dùng</span><textarea id="note" rows="2" maxlength="2000">${esc(profile.note)}</textarea></label>
    </div><p class="save-note" role="status"></p></section>`;
}

/** Thang BMI từ 15 tới 35. */
function bmiPanel(person) {
  const value = bmi(person.weight, person.height), level = bmiLevel(value), [low, high] = healthyWeight(person.height);
  const at = mark => Math.min(100, Math.max(0, (mark - 15) / 20 * 100));
  const bands = BMI_LEVELS.map((item, i) => `<i class="${item.id}" style="width:${at(BMI_LEVELS[i + 1]?.from ?? 35) - at(item.from)}%"></i>`).join('');
  const waist = profile.waist ? `<p>${waistIsHigh(profile.waist, person.sex) ? `Vòng eo ${number(profile.waist)} cm là cao, nguy cơ tim mạch và tiểu đường tăng.` : `Vòng eo ${number(profile.waist)} cm nằm trong mức tốt.`}</p>` : '';
  return `<section class="panel"><h2>BMI</h2><p class="figure"><b>${number(value, 1)}</b> ${level.name}</p>
    <div class="scale" aria-hidden="true"><div>${bands}</div><b style="left:${at(value)}%"></b>${[18.5, 23, 25, 30].map(mark => `<span style="left:${at(mark)}%">${number(mark, mark % 1 ? 1 : 0)}</span>`).join('')}</div>
    <p>Với chiều cao ${number(person.height)} cm, cân nặng bình thường là ${number(low, 1)} đến ${number(high, 1)} kg.</p>${waist}</section>`;
}

function energyPanel(person) {
  const { rest, keep, target, protein } = dailyEnergy(person);
  const goal = GOALS.find(item => item.id === person.goal);
  return `<section class="panel"><h2>Calories mỗi ngày</h2><p class="figure"><b>${kcal(target)}</b> kcal để ${goal.name.toLowerCase()}</p>
    <dl class="rows"><dt>Cơ thể dùng lúc nghỉ</dt><dd>${kcal(rest)} kcal</dd><dt>Giữ nguyên cân nặng</dt><dd>${kcal(keep)} kcal</dd><dt>Chất đạm nên ăn</dt><dd>${number(protein[0])} đến ${number(protein[1])} g</dd></dl>
    <h3>${number(person.minutes)} phút tập tiêu hao</h3>
    <dl class="rows">${WORKOUTS.map(item => `<dt>${item.name}</dt><dd>${number(Math.round(workoutEnergy(item.met, person.weight, person.minutes)))} kcal</dd>`).join('')}</dl></section>`;
}

function waterPanel(person) {
  const now = seasonOf(), amounts = SEASONS.map(season => water(person, season, person.minutes)), most = Math.max(...amounts);
  const current = amounts[SEASONS.indexOf(now)];
  return `<section class="panel"><h2>Nước uống theo mùa</h2><p class="figure"><b>${number(current, 1)}</b> lít mỗi ngày, mùa ${now.name.toLowerCase()} này</p>
    <ul class="seasons">${SEASONS.map((season, i) => `<li${season === now ? ' class="now"' : ''}><span><b>${season.name}</b> ${season.range}</span><i style="--part:${amounts[i] / most}"></i><b>${number(amounts[i], 1)} lít</b></li>`).join('')}</ul>
    <p>Tính cả canh, trà và sữa, khoảng ${number(Math.round(current / 0.25))} cốc 250 ml. Đã cộng nước bù cho ${number(person.minutes)} phút tập. Uống rải đều, thấy nước tiểu vàng sậm thì uống thêm.</p>
    <p class="fine">Phần chênh giữa các mùa là ước tính theo nhiệt độ Hà Nội, chưa có bảng chính thức theo mùa. Người bệnh tim, thận cần theo chỉ dẫn của bác sĩ.</p></section>`;
}

function weightChart(list) {
  const points = list.slice(-30), values = points.map(item => item.kg);
  const low = Math.min(...values) - 0.5, high = Math.max(...values) + 0.5, start = Date.parse(points[0].date), span = Date.parse(points.at(-1).date) - start || 1;
  const place = item => [(Date.parse(item.date) - start) / span * 300 + 10, 90 - (item.kg - low) / (high - low) * 80];
  const line = points.map(item => place(item).map(v => v.toFixed(1)).join(',')).join(' '), [x, y] = place(points.at(-1));
  return `<svg class="chart" viewBox="0 0 320 100" role="img" aria-label="Cân nặng từ ${shortDate(points[0].date)} tới ${shortDate(points.at(-1).date)}"><polyline points="${line}"/><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="4.500"/></svg>`;
}

function weightPanel() {
  const list = profile.weights;
  if (!list.length) return '';
  const change = list.at(-1).kg - list[0].kg;
  return `<section class="panel"><h2>Theo dõi cân nặng</h2>${list.length > 1 ? `<p class="figure"><b>${change > 0 ? '+' : change < 0 ? '−' : ''}${number(Math.abs(change), 1)}</b> kg từ ${shortDate(list[0].date)}</p>${weightChart(list)}` : '<p>Mỗi lần cân, nhập số mới ở mục Cân nặng hôm nay. Từ lần thứ hai app sẽ vẽ biểu đồ.</p>'}
    <ul class="weights">${list.slice(-7).reverse().map(item => `<li><span>${shortDate(item.date)}</span><b>${number(item.kg, 1)} kg</b><button type="button" data-remove="${item.date}" aria-label="Xoá số cân ngày ${shortDate(item.date)}">${icons.close}</button></li>`).join('')}</ul></section>`;
}

const SOURCES = [
  ['Ngưỡng BMI của Bộ Y tế, qua Bệnh viện Tâm Anh', 'https://tamanhhospital.vn/chi-so-bmi/'],
  ['Công thức Mifflin-St Jeor (NCBI, tiếng Anh)', 'https://www.ncbi.nlm.nih.gov/books/NBK278991/table/diet-treatment-obes.table12est/'],
  ['Hệ số vận động (Nutrium, tiếng Anh)', 'https://nutrium.com/blog/mifflin-st-jeor-for-nutrition-professionals/'],
  ['Năng lượng khi tập (Compendium 2024, tiếng Anh)', 'https://pacompendium.com/conditioning-exercise'],
  ['Nhiệt độ Hà Nội từng tháng', 'https://www.vietnamtourism.com/vi/thoi-diem-ly-tuong-nhat-de-den-ha-noi-thoi-tiet-tung-thang'],
];

function results() {
  const weight = currentWeight();
  if (!weight || !profile.height || !profile.birthYear) return '<section class="panel empty"><p>Nhập năm sinh, chiều cao và cân nặng, app sẽ tính BMI, calories và lượng nước cho bạn.</p></section>';
  const person = { ...profile, weight, age: ageFrom(profile.birthYear) };
  return bmiPanel(person) + energyPanel(person) + waterPanel(person) + weightPanel();
}

export async function healthPage() {
  return {
    title: 'Sức khoẻ',
    html: `<div class="health"><header><h1>Sức khoẻ</h1></header><div class="health-grid"><div>${form()}
        <section class="panel"><h2>Sao lưu</h2><p>Hồ sơ, bài tập bạn soạn, lịch tập, nhật ký và nhãn thực phẩm chỉ lưu trên máy này. Tải file về trước khi đổi điện thoại hoặc xoá dữ liệu Chrome.</p><div class="buttons"><button type="button" data-act="export">Tải file sao lưu</button><label class="button">Mở file sao lưu<input type="file" accept="application/json,.json" hidden></label></div><p class="backup-note" role="status"></p></section></div>
        <div class="results">${results()}</div></div>
      <section class="basis"><p>Các con số là ước tính cho người khoẻ mạnh từ 19 tuổi, không thay lời khuyên của bác sĩ. Không dùng cho phụ nữ mang thai hoặc cho con bú.</p><ul>${SOURCES.map(([name, url]) => `<li><a href="${url}" target="_blank" rel="noopener">${name}</a></li>`).join('')}</ul></section></div>${nav('health')}`,
    ready: start,
  };
}

function start(root) {
  const find = selector => root.querySelector(selector);
  const refresh = () => { find('.results').innerHTML = results(); };
  const tell = saved => { find('.save-note').textContent = saved ? '' : 'Máy không cho lưu. Hãy tắt chế độ ẩn danh rồi nhập lại.'; };

  function change(event) {
    const { id, name, value, type } = event.target;
    if (type === 'file') return openBackup(event.target);
    if (type === 'number') {
      const input = value === '' ? null : Number(value), [low, high] = LIMITS[id];
      const wrong = input !== null && !(input >= low && input <= high);
      event.target.setAttribute('aria-invalid', wrong);
      if (wrong) { find('.save-note').textContent = `Số này cần nằm trong khoảng ${low} đến ${high}.`; return; }
      if (id === 'weight') { if (input) tell(saveWeight(input)); } else tell(saveProfile({ [id]: input ?? (id === 'minutes' ? 0 : null) }));
    } else if (name === 'sex') tell(saveProfile({ sex: value }));
    else if (name === 'issues') tell(saveProfile({ issues: [...root.querySelectorAll('[name=issues]:checked')].map(box => box.value) }));
    else tell(saveProfile({ [id]: value }));
    refresh();
  }

  async function openBackup(input) {
    const note = find('.backup-note');
    try {
      const saved = importBackup(await input.files[0].text());
      find('.panel').outerHTML = form();
      refresh();
      note.textContent = saved ? 'Đã mở lại hồ sơ, bài tập, lịch và nhật ký từ file.' : 'Máy không cho lưu. Hãy tắt chế độ ẩn danh rồi mở lại file.';
    } catch { note.textContent = 'File này không phải bản sao lưu của Tập Đúng.'; }
    input.value = '';
  }

  root.addEventListener('change', change);
  root.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (button?.dataset.remove) { removeWeight(button.dataset.remove); refresh(); }
    if (button?.dataset.act === 'export') {
      const url = URL.createObjectURL(new Blob([exportBackup()], { type: 'application/json' }));
      Object.assign(document.createElement('a'), { href: url, download: 'tap-dung-sao-luu.json' }).click();
      setTimeout(() => URL.revokeObjectURL(url), 10000);
      find('.backup-note').textContent = 'Đã tải file tap-dung-sao-luu.json.';
    }
  });
}
