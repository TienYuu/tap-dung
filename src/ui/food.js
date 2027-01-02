import {
  addEaten, addProduct, BASES, baseOf, dishParts, eatenToday, energyTarget, findFoods, food, GRAMS, loadFoods, NUTRIENTS, readLabel, REFERENCE, removeEaten, removeProduct, sumParts,
} from '../core/food.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { foodNav, nav } from './nav.js';

const LAW = 'https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/30-byt.signed.pdf';
const SOURCES = [
  ['Thông tư 30/2026/TT-BYT về ghi thành phần dinh dưỡng trên nhãn thực phẩm', LAW],
  ['Phụ lục II của Thông tư: giá trị dinh dưỡng tham chiếu một ngày', 'https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/30-byt-2.pdf'],
  ['Cơ sở dữ liệu thực phẩm của Bộ Nông nghiệp Mỹ, bản SR28 (tiếng Anh)', 'https://fdc.nal.usda.gov/'],
  ['Một bát phở bò có bao nhiêu calo, theo chuyên gia Viện Dinh dưỡng (VOV)', 'https://vov.vn/doi-song/mot-bat-pho-bo-co-bao-nhieu-calo-an-the-nao-cho-lanh-manh-post1359828.vov'],
];
const ORIGINS = { VN: 'Bảng thành phần thực phẩm Việt Nam 2007, mã', US: 'Bộ Nông nghiệp Mỹ, mã' };
const SERVINGS = [[0.5, 'Nửa'], [1, '1'], [1.5, '1,5'], [2, '2']];
const NOT_SAVED = 'Máy không cho lưu. Hãy tắt chế độ ẩn danh rồi thử lại.';

const number = (value, digits = 0) => value.toLocaleString('vi-VN', { maximumFractionDigits: digits });
const macros = ({ protein = 0, carb = 0, fat = 0 }) => `Đạm ${number(protein, 1)} g, bột đường ${number(carb, 1)} g, béo ${number(fat, 1)} g`;
/** Chữ trong ô số thành số. Ô trống hoặc số sai thành null. */
const valueOf = input => (input.value === '' || !input.validity.valid ? null : Number(input.value));

/** Tổng trong ngày so với mức nên ăn. */
function todayView() {
  const items = eatenToday(), target = energyTarget(), goal = target ? Math.round(target / 10) * 10 : REFERENCE.kcal;
  const total = { kcal: 0, protein: 0, carb: 0, fat: 0 };
  for (const item of items) for (const id of Object.keys(total)) total[id] += item[id] ?? 0;
  const left = goal - Math.round(total.kcal);
  const about = target ? 'theo <a href="#suc-khoe">hồ sơ của bạn</a>' : 'mức tham chiếu chung, <a href="#suc-khoe">điền hồ sơ</a> để có mức riêng';
  return `<h2>Hôm nay</h2><p class="figure"><b>${number(total.kcal)}</b> / ${number(goal)} kcal</p>
    <i class="volume-bar" aria-hidden="true"><i style="width:${Math.min(100, total.kcal / goal * 100)}%"></i></i>
    <p class="sum">${left >= 0 ? `Còn ${number(left)} kcal` : `Vượt ${number(-left)} kcal`}, ${about}.</p>
    ${items.length ? `<p class="macros">${macros(total)}</p><details${items.length < 4 ? ' open' : ''}><summary>Đã ăn ${items.length} món</summary><ul class="eaten">${items.map(({ id, name, amount, kcal }) => `<li><span>${esc(name)}<small>${esc(amount)}</small></span><b>${number(kcal)} kcal</b><button type="button" data-drop="${id}" aria-label="Xoá ${esc(name)}">${icons.close}</button></li>`).join('')}</ul></details>` : ''}`;
}

const page = (current, title, content, basis) => ({
  title,
  html: `<div class="health food"><header><h1>Tính calo</h1></header><section class="food-today">${todayView()}</section><p class="food-note" role="status"></p>${foodNav(current)}${content}
    <section class="basis">${basis}<ul>${SOURCES.map(([name, url]) => `<li><a href="${url}" target="_blank" rel="noopener">${name}</a></li>`).join('')}</ul></section></div>${nav('food')}`,
});

/** Phần chung của hai trang: vẽ lại tổng trong ngày, báo đã thêm, xoá món. */
function bindToday(root) {
  const show = (saved, message) => {
    root.querySelector('.food-today').innerHTML = todayView();
    root.querySelector('.food-note').textContent = saved ? message : NOT_SAVED;
  };
  root.addEventListener('click', event => {
    const id = event.target.closest('[data-drop]')?.dataset.drop;
    if (id) show(removeEaten(id), 'Đã xoá.');
  });
  return { show, add: item => show(addEaten(item), `Đã thêm ${item.name}, ${number(item.kcal)} kcal.`) };
}

/* Món hằng ngày */

const filter = { group: 'mon', text: '' };

function dailyPage(data) {
  const chosen = { id: '' };
  const groups = [{ id: 'mon', name: 'Món ăn' }, ...data.groups];
  const perServing = dish => `khoảng ${number(Math.round(sumParts(dishParts(dish, data.byId)).kcal / 10) * 10)} kcal, ${dish.portion}`;

  const grams = (value, attributes, name) => `<span class="input"><input type="number" inputmode="decimal" step="any" min="${GRAMS[0]}" max="${GRAMS[1]}" value="${value}" ${attributes} aria-label="Số gam ${esc(name)}"><i>g</i></span>`;
  const chips = (list, name) => `<div class="chips" role="group" aria-label="${name}">${list.join('')}</div>`;

  function editor(item) {
    if (item.parts) {
      return `${chips(SERVINGS.map(([times, name]) => `<button type="button" data-times="${times}" aria-pressed="${times === 1}">${name} ${item.portion.replace(/^1 /, '')}</button>`), 'Lượng ăn')}
        <ul class="parts">${dishParts(item, data.byId).map(([part, amount]) => `<li><span>${esc(part.name)}</span>${grams(amount, `data-part="${part.id}"`, part.name)}</li>`).join('')}</ul>
        <p class="fine">Công thức ước lượng cho ${item.portion}, thịt cá và gạo tính lúc chưa nấu. Sửa số gam cho giống phần của bạn.</p>`;
    }
    const [, first] = item.portions[0];
    return `${chips(item.portions.map(([name, amount]) => `<button type="button" data-grams="${amount}" aria-pressed="${amount === first}">${name}, ${amount} g</button>`), 'Lượng ăn')}
      <div class="fields"><label class="field">Số gam ăn được${grams(first, 'data-amount', item.name)}</label>
      ${item.cooked ? '<fieldset class="field"><legend>Cân lúc</legend><div class="segment"><label><input type="radio" name="state" value="raw" checked><span>Còn sống</span></label><label><input type="radio" name="state" value="cooked"><span>Đã chín</span></label></div></fieldset>' : ''}</div>
      ${item.note ? `<p class="fine">${item.note}</p>` : ''}<p class="fine">Nguồn: ${item.from.replace(/^\w+/, code => ORIGINS[code])}</p>`;
  }

  const row = item => `<li data-id="${item.id}"><button type="button" class="pick" aria-expanded="${item.id === chosen.id}"><span>${esc(item.name)}<small>${item.parts ? perServing(item) : `${number(item.per100[0])} kcal mỗi 100 g${item.cooked ? ' còn sống' : ''}`}</small></span>${icons.plus}</button>${item.id === chosen.id ? `<div class="editor">${editor(item)}<p class="figure result" role="status"></p><p class="macros"></p><button type="button" class="done" data-act="add">Thêm vào hôm nay</button></div>` : ''}</li>`;
  const list = () => {
    const found = findFoods(data, filter);
    return found.length ? `<ul class="foods">${found.map(row).join('')}</ul>` : '<p class="lead">Không có món này. Nếu là đồ đóng gói, tính theo nhãn ở mục <a href="#calo/nhan">Đồ đóng gói</a>.</p>';
  };
  const html = `<label class="field search">Tìm món hoặc thực phẩm<input type="search" name="text" value="${esc(filter.text)}" autocomplete="off" placeholder="Ví dụ: cơm trắng, ba chỉ"></label>
    <div class="chips food-groups" role="group" aria-label="Nhóm"${filter.text ? ' hidden' : ''}>${groups.map(({ id, name }) => `<button type="button" data-group="${id}" aria-pressed="${id === filter.group}">${name}</button>`).join('')}</div><div class="food-list">${list()}</div>`;
  const basis = '<p>Số liệu lấy từ Bảng thành phần thực phẩm Việt Nam 2007 của Viện Dinh dưỡng, tính cho 100 g phần ăn được. Cơm, thịt thăn và vài món đã nấu chín không có trong bảng này nên lấy của Bộ Nông nghiệp Mỹ. Cỡ bát, cỡ miếng, công thức món ăn và tỉ lệ hao khi nấu (thịt còn 75%, cá và tôm còn 80%) là ước lượng của app.</p>';

  function ready(root) {
    const { add } = bindToday(root), find = selector => root.querySelector(selector);
    const redraw = () => { find('.food-list').innerHTML = list(); };

    /** Phần đang chọn: tên, lượng và calo. */
    function current() {
      const item = data.byId.get(chosen.id);
      if (item.parts) {
        const parts = [...root.querySelectorAll('[data-part]')].map(input => [data.byId.get(input.dataset.part), valueOf(input) ?? 0]);
        const choice = find('.editor [data-times][aria-pressed=true]');
        return { name: item.name, amount: choice?.textContent ?? item.portion, ...sumParts(parts) };
      }
      const amount = valueOf(find('[data-amount]')) ?? 0, isCooked = find('[name=state]:checked')?.value === 'cooked';
      return { name: item.name, amount: `${number(amount, 1)} g${item.cooked ? (isCooked ? ' đã chín' : ' còn sống') : ''}`, ...sumParts([[item, amount, isCooked]]) };
    }
    function showResult() {
      const result = current();
      find('.result').innerHTML = `<b>${number(result.kcal)}</b> kcal`;
      find('.editor .macros').textContent = macros(result);
      find('[data-act=add]').disabled = !result.kcal;
    }
    const press = button => { for (const other of button.parentElement.children) other.setAttribute('aria-pressed', other === button); };

    root.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button) return;
      if (button.dataset.group) {
        filter.group = button.dataset.group;
        chosen.id = '';
        press(button);
        redraw();
      } else if (button.matches('.pick')) {
        const { id } = button.parentElement.dataset;
        chosen.id = chosen.id === id ? '' : id;
        redraw();
        find(`[data-id="${id}"] .pick`).focus({ preventScroll: true });
        if (!chosen.id) return;
        showResult();
        find(`[data-id="${id}"]`).scrollIntoView({ block: 'nearest' });
      } else if (button.dataset.grams) {
        press(button);
        find('[data-amount]').value = button.dataset.grams;
        showResult();
      } else if (button.dataset.times) {
        press(button);
        for (const [i, input] of root.querySelectorAll('[data-part]').entries()) input.value = data.byId.get(chosen.id).parts[i][1] * button.dataset.times;
        showResult();
      } else if (button.dataset.act === 'add') {
        add(current());
        chosen.id = '';
        redraw();
      }
    });
    root.addEventListener('input', ({ target }) => {
      if (target.name === 'text') {
        filter.text = target.value.trim();
        chosen.id = '';
        find('.food-groups').hidden = Boolean(filter.text);
        redraw();
      } else if (target.closest('.editor')) {
        if (target.matches('[data-amount]')) for (const chip of root.querySelectorAll('[data-grams]')) chip.setAttribute('aria-pressed', chip.dataset.grams === target.value);
        showResult();
      }
    });
  }
  return { ...page('daily', 'Tính calo', html, basis), ready };
}

/* Đồ đóng gói */

function labelPage() {
  const input = (name, unit, label) => `<label class="field"><span>${label}</span><span class="input"><input type="number" inputmode="decimal" step="any" min="0" max="20000" name="${name}"><i>${unit}</i></span></label>`;
  const fields = list => list.map(({ id, name, unit }) => input(id, unit, name)).join('');
  const saved = () => (food.products.length ? `<h3>Nhãn đã lưu</h3><ul class="products">${food.products.toReversed().map(({ id, name }) => `<li><button type="button" data-open="${id}">${esc(name)}</button><button type="button" data-forget="${id}" aria-label="Xoá nhãn ${esc(name)}">${icons.close}</button></li>`).join('')}</ul>` : '');
  const html = `<div class="saved">${saved()}</div><p class="lead">Chép số ở bảng thành phần dinh dưỡng trên bao bì. Dòng nào nhãn không ghi thì để trống.</p>
    <form class="label-form" autocomplete="off"><div class="fields">
      <label class="field wide">Tên sản phẩm, nếu muốn lưu<input type="text" name="name" maxlength="80"></label>
      <label class="field wide">Số trên nhãn tính cho<select name="base">${BASES.map(({ id, name }) => `<option value="${id}">${name}</option>`).join('')}</select></label>
      <label class="field"><span>Năng lượng</span><input type="number" inputmode="decimal" step="any" min="0" max="20000" name="kcal"></label>
      <label class="field">Đơn vị<select name="unit"><option value="kcal">kcal</option><option value="kj">kJ</option></select></label>
      ${fields(NUTRIENTS.filter(item => !item.extra))}</div>
      <details><summary>Đường và chất béo bão hoà</summary><div class="fields">${fields(NUTRIENTS.filter(item => item.extra))}</div></details>
      <div class="fields"><label class="field wide"><span>Bạn ăn hoặc uống bao nhiêu</span><span class="input"><input type="number" inputmode="decimal" step="any" min="0" max="5000" name="eaten" value="100"><i class="eaten-unit">g</i></span></label></div>
      <div class="label-result" role="status"></div>
      <div class="label-actions"><button type="submit" class="done" disabled>Thêm vào hôm nay</button><button type="button" class="button" data-act="keep" disabled>Lưu nhãn này</button></div></form>`;
  const basis = `<p>Theo Thông tư 30/2026/TT-BYT (từ 10/7/2026, thay Thông tư 29/2023), nhãn phải ghi 5 dòng: năng lượng (kcal), chất đạm, carbohydrat, chất béo (g) và natri (mg), tính cho 100 g, 100 ml, một khẩu phần hoặc một phần đóng gói. Nước giải khát và đồ có thêm đường ghi thêm đường tổng số, đồ chiên rán ghi thêm chất béo bão hoà. Dòng có lượng rất nhỏ được phép bỏ. Phần trăm trong bảng so với mức tham chiếu một ngày: ${number(REFERENCE.kcal)} kcal, đạm ${REFERENCE.protein} g, carbohydrat ${REFERENCE.carb} g, chất béo ${REFERENCE.fat} g, natri ${number(REFERENCE.sodium)} mg.</p>`;
  const WARNINGS = {
    kj: 'Số năng lượng này có vẻ là kJ, không phải kcal. Hãy xem lại đơn vị trên nhãn.',
    off: 'Năng lượng lệch nhiều so với đạm, carbohydrat và chất béo đã nhập, hãy xem lại các số. Đồ có cồn, nhiều chất xơ hoặc dùng đường ăn kiêng thì lệch là bình thường.',
  };

  function ready(root) {
    const { add, show } = bindToday(root), form = root.querySelector('form'), { elements } = form, submit = form.querySelector('[type=submit]'), keep = form.querySelector('[data-act=keep]');
    const ids = ['kcal', ...NUTRIENTS.map(({ id }) => id)];
    const label = () => ({ base: elements.base.value, isKj: elements.unit.value === 'kj', ...Object.fromEntries(ids.map(id => [id, valueOf(elements[id])])) });

    function showResult() {
      const result = readLabel(label(), valueOf(elements.eaten) ?? 0), isOk = Boolean(result?.kcal) && form.checkValidity();
      submit.disabled = !isOk;
      keep.disabled = !isOk || !elements.name.value.trim();
      const percent = id => (REFERENCE[id] ? `<small>${number(result[id] / REFERENCE[id] * 100)}%</small>` : '<small></small>');
      form.querySelector('.label-result').innerHTML = result && form.checkValidity() ? `<p class="figure"><b>${number(result.kcal)}</b> kcal</p>
        <p>${number(result.kcal / REFERENCE.kcal * 100)}% mức tham chiếu ${number(REFERENCE.kcal)} kcal một ngày.${result.isGuess ? ' Nhãn không có năng lượng nên app tính từ đạm, carbohydrat và chất béo.' : ''}</p>
        ${result.warning ? `<p class="caution warn">${WARNINGS[result.warning]}</p>` : ''}
        <dl class="rows">${NUTRIENTS.filter(({ id }) => id in result).map(({ id, name, unit }) => `<dt>${name}</dt><dd>${number(result[id], unit === 'g' ? 1 : 0)} ${unit}${percent(id)}</dd>`).join('')}</dl>` : '';
    }
    function setBase(isNew) {
      const base = baseOf(elements.base.value);
      form.querySelector('.eaten-unit').textContent = base.unit;
      if (isNew) elements.eaten.value = base.eaten;
    }

    form.addEventListener('input', ({ target }) => {
      if (target === elements.base) setBase(true);
      showResult();
    });
    form.addEventListener('submit', event => {
      event.preventDefault();
      const eaten = valueOf(elements.eaten), { kcal, protein, carb, fat } = readLabel(label(), eaten);
      add({ name: elements.name.value.trim() || 'Đồ đóng gói', amount: `${number(eaten, 2)} ${baseOf(elements.base.value).unit}`, kcal, protein, carb, fat });
      root.querySelector('.food-today').scrollIntoView({ block: 'nearest' });
    });
    root.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (button?.dataset.act === 'keep') show(addProduct({ ...label(), name: elements.name.value }), 'Đã lưu nhãn. Lần sau bấm vào tên là có sẵn số.');
      else if (button?.dataset.forget) show(removeProduct(button.dataset.forget), 'Đã xoá nhãn.');
      else if (button?.dataset.open) {
        const product = food.products.find(({ id }) => id === button.dataset.open);
        for (const id of ids) elements[id].value = product[id] ?? '';
        elements.name.value = product.name;
        elements.base.value = product.base;
        elements.unit.value = product.isKj ? 'kj' : 'kcal';
        setBase(true);
        form.querySelector('details').open = NUTRIENTS.some(({ id, extra }) => extra && id in product);
        showResult();
        elements.eaten.focus();
        return;
      } else return;
      root.querySelector('.saved').innerHTML = saved();
    });
  }
  return { ...page('label', 'Tính calo theo nhãn', html, basis), ready };
}

export const foodPage = async view => (view === 'nhan' ? labelPage() : dailyPage(await loadFoods()));
