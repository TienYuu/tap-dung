import { unitOf } from '../core/workouts.js';

export const kgText = kg => `${kg.toLocaleString('vi-VN', { maximumFractionDigits: 2 })} kg`;

/** "12 lần với 10 kg". move: động tác trong danh mục. */
export const setText = ({ amount, kg }, kind, move) => `${amount} ${unitOf(move, kind)}${kg ? ` với ${kgText(kg)}` : ''}`;

/** Các hiệp của một động tác: "12, 10, 9 lần với 10 kg". Mức tạ đổi giữa các hiệp thì ghi riêng từng hiệp. */
export function setsText(sets, kind, move) {
  if (sets.some(set => set.kg !== sets[0].kg)) return sets.map(set => setText(set, kind, move)).join(', ');
  return `${sets.map(set => set.amount).join(', ')} ${unitOf(move, kind)}${sets[0].kg ? ` với ${kgText(sets[0].kg)}` : ''}`;
}
