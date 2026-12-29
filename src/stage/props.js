import { BoxGeometry, CylinderGeometry, Group, Mesh, MeshStandardMaterial, TorusGeometry } from '../../vendor/three.min.js';

const RING_RADIUS = 0.104, GRIP = 0.0155, STRAP = 1.6;

const steel = () => new MeshStandardMaterial({ color: '#4d545b', metalness: 0.75, roughness: 0.32 });
const wood = () => new MeshStandardMaterial({ color: '#f0dcb4', roughness: 0.55 });
const graphite = () => new MeshStandardMaterial({ color: '#2a2d32', roughness: 0.6 });

function shaded(geometry, material, [x, y, z] = [0, 0, 0]) {
  const mesh = new Mesh(geometry, material);
  mesh.position.set(x, y, z);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

const plaster = (size, at) => shaded(new BoxGeometry(...size), new MeshStandardMaterial({ color: '#dcdfe4', roughness: 0.95 }), at);

/** Thanh tròn nằm ngang, dọc theo trục x hoặc z. */
function rod(length, at, material, along = 'x') {
  const mesh = shaded(new CylinderGeometry(GRIP, GRIP, length, 28), material, at);
  if (along === 'x') mesh.rotation.z = Math.PI / 2;
  else mesh.rotation.x = Math.PI / 2;
  return mesh;
}

function ring() {
  const holder = new Group();
  holder.add(shaded(new TorusGeometry(RING_RADIUS, GRIP, 20, 64), wood()), shaded(new BoxGeometry(0.028, STRAP, 0.004), graphite(), [0, RING_RADIUS + STRAP / 2 - 0.012, 0]));
  return holder;
}

/** Tạ tay đầu lục giác, tay nắm nằm dọc trục x. */
function dumbbell() {
  const holder = new Group();
  holder.add(rod(0.16, [0, 0, 0], steel()));
  for (const side of [-1, 1]) {
    const head = shaded(new CylinderGeometry(0.056, 0.056, 0.075, 6), graphite(), [side * 0.1, 0, 0]);
    head.rotation.z = Math.PI / 2;
    head.material.flatShading = true;
    holder.add(head);
  }
  return holder;
}

/** Dụng cụ đứng yên. */
const FIXED = {
  bar: ({ y = 2.16, z = 0, length = 1.7, posts }) => {
    const parts = [rod(length, [0, y, z], steel())];
    if (posts) for (const side of [-1, 1]) parts.push(shaded(new CylinderGeometry(0.022, 0.022, y, 20), steel(), [side * length / 2, y / 2, z]));
    return parts;
  },
  parallel: ({ y = 1.1, x = 0.26, z = 0, length = 0.9 }) => [-1, 1].flatMap(side => [
    rod(length, [side * x, y, z], steel(), 'z'),
    ...[-1, 1].map(end => shaded(new CylinderGeometry(0.018, 0.018, y, 20), steel(), [side * x, y / 2, z + end * (length / 2 - 0.05)])),
  ]),
  box: ({ size, at }) => [shaded(new BoxGeometry(...size), wood(), [at[0], size[1] / 2, at[1]])],
  // Ghế có chân, để chân người tập luồn qua dưới mặt ghế. y: độ cao mặt ghế; size: rộng theo x, dài theo z.
  bench: ({ y = 0.44, size: [width, length], at: [x, z] }) => [
    shaded(new BoxGeometry(width, 0.05, length), wood(), [x, y - 0.025, z]),
    ...[-1, 1].flatMap(side => [-1, 1].map(end => shaded(new BoxGeometry(0.04, y - 0.05, 0.04), wood(), [x + side * (width / 2 - 0.03), (y - 0.05) / 2, z + end * (length / 2 - 0.03)]))),
  ],
  // Thang gióng đứng ở mặt phẳng x, các thanh ngang dọc theo z. Hai thanh để nắm: 0,57 m và 1,72 m.
  ladder: ({ x = 0, width = 0.8 }) => [
    ...Array.from({ length: 7 }, (_, i) => rod(width, [x, 0.2825 + i * 0.2875, 0], wood(), 'z')),
    ...[-1, 1].map(side => shaded(new BoxGeometry(0.05, 2.25, 0.035), wood(), [x, 1.125, side * width / 2])),
  ],
  mat: ({ size = [0.72, 1.9], at = [0, 0] }) => [shaded(new BoxGeometry(size[0], 0.008, size[1]), new MeshStandardMaterial({ color: '#6d7683', roughness: 0.95 }), [at[0], 0.0035, at[1]])],
  // z: mặt tường ở sau lưng hoặc trước mặt; x: tường đứng bên cạnh.
  wall: ({ z = 0, x }) => [x === undefined ? plaster([1.5, 2.3, 0.05], [0, 1.15, z + 0.025 * (z > 0 ? 1 : -1)]) : plaster([0.05, 2.3, 1.5], [x + 0.025 * Math.sign(x), 1.15, 0])],
  // Khung cửa: người đứng ở giữa, cẳng tay tì vào mặt trước hai bên khung.
  door: ({ x = 0.4, z = 0.035, width = 0.16, height = 2.08 }) => [...[-1, 1].map(side => plaster([width, height, 0.1], [side * (x + width / 2), height / 2, z + 0.05])), plaster([2 * (x + width), 0.12, 0.1], [0, height + 0.06, z + 0.05])],
};
/** Dụng cụ đi theo tay, mỗi cái là một nút prop0, prop1... trong tệp chuyển động. */
const HELD = { ring, dumbbell };

/** list: các dụng cụ của bài, mỗi mục có type và số đo riêng; dụng cụ cầm tay có count. */
export function createProps(list = []) {
  const group = new Group();
  let held = 0;
  for (const { type, count = 1, ...options } of list) {
    if (FIXED[type]) group.add(...FIXED[type](options));
    else for (let i = 0; i < count; i++) group.add(Object.assign(HELD[type](), { name: `prop${held++}` }));
  }
  return group;
}

