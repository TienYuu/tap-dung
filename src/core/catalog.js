import { loadJson } from './data.js';

export const EQUIPMENT = [
  { id: 'xa-don', name: 'Xà đơn' }, { id: 'xa-kep', name: 'Xà kép' }, { id: 'vong', name: 'Rings' },
  { id: 'ta', name: 'Tạ tay' }, { id: 'tay-khong', name: 'Tay không' },
];
export const LEVELS = [{ id: 1, name: 'Dễ' }, { id: 2, name: 'Vừa' }, { id: 3, name: 'Khó' }];
export const nameOf = (list, id) => list.find(item => item.id === id)?.name ?? '';

/** Danh mục gọn cho trang đầu, do tools/build.mjs tạo từ data/index.json và data/moves. */
export const loadCatalog = () => loadJson('data/catalog.json');

/** Lọc bài. Điều kiện để trống thì bỏ qua. Khi lọc theo nhóm cơ, bài tập chính nhóm đó đứng trước bài chỉ dùng phụ. */
export function filterMoves(moves, { equipment = [], muscle = '', level = 0 }) {
  const fits = moves.filter(move => (!equipment.length || equipment.includes(move.equipment)) && (!level || move.level === level));
  if (!muscle) return fits;
  return ['main', 'support'].flatMap(role => fits.filter(move => move.muscles?.[role].includes(muscle)));
}
