import { cleanAmount, cleanKg, DONE_LIMITS } from '../core/journal.js';
import { unitOf } from '../core/workouts.js';

/** Ô sửa số đã làm của một hiệp: nút trừ, ô số, nút cộng, và ô mức tạ nếu động tác dùng tạ. name: tên hiệp, để đọc cho người dùng trình đọc màn hình. */
export function setEditor({ amount, kg }, kind, move, name) {
  const unit = unitOf(move, kind), by = kind === 'time' ? 5 : 1;
  const weight = move.loads || kg ? `<label class="weight"><span>Tạ</span><input type="number" inputmode="decimal" step="any" min="0" max="${DONE_LIMITS.kg[1]}" data-kg value="${kg ?? ''}" aria-label="${move.equipment === 'ta' ? 'Mức tạ' : 'Tạ đeo hoặc cầm thêm'}, ${name}"><i>kg</i></label>` : '';
  return `<div class="stepper" data-kind="${kind}"><button type="button" data-by="${-by}" aria-label="Bớt ${by} ${unit}, ${name}">−</button><input type="number" inputmode="numeric" min="0" max="${DONE_LIMITS[kind][1]}" data-amount value="${amount}" aria-label="Số ${unit}, ${name}"><button type="button" data-by="${by}" aria-label="Thêm ${by} ${unit}, ${name}">+</button><span>${unit}</span></div>${weight}`;
}

/** Nghe sửa số trong root. onSet(ô chứa có [data-set], { amount } hoặc { kg }) chạy sau mỗi lần đổi. */
export function bindSetEditors(root, onSet) {
  const change = (input, value) => {
    const { kind } = input.closest('.stepper').dataset, amount = cleanAmount(Number(value) || 0, kind);
    input.value = amount;
    onSet(input.closest('[data-set]'), { amount });
  };
  root.addEventListener('click', event => {
    const button = event.target.closest('[data-by]');
    if (!button) return;
    const input = button.parentElement.querySelector('input');
    change(input, Number(input.value) + Number(button.dataset.by));
  });
  root.addEventListener('change', ({ target }) => {
    if (target.matches('[data-amount]')) change(target, target.value);
    else if (target.matches('[data-kg]')) {
      const kg = cleanKg(Number(target.value));
      target.value = kg ?? '';
      onSet(target.closest('[data-set]'), { kg });
    }
  });
}
