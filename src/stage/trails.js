import { CatmullRomCurve3, ConeGeometry, Group, Mesh, MeshBasicMaterial, TubeGeometry, Vector3 } from '../../vendor/three.min.js';

const ink = new MeshBasicMaterial({ color: '#1d3f8f' });
const UP = new Vector3(0, 1, 0);
const SAMPLES = 26, MIN_GAP = 0.035, HEAD = 0.09, RADIUS = 0.0085;

/** Mũi tên cong theo đường đi của một khớp. `aside` dời cả đường, dùng cho đường của thân (root) để khỏi khuất trong người. */
export function createTrail(points, aside) {
  if (aside) points.forEach(point => point.add(aside));
  const kept = [points[0]];
  for (const point of points) if (point.distanceTo(kept.at(-1)) > MIN_GAP) kept.push(point);
  if (kept.length < 2) return null;
  if (kept.length < 3) kept.splice(1, 0, kept[0].clone().lerp(kept[1], 0.5));
  const curve = new CatmullRomCurve3(kept);
  const length = curve.getLength(), head = Math.min(HEAD, length * 0.45), end = 1 - head / length;
  const tip = curve.getPointAt(1), direction = tip.clone().sub(curve.getPointAt(end)).normalize();
  const shaft = new CatmullRomCurve3(curve.getSpacedPoints(40).slice(0, Math.max(2, Math.round(40 * end) + 1)));
  const arrow = new Mesh(new ConeGeometry(0.03, head, 18), ink);
  arrow.position.copy(tip).addScaledVector(direction, -head / 2);
  arrow.quaternion.setFromUnitVectors(UP, direction);
  const trail = new Group();
  trail.add(new Mesh(new TubeGeometry(shaft, 40, RADIUS, 8), ink), arrow);
  return trail;
}

export const trailTimes = ([from, to]) => Array.from({ length: SAMPLES + 1 }, (_, i) => from + (to - from) * i / SAMPLES);
