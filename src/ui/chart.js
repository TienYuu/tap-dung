import { dateOf, dayMonth } from '../core/dates.js';

const WIDTH = 340, HEIGHT = 170, LEFT = 34, RIGHT = 14, TOP = 12, BOTTOM = 24;
const STEPS = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000];
const text = value => value.toLocaleString('vi-VN', { maximumFractionDigits: 2 });

/** Đường theo ngày. points: ít nhất hai điểm { date, value }. unit: đơn vị ở dòng số phía trên, đổi theo điểm đang chạm. */
export function lineChart(points, { title, unit }) {
  const values = points.map(point => point.value), least = Math.min(...values), most = Math.max(...values);
  const step = STEPS.find(size => (most - least) / size <= 3) ?? STEPS.at(-1);
  const low = Math.max(0, Math.floor(least / step) * step - (least === most ? step : 0)), high = Math.ceil(most / step) * step + (least === most ? step : 0);
  const start = dateOf(points[0].date), span = dateOf(points.at(-1).date) - start || 1;
  const x = date => LEFT + 6 + (dateOf(date) - start) / span * (WIDTH - LEFT - RIGHT - 6), y = value => TOP + (high - value) / (high - low) * (HEIGHT - TOP - BOTTOM);
  const places = points.map(point => [x(point.date), y(point.value)].map(value => value.toFixed(1)));
  const ticks = Array.from({ length: Math.round((high - low) / step) + 1 }, (_, i) => low + i * step);
  const last = points.at(-1);
  return `<figure class="line-chart" data-points='${JSON.stringify(points.map((point, i) => [...places[i], `${text(point.value)} ${unit}`, dayMonth(point.date)]))}'>
    <figcaption>${title}<span class="readout"><b>${text(last.value)} ${unit}</b> ngày ${dayMonth(last.date)}</span></figcaption>
    <svg viewBox="0 0 ${WIDTH} ${HEIGHT}" role="img" tabindex="0" aria-label="${title}: từ ${text(points[0].value)} ${unit} ngày ${dayMonth(points[0].date)} tới ${text(last.value)} ${unit} ngày ${dayMonth(last.date)}. Bấm phím mũi tên để xem từng buổi.">
      ${ticks.map(tick => `<line class="grid" x1="${LEFT}" x2="${WIDTH}" y1="${y(tick)}" y2="${y(tick)}"/><text x="${LEFT - 6}" y="${y(tick) + 4}" text-anchor="end">${text(tick)}</text>`).join('')}
      <text x="${LEFT}" y="${HEIGHT - 4}">${dayMonth(points[0].date)}</text><text x="${WIDTH}" y="${HEIGHT - 4}" text-anchor="end">${dayMonth(last.date)}</text>
      <line class="cross" x1="${places.at(-1)[0]}" x2="${places.at(-1)[0]}" y1="${TOP}" y2="${HEIGHT - BOTTOM}"/>
      <polyline points="${places.map(place => place.join(',')).join(' ')}"/><circle cx="${places.at(-1)[0]}" cy="${places.at(-1)[1]}" r="4.5"/></svg></figure>`;
}

/** Chạm hoặc rê trên biểu đồ thì hiện số của buổi gần nhất. */
export function bindCharts(root) {
  for (const chart of root.querySelectorAll('.line-chart')) {
    const points = JSON.parse(chart.dataset.points), svg = chart.querySelector('svg');
    let at = points.length - 1;
    const show = index => {
      at = Math.min(points.length - 1, Math.max(0, index));
      const [x, y, value, day] = points[at];
      const amount = document.createElement('b');
      amount.textContent = value;
      chart.querySelector('.readout').replaceChildren(amount, ` ngày ${day}`);
      for (const side of ['x1', 'x2']) svg.querySelector('.cross').setAttribute(side, x);
      Object.entries({ cx: x, cy: y }).forEach(([name, place]) => svg.querySelector('circle').setAttribute(name, place));
    };
    const follow = event => {
      const box = svg.getBoundingClientRect(), x = (event.clientX - box.left) / box.width * WIDTH;
      show(points.reduce((best, point, i) => (Math.abs(point[0] - x) < Math.abs(points[best][0] - x) ? i : best), 0));
    };
    svg.addEventListener('pointerdown', follow);
    svg.addEventListener('pointermove', follow);
    svg.addEventListener('keydown', event => {
      const by = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
      if (!by) return;
      event.preventDefault();
      show(at + by);
    });
  }
}
