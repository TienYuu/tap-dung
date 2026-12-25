import {
  ACESFilmicToneMapping, AnimationMixer, CircleGeometry, DirectionalLight, GLTFLoader, Group, Mesh, OrbitControls, PCFShadowMap,
  PerspectiveCamera, PMREMGenerator, PropertyBinding, RoomEnvironment, Scene, ShadowMaterial, TextureLoader, Vector3, WebGLRenderer,
} from '../../vendor/three.min.js';
import { loadBuffer, loadMuscles } from '../core/data.js';
import { createClip, readMotion } from './motion.js';
import { paintMuscles } from './muscles.js';
import { createProps } from './props.js';
import { createTrail, trailTimes } from './trails.js';

const FIELD = 28, CAMERA_LIFT = 0.22, DEFAULT_VIEW = 0.3;
const HOLD = 1.3; // giây đứng lại ở cuối mỗi bước trước khi lặp
const BODY_TRAIL = 0.42; // mét, đường đi của thân dời sang phải màn hình
const people = new Map();

/** Tóc vẽ hai lượt: phần đặc, rồi phần rìa mờ. */
function softenHair(hair) {
  const solid = hair.material;
  Object.assign(solid, { transparent: false, alphaTest: 0.6 });
  const edge = hair.clone();
  edge.material = Object.assign(solid.clone(), { transparent: true, alphaTest: 0.02, depthWrite: false });
  edge.castShadow = false;
  edge.renderOrder = 2;
  hair.parent.add(edge);
}

async function loadPerson(name) {
  const loader = new GLTFLoader();
  // Đọc ảnh trong GLB bằng thẻ <img>. Cách mặc định dùng fetch(blob:), bị chặn ở trang có chính sách bảo mật chặt.
  loader.register(parser => { parser.textureLoader = new TextureLoader(parser.options.manager); return { name: 'image-tag' }; });
  const gltf = await loader.parseAsync(await loadBuffer(`data/people/${name}.glb`), '');
  const person = { scene: gltf.scene, skin: null, plain: null };
  let hair = null;
  gltf.scene.traverse(node => {
    if (!node.isMesh) return;
    node.castShadow = !['mi', 'long_may'].includes(node.name);
    node.receiveShadow = true;
    node.frustumCulled = false;
    if (node.material.map) node.material.map.anisotropy = 8;
    if (node.name === 'quan_ao') node.material.normalScale.set(1.7, 1.7);
    if (node.name === 'toc') hair = node;
    if (node.name === 'da') Object.assign(person, { skin: node, plain: node.material.map });
  });
  softenHair(hair);
  return person;
}

/** Mỗi người mẫu chỉ tải một lần. Lỗi thì lần sau tải lại. */
function getPerson(name) {
  if (!people.has(name)) {
    const task = loadPerson(name);
    task.catch(() => people.delete(name));
    people.set(name, task);
  }
  return people.get(name);
}

function createScene(renderer) {
  const scene = new Scene();
  scene.environment = new PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.5;
  const sun = new DirectionalLight('#fff1dc', 2.7);
  sun.position.set(1.7, 3.6, 2.7);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow, { radius: 6, bias: -0.0004, normalBias: 0.035 });
  Object.assign(sun.shadow.camera, { left: -1.8, right: 1.8, top: 2.6, bottom: -1.2 });
  const rim = new DirectionalLight('#cfe0ff', 1.1);
  rim.position.set(-2.5, 2.4, -2.6);
  const floor = new Mesh(new CircleGeometry(7, 64), new ShadowMaterial({ opacity: 0.26, color: '#5a3400' }));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(sun, rim, floor);
  return scene;
}

/** Sân khấu 3D: một khung vẽ dùng chung cho mọi động tác. */
export class Stage {
  constructor() {
    this.renderer = new WebGLRenderer({ antialias: true, alpha: true });
    Object.assign(this.renderer, { toneMapping: ACESFilmicToneMapping, toneMappingExposure: 1.02 });
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = PCFShadowMap;
    this.renderer.setClearColor(0, 0);
    this.canvas = this.renderer.domElement;
    this.scene = createScene(this.renderer);
    this.camera = new PerspectiveCamera(FIELD, 1, 0.05, 40);
    this.controls = new OrbitControls(this.camera, this.canvas);
    Object.assign(this.controls, { enablePan: false, enableZoom: false, enableDamping: true, minPolarAngle: 0.5, maxPolarAngle: 1.62 });
    this.controls.addEventListener('start', () => { this.turnedByHand = true; this.swing = null; });
    this.canvas.style.touchAction = 'pan-y';
    this.move = null;
    this.actor = null;
    this.step = -1;
    this.time = 0;
    this.hold = 0;
    this.playing = false;
    this.speed = 1;
    this.onStep = () => {};
    this.onLoop = () => {};
    this.resizer = new ResizeObserver(() => this.resize());
    this.last = 0;
    this.frame = this.frame.bind(this);
  }

  /** Gắn khung vẽ vào trang và chạy. */
  mount(host) {
    host.prepend(this.canvas);
    this.host = host;
    this.resizer.observe(host);
    this.resize();
    if (!this.running) { this.running = true; requestAnimationFrame(this.frame); }
  }

  unmount() {
    this.running = false;
    this.playing = false;
    this.resizer.disconnect();
    this.canvas.remove();
  }

  async open(move) {
    this.clear();
    const token = this.token = Symbol(move.id);
    const [person, buffer, muscles] = await Promise.all([getPerson(move.person), loadBuffer(`data/motion/${move.id}.bin`), move.muscles ? loadMuscles() : null]);
    const painted = muscles ? await paintMuscles(person.plain, muscles, move.muscles) : null;
    if (this.token !== token) return false;
    const motion = readMotion(buffer);
    const props = createProps(move.props);
    person.scene.add(props);
    const mixer = new AnimationMixer(person.scene);
    mixer.clipAction(createClip(motion)).play();
    this.move = move;
    this.actor = { person, mixer, props, painted, duration: motion.duration, trails: [] };
    this.scene.add(person.scene);
    this.actor.trails = move.steps.map(step => this.createTrails(step));
    this.actor.cyclic = this.isCyclic();
    this.showMuscles(true);
    Object.assign(this, { step: -1, time: 0, hold: 0, turnedByHand: false, swing: null });
    this.pose(0);
    this.controls.target.set(this.middle(), move.frame.y, 0);
    this.look(move.view ?? DEFAULT_VIEW);
    return true;
  }

  clear() {
    this.token = null;
    if (!this.actor) return;
    const { person, mixer, props, painted, trails } = this.actor;
    mixer.stopAllAction();
    mixer.uncacheRoot(person.scene);
    this.scene.remove(person.scene);
    person.scene.remove(props, ...trails);
    for (const group of [props, ...trails]) group.traverse(node => node.geometry?.dispose());
    person.skin.material.map = person.plain;
    painted?.dispose();
    this.actor = this.move = null;
  }

  bone(name) { return this.actor.person.scene.getObjectByName(PropertyBinding.sanitizeNodeName(name)); }

  /** Dừng ngay trước khung cuối, vì đúng khung cuối thì mixer quay về khung đầu. */
  pose(time) {
    this.actor.mixer.setTime(Math.min(time, this.actor.duration - 0.001));
    this.actor.person.scene.updateMatrixWorld(true);
  }

  /** Tay và chân ở khung cuối có về đúng chỗ khung đầu không. */
  isCyclic() {
    const ends = [0, this.actor.duration].map(time => {
      this.pose(time);
      return ['wrist.L', 'wrist.R', 'foot.L', 'foot.R'].map(name => this.bone(name).getWorldPosition(new Vector3()));
    });
    return ends[0].every((point, i) => point.distanceTo(ends[1][i]) < 0.06);
  }

  createTrails(step) {
    const group = new Group();
    const view = step.view ?? this.move.view ?? DEFAULT_VIEW;
    const aside = new Vector3(Math.cos(view), 0, -Math.sin(view)).multiplyScalar(BODY_TRAIL);
    for (const name of step.trails) {
      const bone = this.bone(name);
      const points = trailTimes(step.time).map(time => { this.pose(time); return bone.getWorldPosition(new Vector3()); });
      const trail = createTrail(points, name === 'root' ? aside : null);
      if (trail) group.add(trail);
    }
    group.visible = false;
    this.actor.person.scene.add(group);
    return group;
  }

  /** Điểm giữa người theo chiều ngang, để máy quay đi theo khi bước ngang. */
  middle() {
    const at = new Vector3();
    return ['root', 'wrist.L', 'wrist.R'].reduce((sum, name) => sum + this.bone(name).getWorldPosition(at).x, 0) / 3;
  }

  /** Khoảng cách vừa đủ để thấy cả người, ở mọi tỉ lệ khung hình. */
  distance(aspect) {
    const { height, width } = this.move.frame;
    return Math.max(height, width / aspect) / 2 / Math.tan(FIELD * Math.PI / 360) + 0.25;
  }

  place(camera, angle, x) {
    const distance = this.distance(camera.aspect);
    camera.position.set(x + Math.sin(angle) * distance, this.move.frame.y + CAMERA_LIFT, Math.cos(angle) * distance);
  }

  look(angle) {
    this.angle = angle;
    this.place(this.camera, angle, this.controls.target.x);
    this.controls.update();
  }

  /** Xoay máy quay êm tới một góc, đi đường ngắn hơn. */
  turnTo(angle) {
    const from = this.controls.getAzimuthalAngle();
    const gap = Math.atan2(Math.sin(angle - from), Math.cos(angle - from));
    this.swing = { from, gap, progress: 0 };
  }

  setView(angle) { this.turnedByHand = true; this.turnTo(angle); }

  setStep(index) {
    if (!this.actor) return;
    const step = this.move.steps[index];
    this.step = index;
    this.hold = 0;
    this.time = step ? step.time[0] : 0;
    this.actor.trails.forEach((trail, i) => { trail.visible = i === index; });
    if (!this.turnedByHand) this.turnTo(step?.view ?? this.move.view ?? DEFAULT_VIEW);
  }

  /** Bước đang diễn ra khi chạy cả bài. */
  currentStep() {
    if (this.step >= 0) return this.step;
    return Math.max(0, this.move.steps.findLastIndex(step => this.time >= step.time[0] - 0.05));
  }

  showMuscles(on) {
    if (!this.actor) return;
    const { person, painted } = this.actor;
    person.skin.material.map = on && painted ? painted : person.plain;
  }

  resize() {
    if (!this.host) return;
    const { clientWidth: width, clientHeight: height } = this.host;
    if (!width || !height) return;
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.setSize(width, height, false);
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    if (this.actor) this.look(this.controls.getAzimuthalAngle());
  }

  advance(delta) {
    const [from, to] = this.step < 0 ? [0, this.actor.duration] : this.move.steps[this.step].time;
    if (this.hold > 0) {
      this.hold -= delta;
      if (this.hold <= 0) { this.time = from; this.onLoop(); }
      return;
    }
    this.time += delta * this.speed;
    if (this.time < to) return;
    if (this.step < 0 && this.actor.cyclic) this.time = from;
    else { this.time = to; this.hold = HOLD; }
  }

  frame(now) {
    if (!this.running) return;
    requestAnimationFrame(this.frame);
    const delta = Math.min(0.05, (now - this.last) / 1000);
    this.last = now;
    if (!this.actor || document.hidden) return;
    const before = this.currentStep();
    if (this.playing) this.advance(delta);
    this.pose(this.time);
    if (this.step < 0 && this.currentStep() !== before) this.onStep(this.currentStep());
    const shift = (this.middle() - this.controls.target.x) * Math.min(1, delta * 3);
    this.controls.target.x += shift;
    this.camera.position.x += shift;
    if (this.swing) {
      this.swing.progress = Math.min(1, this.swing.progress + delta / 0.6);
      const ease = 1 - (1 - this.swing.progress) ** 3;
      this.place(this.camera, this.swing.from + this.swing.gap * ease, this.controls.target.x);
      if (this.swing.progress === 1) this.swing = null;
    }
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
  }

  /** Chụp một hình tĩnh. Chỉ dùng cho tools/pictures.mjs. */
  shoot({ width, height, time, trail = -1, angle, closeup }) {
    const camera = new PerspectiveCamera(FIELD, width / height, 0.05, 40);
    this.pose(time);
    this.actor.trails.forEach((group, i) => { group.visible = i === trail; });
    if (closeup) {
      const target = this.bone(closeup.bone).getWorldPosition(new Vector3()).add(new Vector3(...closeup.offset));
      camera.position.copy(target).add(new Vector3(...closeup.from));
      camera.lookAt(target);
    } else {
      const x = this.middle();
      this.place(camera, angle ?? this.move.view ?? DEFAULT_VIEW, x);
      camera.lookAt(x, this.move.frame.y, 0);
    }
    this.renderer.setPixelRatio(1);
    this.renderer.setSize(width, height, false);
    this.renderer.render(this.scene, camera);
    return this.canvas;
  }
}
