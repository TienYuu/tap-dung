import { cleanAmount, cleanKg, DONE_LIMITS, SPARES } from '../core/journal.js';
import { isForm, unitOf } from '../core/workouts.js';

/** Ô sửa số đã làm của một hiệp: nút trừ, ô số, nút cộng, và ô mức tạ nếu động tác dùng tạ. name: tên hiệp, để đọc cho người dùng trình đọc màn hình. */
export function setEditor({ amount, kg }, kind, move, name) {
  const unit = unitOf(move, kind), by = kind === 'time' && !(move.range?.[1] <= 15) ? 5 : 1; // thế khó chỉ giữ vài giây nên chỉnh từng giây
  const weight = move.loads || kg ? `<label class="weight"><span>Tạ</span><input type="number" inputmode="decimal" step="any" min="0" max="${DONE_LIMITS.kg[1]}" data-kg value="${kg ?? ''}" aria-label="${move.equipment === 'ta' ? 'Mức tạ' : 'Tạ đeo hoặc cầm thêm'}, ${name}"><i>kg</i></label>` : '';
  return `<div class="stepper" data-kind="${kind}"><button type="button" data-by="${-by}" aria-label="Bớt ${by} ${unit}, ${name}">−</button><input type="number" inputmode="numeric" min="0" max="${DONE_LIMITS[kind][1]}" data-amount value="${amount}" aria-label="Số ${unit}, ${name}"><button type="button" data-by="${by}" aria-label="Thêm ${by} ${unit}, ${name}">+</button><span>${unit}</span></div>${weight}`;
}

const spareText = spare => (spare === SPARES.at(-1) ? `${spare}+` : String(spare));
/** Có hỏi còn dư mấy lần không: chỉ bài tính theo lần, không hỏi ở dưỡng sinh, khởi động và giãn cơ. */
export const asksSpare = (move, kind) => kind === 'reps' && !isForm(move) && !move.use;

const TIPS = ['Đã hết sức. Hiệp sau nghỉ lâu hơn hoặc bớt vài lần.', 'Vừa sức.', 'Vừa sức.', 'Còn khá nhẹ.', 'Còn nhẹ.'];
/** Hỏi lúc nghỉ, trả lời bằng một lần bấm. Bấm lại lần nữa thì bỏ chọn. */
export const spareButtons = spare => `<p id="spare">Còn làm được thêm mấy lần nữa?</p><div class="spares" role="group" aria-labelledby="spare">${SPARES.map(value => `<button type="button" data-spare-value="${value}" aria-pressed="${value === spare}">${spareText(value)}</button>`).join('')}</div><p class="tip" role="status">${TIPS[spare] ?? ''}</p>`;
/** Ô chọn nhỏ trong danh sách các hiệp đã tập. */
export const spareSelect = (spare, name) => `<label class="weight"><span>Dư</span><select data-spare aria-label="Còn làm được thêm mấy lần, ${name}"><option value="">–</option>${SPARES.map(value => `<option value="${value}"${value === spare ? ' selected' : ''}>${spareText(value)}</option>`).join('')}</select></label>`;

/** Nghe sửa số trong root. onSet(ô chứa có [data-set], { amount }, { kg } hoặc { spare }) chạy sau mỗi lần đổi. */
export function bindSetEditors(root, onSet) {
  const change = (input, value) => {
    const { kind } = input.closest('.stepper').dataset, amount = cleanAmount(Number(value) || 0, kind);
    input.value = amount;
    onSet(input.closest('[data-set]'), { amount });
  };
  root.addEventListener('click', event => {
    const button = event.target.closest('[data-by]');
    if (!button) {
      const choice = event.target.closest('[data-spare-value]');
      if (!choice) return;
      const spare = choice.getAttribute('aria-pressed') === 'true' ? undefined : Number(choice.dataset.spareValue);
      for (const other of choice.parentElement.children) other.setAttribute('aria-pressed', Number(other.dataset.spareValue) === spare);
      choice.parentElement.nextElementSibling.textContent = TIPS[spare] ?? '';
      onSet(choice.closest('[data-set]'), { spare });
      return;
    }
    const input = button.parentElement.querySelector('input');
    change(input, Number(input.value) + Number(button.dataset.by));
  });
  root.addEventListener('change', ({ target }) => {
    if (target.matches('[data-amount]')) change(target, target.value);
    else if (target.matches('[data-spare]')) onSet(target.closest('[data-set]'), { spare: target.value === '' ? undefined : Number(target.value) });
    else if (target.matches('[data-kg]')) {
      const kg = cleanKg(Number(target.value));
      target.value = kg ?? '';
      onSet(target.closest('[data-set]'), { kg });
    }
  });
}
