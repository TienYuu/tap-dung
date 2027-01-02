import { icons } from './icons.js';

const CREDITS = [
  ['Lớp da: thân, đầu, bàn chân', 'Human Base Meshes của Blender Studio, CC0, qua bản đã gắn khớp trong Booca All Sports, © Booca, Inc. (booca.org), CC BY 4.0, đã chỉnh sửa.', 'https://booca.org'],
  ['Bàn tay', 'MakeHuman, CC0', 'http://www.makehumancommunity.org'],
  ['Chuyển động Bát đoạn cẩm, Ngũ cầm hí; số liệu đối chiếu cho Dịch cân kinh', 'neodojo của MiaoDX, giấy phép MIT', 'https://github.com/MiaoDX/neodojo'],
  ['Khối cơ và gân trên người mẫu', 'Écorché (github.com/Charleeh/ecorche), CC BY-SA 4.0. Based on BodyParts3D, © The Database Center for Life Science, CC BY 4.0, and Z-Anatomy by Gauthier Kervyn, CC BY-SA 4.0. Từng khối cơ đã được đặt vào bộ xương và chỉnh sửa. Tệp khung xương khung.glb, lớp cơ vo-co-nhe.bin, lớp da lop-da.bin và quần áo ao-luyen-cong.bin dùng cùng giấy phép CC BY-SA 4.0.', 'https://github.com/Charleeh/ecorche'],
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
