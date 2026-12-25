import { icons } from './icons.js';

const CREDITS = [
  ['Người mẫu, quần áo, tóc', 'MakeHuman, CC0', 'http://www.makehumancommunity.org'],
  ['Chuyển động Bát đoạn cẩm và Ngũ cầm hí', 'neodojo của MiaoDX, giấy phép MIT', 'https://github.com/MiaoDX/neodojo'],
  ['Bản đồ nhóm cơ', 'Z-Anatomy và BodyParts3D, CC BY-SA 4.0, lấy qua ecorche-body và chuyển sang da của người mẫu này. Tệp muscles.png dùng cùng giấy phép.', 'https://github.com/AygunAlpKagan/ecorche-body'],
  ['Hiển thị 3D', 'three.js, giấy phép MIT', 'https://threejs.org'],
  ['Phông chữ', 'Be Vietnam Pro, giấy phép OFL', 'https://github.com/bettergui/BeVietnamPro'],
];

export async function aboutPage() {
  const rows = CREDITS.map(([what, who, url]) => `<dt>${what}</dt><dd>${who}<br><a href="${url}" target="_blank" rel="noopener">${url.replace(/^https?:\/\//, '')}</a></dd>`).join('');
  return {
    title: 'Nguồn và giấy phép',
    html: `<div class="about"><a class="back" href="#" aria-label="Về danh sách">${icons.back}</a><h1>Nguồn và giấy phép</h1><dl>${rows}</dl>
      <h2>Lưu ý sức khoẻ</h2><p>App giúp nhớ kỹ thuật, không thay cho huấn luyện viên hay bác sĩ. Dừng lại khi đau nhói, chóng mặt hoặc khó thở. Nếu đang có bệnh tim, huyết áp cao, thoát vị hoặc chấn thương, hãy hỏi bác sĩ trước khi tập.</p></div>`,
  };
}
