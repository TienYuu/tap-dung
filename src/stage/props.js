import { BoxGeometry, CylinderGeometry, Group, Mesh, MeshStandardMaterial, TorusGeometry } from '../../vendor/three.min.js';

const RING_RADIUS = 0.104, GRIP = 0.0155, STRAP = 1.5;

function shaded(geometry, material) {
  const mesh = new Mesh(geometry, material);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

/** Xà đứng yên ở độ cao 2,16 m. Hai vòng treo đi theo chuyển động (nút prop0, prop1). */
export function createProps(kind) {
  const group = new Group();
  if (kind === 'bar') {
    const bar = shaded(new CylinderGeometry(GRIP, GRIP, 1.7, 28), new MeshStandardMaterial({ color: '#4d545b', metalness: 0.75, roughness: 0.32 }));
    bar.rotation.z = Math.PI / 2;
    bar.position.y = 2.16;
    group.add(bar);
  }
  if (kind === 'rings') {
    const wood = new MeshStandardMaterial({ color: '#f0dcb4', roughness: 0.55 });
    const webbing = new MeshStandardMaterial({ color: '#23304d', roughness: 0.9 });
    for (let i = 0; i < 2; i++) {
      const holder = new Group();
      holder.name = `prop${i}`;
      const strap = shaded(new BoxGeometry(0.028, STRAP, 0.004), webbing);
      strap.position.y = RING_RADIUS + STRAP / 2 - 0.012;
      holder.add(shaded(new TorusGeometry(RING_RADIUS, GRIP, 20, 64), wood), strap);
      group.add(holder);
    }
  }
  return group;
}
