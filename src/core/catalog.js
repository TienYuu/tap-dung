import { loadJson } from './data.js';

export const EQUIPMENT = [
  { id: 'xa-don', name: 'Xà đơn' }, { id: 'xa-kep', name: 'Xà kép' }, { id: 'vong', name: 'Rings' },
  { id: 'ta', name: 'Tạ tay' }, { id: 'tay-khong', name: 'Tay không' },
];
export const LEVELS = [{ id: 1, name: 'Dễ' }, { id: 2, name: 'Vừa' }, { id: 3, name: 'Khó' }];
export const nameOf = (list, id) => list.find(item => item.id === id)?.name ?? '';

/** Danh mục gọn cho trang đầu, do tools/build.mjs tạo từ data/index.json và data/moves. */
export const loadCatalog = () => loadJson('data/catalog.json');

/** Map từ mã sang động tác. */
export const indexMoves = ({ sections }) => new Map(sections.flatMap(section => section.moves).map(move => [move.id, move]));

/** Bỏ dấu để tìm: "Chống đẩy" thành "chong day". */
export const plain = text => text.normalize('NFD').replace(/\p{M}/gu, '').replace(/đ/gi, 'd').toLowerCase();

/** Lọc bài. Điều kiện để trống thì bỏ qua. text: tìm trong tên, không cần gõ dấu. Khi lọc theo nhóm cơ, bài tập chính nhóm đó đứng trước bài chỉ dùng phụ. */
export function filterMoves(moves, { equipment = [], muscle = '', level = 0, text = '' }) {
  const phrase = plain(text).trim(), words = phrase.split(/\s+/);
  const fits = moves.filter(move => words.every(word => plain(`${move.name} ${move.origin}`).includes(word)) && (!equipment.length || equipment.includes(move.equipment)) && (!level || move.level === level));
  if (phrase) return [true, false].flatMap(isExact => fits.filter(move => plain(move.name).includes(phrase) === isExact)); // tên có đúng cụm từ đứng trước
  if (!muscle) return fits;
  return ['main', 'support'].flatMap(role => fits.filter(move => move.muscles?.[role].includes(muscle)));
}
