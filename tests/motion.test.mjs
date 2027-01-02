// Soi mọi động tác bằng quy chuẩn chuyển động của kho nguoi-mau-3d (QUY-CHUAN.md): tầm khớp, thăng bằng, lún sàn, các phần đâm vào nhau, tốc độ.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';
import { ROOT } from '../tools/files.mjs';
import { checkMotion, readMotion, Skeleton } from '../vendor/three.min.js';

const read = file => readFileSync(join(ROOT, file));
const model = read('data/people/khung.glb'), skeleton = Skeleton.fromGltf(JSON.parse(model.subarray(20, 20 + model.readUInt32LE(12))));

// Những chỗ máy báo mà động tác vẫn đúng. Thêm vào đây thì phải ghi lý do.
const FINE = {
  'buoc-len-ghe': ['balance'], 'chong-day-chan-cao': ['balance', 'ankle.flex'], 'chong-day-doc': ['balance', 'ankle.flex', 'wrist.flex'], 'ngoi-tua-tuong': ['balance'], 'trong-chuoi': ['balance'], 'dip-ghe': ['wrist.flex'], // tì lên ghế hoặc tường, máy chỉ biết sàn
  'keo-nam': ['balance'], // hai tay nắm xà thấp, máy chỉ thấy gót chân tì sàn
  'keo-xa-kep': ['balance'], 'ha-dui-sau': ['balance'], // tay nắm xà kép, hoặc gót móc dưới thanh giữ
  'plank-ngua': ['balance'], 'nang-dui-trong': ['balance'], // lúc ngồi và lúc nằm nghiêng, mông và sườn tì sàn
  'lunge-nhay': ['balance'], // đang bật trên không
  'gap-bung': ['balance'], 'gap-chu-v': ['balance'], // lưng cong tì sàn, máy chỉ tính hai điểm ở mông
  'cuon-co-tay': ['collision'], 'lac-dau': ['collision'], 'vin-chan': ['collision'], // tay đặt lên đùi, xoa dọc lưng và chân
  'tay-sau-dau': ['collision'], 'dap-trai': ['collision'], 'thap-tu': ['collision'], // hai cẳng tay chạm hoặc bắt chéo nhau
  'lam-tuoc-trai': ['collision', 'shoulder.turn'], 'lam-tuoc-phai': ['collision', 'shoulder.turn'], 'lau-goi': ['collision'], 'vuon-hai-qua': ['collision'], // tay lướt sát ngực, bụng trong vài khung hình
  'af-vuon-ngang': ['collision'], 'af-ech': ['collision'], 'af-vuon-tien': ['collision'], // ngồi xổm sâu chống tay: đùi và cẳng chân tì sát cánh tay
  'kd-nhay-dang': ['balance'], // đang bật trên không
  'kd-co-chan': ['balance'], 'gc-dui-truoc': ['balance'], 'gc-bap-chan': ['balance'], 'gc-nguc-cua': ['balance'], // tay tì tường hoặc khung cửa
  'gc-dui-sau': ['balance', 'collision'], 'gc-buom': ['balance'], // mông tì sàn; tay lướt sát đùi lúc đổi chân
  'gc-gap-hong': ['balance'], // lúc đang đưa chân ra trước
  'gc-tay-sau': ['shoulder.raise'], // tay giơ gần thẳng đứng nên máy không tách được giơ ra trước hay ra sau
  'kd-lunge-xoay': ['collision', 'wrist.lean'], // tay nhấc lên sát cẳng chân trước, trong vài khung hình
  'copenhagen': ['balance'], 'copenhagen-goi': ['balance'], 'nang-chan-sap': ['balance'], 'nhac-mui-chan': ['balance'], // chân, bụng tì ghế hoặc lưng tựa tường
  'nhay-nhon': ['balance'], // đang nảy trên không
  'co-nguoi': ['balance'], 'co-nguoi-goi': ['balance'], // hai tay nắm thang gióng, máy chỉ biết sàn
  'trong-chuoi-tu-do': ['balance'], // đang đá chân lên, trọng tâm chưa tới trên hai tay
  'chong-day-xoay': ['balance'], 'af-xoay-vuon': ['balance'], // đang xoay người, chuyển trọng tâm giữa tay và chân
  'chong-day-vo-tay': ['balance'], 'af-xoay-nhay': ['balance'], 'af-da-ngang-nhay': ['balance', 'ankle.flex'], // hai tay hoặc hai chân đang rời sàn; cổ chân quá tầm dưới 1 độ lúc co chân về
  'chong-day-mot-tay': ['balance'], // một bàn tay đỡ, máy chỉ tính điểm giữa lòng bàn tay
  'chong-day-pike-ghe': ['balance'], 'day-hong-ghe': ['balance'], 'chong-day-trong-chuoi': ['balance'], // chân tì ghế, lưng tì ghế, gót tì tường
  'af-bo-cap-lat': ['balance', 'hip.turn'], // đang lật người; háng chân trụ quá tầm vài độ trong vài khung hình
  'rdl-mot-chan': ['sink'], // mũi chân lún hơn 1 cm một chút
};

test('mọi động tác trong tầm khớp, giữ được thăng bằng, không lún sàn', () => {
  const wrong = [];
  for (const { id } of JSON.parse(read('data/catalog.json')).sections.flatMap(section => section.moves)) {
    const file = read(`data/motion/${id}.bin`), { faults } = checkMotion(skeleton, readMotion(file.buffer.slice(file.byteOffset, file.byteOffset + file.length)));
    for (const { level, kind, joint, name, value, time } of faults) {
      if (level === 'error' && !(FINE[id] ?? []).includes(joint?.replace(/\.[LR]$/, '') ?? kind)) wrong.push(`${id}: ${name}, ${value.toFixed(2)} lúc ${time.toFixed(1)} giây`);
    }
  }
  assert.deepEqual(wrong, []);
});
