import { CanvasTexture, SRGBColorSpace } from '../../vendor/three.min.js';

const MAIN = [240, 62, 22];
const SUPPORT = [248, 152, 104];
const MASK = 1024, BLUR = 1;

const loadImage = src => new Promise((resolve, reject) => {
  const image = new Image();
  image.onload = () => resolve(image);
  image.onerror = reject;
  image.src = src;
});

function pixels(image, size) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  const context = canvas.getContext('2d', { willReadFrequently: true });
  context.drawImage(image, 0, 0, size, size);
  return { canvas, context, data: context.getImageData(0, 0, size, size) };
}

/** Làm mờ hộp hai lượt theo mỗi chiều, để mép nhóm cơ mềm. */
function blur(mask, size) {
  for (const step of [1, size]) {
    for (let pass = 0; pass < 2; pass++) {
      const out = new Float32Array(mask.length);
      let sum = 0;
      const lines = step === 1 ? size : size, jump = step === 1 ? size : 1;
      for (let line = 0; line < lines; line++) {
        const start = line * jump;
        sum = 0;
        for (let i = -BLUR; i < size; i++) {
          if (i + BLUR < size) sum += mask[start + (i + BLUR) * step];
          if (i - BLUR - 1 >= 0) sum -= mask[start + (i - BLUR - 1) * step];
          if (i >= 0) out[start + i * step] = sum / (2 * BLUR + 1);
        }
      }
      mask = out;
    }
  }
  return mask;
}

/** Ảnh da có tô nhóm cơ. Bản đồ cơ: giá trị điểm ảnh = 1 + thứ tự nhóm trong data/muscles.json. */
export async function paintMuscles(skin, { map, groups }, { main, support }) {
  const area = pixels(await loadImage(map), MASK);
  const numbers = ids => new Set(ids.map(id => groups.findIndex(group => group.id === id) + 1));
  const [mainSet, supportSet] = [numbers(main), numbers(support)];
  const index = area.data.data;
  let strong = new Float32Array(MASK * MASK), weak = new Float32Array(MASK * MASK);
  for (let i = 0; i < MASK * MASK; i++) {
    if (mainSet.has(index[i * 4])) strong[i] = 255;
    else if (supportSet.has(index[i * 4])) weak[i] = 255;
  }
  strong = blur(strong, MASK);
  weak = blur(weak, MASK);
  for (let i = 0; i < MASK * MASK; i++) { index[i * 4] = strong[i]; index[i * 4 + 1] = weak[i]; }
  area.context.putImageData(area.data, 0, 0);

  const size = skin.image.width;
  const mask = pixels(area.canvas, size).data.data;
  const { canvas, context, data } = pixels(skin.image, size);
  const rgb = data.data;
  for (let i = 0; i < rgb.length; i += 4) {
    const total = mask[i] + mask[i + 1];
    if (total < 3) continue;
    const share = mask[i] / total, light = rgb[i];
    const muscle = 1 - 0.75 * Math.min(1, Math.max(0, (light - 178) / 40)); // gân vẫn để trắng
    const cover = Math.min(1, total / 255) * (0.94 * share + 0.8 * (1 - share)) * muscle;
    for (let c = 0; c < 3; c++) {
      const tint = Math.min(255, (MAIN[c] * share + SUPPORT[c] * (1 - share)) * light / 160);
      rgb[i + c] = light * (1 - cover) + tint * cover;
    }
  }
  context.putImageData(data, 0, 0);
  const texture = new CanvasTexture(canvas);
  Object.assign(texture, { flipY: false, colorSpace: SRGBColorSpace, anisotropy: 8, wrapS: skin.wrapS, wrapT: skin.wrapT });
  return texture;
}
