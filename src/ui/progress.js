import { loadMove, loadMuscles, picture } from '../core/data.js';
import { dayMonth } from '../core/dates.js';
import { journal } from '../core/journal.js';
import { loadPlans } from '../core/plans.js';
import { worriesOf } from '../core/profile.js';
import { adviceFor, chartsOf, historyOf, recordsOf } from '../core/progress.js';
import { isForm, unitOf } from '../core/workouts.js';
import { bindCharts, lineChart } from './chart.js';
import { kgText, setsText, setText } from './format.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { nav, planNav } from './nav.js';
import { bindVolume, volumeView } from './volume.js';

const ACSM = 'https://pubmed.ncbi.nlm.nih.gov/19204579/';
const SPARE = 'https://pubmed.ncbi.nlm.nih.gov/34542869/';
const CHARTS = { kg: 'Mức tạ nặng nhất mỗi buổi', reps: 'Hiệp nhiều lần nhất mỗi buổi', time: 'Hiệp giữ lâu nhất mỗi buổi' };
const SHOWN = 20; // số buổi trong bảng
const READY = ['load', 'harder'];

/** Một câu nói buổi tới nên làm gì. */
export function adviceText(advice, move, moves) {
  const { plan: { kind }, range: [low, top] } = move, unit = unitOf(move, kind);
  const links = (move.next ?? []).map(id => moves.get(id)).filter(next => !worriesOf(next).length).map(next => `<a href="#${next.id}">${esc(next.name)}</a>`);
  switch (advice.type) {
    case 'more': return `Thử ${advice.goal} ${unit} mỗi hiệp${advice.kg ? ` với ${kgText(advice.kg)}` : ''}.`;
    case 'hold': return `Hiệp cuối đã hết sức. Giữ ${advice.goal} ${unit} mỗi hiệp${advice.kg ? ` với ${kgText(advice.kg)}` : ''}, khi nào còn dư 1 đến 2 lần thì tăng.`;
    case 'again': return `Giữ nguyên mức này. Đạt ${top} ${unit} ở mọi hiệp thêm một buổi nữa thì tăng.`;
    case 'load': return `Tăng tạ lên khoảng ${advice.from === advice.to ? '' : `${advice.from.toLocaleString('vi-VN')} đến `}${kgText(advice.to)}, rồi làm lại từ ${low} ${unit} mỗi hiệp.`;
    case 'harder': return links.length ? `Đủ sức chuyển sang bài khó hơn: ${links.join(' hoặc ')}.` : 'Đủ sức làm bản khó hơn của động tác này.';
    case 'easier': return `Hai buổi liền chưa tới ${low} ${unit} mỗi hiệp. Chọn bản dễ hơn${move.equipment === 'ta' ? ' hoặc tạ nhẹ hơn' : ''}.`;
    default: return `Hồ sơ của bạn có ghi ${worriesOf(move).join(', ')}. Giữ nguyên mức này, chỉ tăng khi tập không thấy đau.`;
  }
}

const adviceOf = (move, history) => adviceFor(move, history, worriesOf(move).length > 0);

function listRow(move, history) {
  const best = recordsOf(history, history.at(-1).kind), advice = adviceOf(move, history);
  return `<li><a href="#tien-bo/${move.id}"><img src="${picture.cover(move.id)}" alt="" width="480" height="560" loading="lazy"><span><b>${esc(move.name)}</b>Tốt nhất ${setText(best.heaviest ?? best.longest, history.at(-1).kind, move)}. ${history.length} buổi, gần nhất ${dayMonth(history.at(-1).date)}${READY.includes(advice?.type) ? '<span class="card-up">Tăng mức được rồi</span>' : ''}</span></a></li>`;
}

/** Số hiệp mỗi nhóm cơ trong 7 ngày, rồi danh sách động tác đã có trong nhật ký, vừa tập đứng trước. Có mã thì mở trang một động tác. */
export async function progressPage(id) {
  const [{ moves }, { groups }] = await Promise.all([loadPlans(), loadMuscles()]);
  if (id) return movePage(moves.get(id), moves);
  const trained = [...new Set(journal.toReversed().flatMap(({ entries }) => entries.map(({ move }) => move)))].map(key => moves.get(key)).filter(move => move && !isForm(move));
  const list = trained.length ? `${volumeView(groups, moves)}<section class="group"><h2>Từng động tác</h2><ol class="sample-items">${trained.map(move => listRow(move, historyOf(move.id, journal))).join('')}</ol></section>`
    : '<p class="lead">Chưa có gì để so. Tập xong một buổi calisthenics hoặc Animal Flow, app sẽ ghi lại số lần, mức tạ và hiện kỷ lục ở đây.</p>';
  return { title: 'Tiến bộ', html: `<div class="home"><header class="home-head"><h1>Tiến bộ</h1></header>${planNav('progress')}<a class="chain plain" href="#ky-nang">${icons.stairs}<span>Lộ trình kỹ năng khó</span></a>${list}</div>${nav('plan')}`, ready: root => bindVolume(root, groups, moves) };
}

function bestRows(history, move) {
  return ['reps', 'time'].flatMap(kind => {
    const best = recordsOf(history, kind);
    if (!best) return [];
    const row = (name, set) => `<dt>${name}</dt><dd>${setText(set, kind, move)}<small>${dayMonth(set.date)}</small></dd>`;
    const { heaviest, longest } = best, isOne = heaviest && heaviest.amount === longest.amount && heaviest.kg === longest.kg;
    return [heaviest && row('Nặng nhất', heaviest), !isOne && row(kind === 'time' ? 'Lâu nhất' : 'Nhiều lần nhất', longest)].filter(Boolean);
  }).join('');
}

async function movePage(move, moves) {
  const history = move && !isForm(move) ? historyOf(move.id, journal) : [];
  if (!history.length) return { title: 'Tiến bộ', html: '<div class="about"><h1>Chưa có buổi nào của động tác này</h1><p><a href="#tien-bo">Về danh sách tiến bộ</a></p></div>' };
  const { easier, harder } = await loadMove(move.id), advice = adviceOf(move, history);
  const hint = { harder: harder && `Hoặc giữ động tác này và làm khó hơn: ${harder}`, load: harder && `Không có mức tạ đó thì làm khó hơn: ${harder}`, easier }[advice?.type];
  const charts = chartsOf(history).filter(({ points }) => points.length > 1);
  return {
    title: `Tiến bộ: ${move.name}`,
    html: `<div class="compose progress"><header class="compose-head"><a class="back" href="#tien-bo" aria-label="Về danh sách tiến bộ">${icons.back}</a><h1>${esc(move.name)}</h1></header>
      ${advice ? `<section class="advice"><h2>Buổi tới</h2><p>${adviceText(advice, move, moves)}</p>${hint ? `<p>${esc(hint)}</p>` : ''}</section>` : ''}
      <section class="panel"><h2>Kỷ lục</h2><dl class="rows">${bestRows(history, move)}</dl></section>
      ${charts.length ? `<section class="panel charts">${charts.map(({ id, points }) => lineChart(points, { title: CHARTS[id], unit: id === 'kg' ? 'kg' : unitOf(move, id) })).join('')}</section>` : '<p class="lead">Tập thêm một buổi vào ngày khác, app sẽ vẽ biểu đồ.</p>'}
      <section class="panel"><h2>${history.length > SHOWN ? `${SHOWN} buổi gần nhất` : 'Các buổi đã tập'}</h2><ul class="past">${history.slice(-SHOWN).reverse().map(({ id, date, kind, sets }) => `<li><a href="#nhat-ky/${id}"><b>${dayMonth(date)}</b><span>${setsText(sets, kind, move)}</span></a></li>`).join('')}</ul></section>
      <p class="details"><a href="#${move.id}">Xem lại kỹ thuật ${esc(move.name)}</a></p>
      <section class="basis"><p>App gợi ý tăng khi bạn làm đủ số lần cao nhất của mức gợi ý trong hai buổi liền. Mức tăng tạ 2 đến 10% theo <a href="${ACSM}" target="_blank" rel="noopener">khuyến nghị của ACSM (tiếng Anh)</a>, ngưỡng hai buổi do app chọn. Nếu bạn chấm số lần còn dư sau mỗi hiệp, app tăng sớm hơn khi hiệp cuối còn nhẹ và giữ nguyên khi đã hết sức. Người tập thường <a href="${SPARE}" target="_blank" rel="noopener">đoán thiếu khoảng một lần (tiếng Anh)</a>, nên không cần chấm thật chính xác. Thấy đau thì không tăng.</p></section></div>`,
    ready: bindCharts,
  };
}
