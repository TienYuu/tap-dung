import {
  ACESFilmicToneMapping, AnimationMixer, CircleGeometry, DirectionalLight, Group, Mesh, OrbitControls, PCFShadowMap,
  PerspectiveCamera, PMREMGenerator, PropertyBinding, RoomEnvironment, Scene, ShadowMaterial, Vector3, WebGLRenderer, createClip, lightStage, parseFigure, readMotion, unpack,
} from '../../vendor/three.min.js';
import { loadBuffer } from '../core/data.js';
import { isDressed, layerFor } from '../core/prefs.js';
import { createProps } from './props.js';
import { createTrail, trailTimes } from './trails.js';

const FIELD = 28, CAMERA_LIFT = 0.22, DEFAULT_VIEW = 0.3;
const HOLD = 1.3; // giây đứng lại ở cuối mỗi bước trước khi lặp
const TURN = 0.6, JOIN = 1.8; // giây máy quay xoay sang góc mới, và chuyển sang thức sau
const SPIN = 0.7; // giây ít nhất cho mỗi radian, để quay nửa vòng không bị giật
const BODY_TRAIL = 0.42; // mét, đường đi của thân dời sang phải màn hình
const RIG = 'data/people/khung.glb', SKIN = 'data/people/lop-da.bin', MUSCLES = 'data/people/vo-co-nhe.bin', CLOTHES = 'data/people/ao-luyen-cong.bin';
const VIEWS = { skin: 'skin', muscles: 'shell' }; // lớp cơ là vỏ cơ liền khối của nguoi-mau-3d
const MAIN = { color: '#f03e16', strength: 0.95, tension: 0.18 }; // cơ chính, gồng thêm một chút cho cả bài giữ yên
const SUPPORT = { color: '#f89868', strength: 0.8, tension: 0.06 };

/** Cả app dùng chung một người mẫu, chỉ tải một lần. Lỗi thì lần sau tải lại. */
let personTask = null, clothesTask = null;
function getPerson() {
  personTask ??= buildPerson().catch(error => { personTask = null; throw error; });
  return personTask;
}

async function buildPerson() {
  const [rig, skin, muscles] = await Promise.all([RIG, SKIN, MUSCLES].map(loadBuffer));
  const person = await parseFigure(rig, skin);
  person.addShell(await unpack(muscles));
  return person;
}

/** Mặc quần áo luyện công cho người mẫu. Chưa tải được thì người mẫu không mặc, lần sau thử lại. */
function dress(person) {
  clothesTask ??= loadBuffer(CLOTHES).then(unpack).then(file => person.addOutfit(file)).catch(error => { clothesTask = null; console.error(error); });
  return clothesTask;
}

function createScene(renderer) {
  const scene = new Scene();
  scene.environment = new PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  const sun = new DirectionalLight(); // độ sáng, màu và chỗ đặt đèn: lightStage
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.radius = 6;
  Object.assign(sun.shadow.camera, { left: -1.8, right: 1.8, top: 2.6, bottom: -1.2 });
  const rim = new DirectionalLight();
  const floor = new Mesh(new CircleGeometry(7, 64), new ShadowMaterial({ opacity: 0.2, color: '#1c222b' }));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  const fill = new DirectionalLight(); // đi theo máy quay, để nhìn từ sau lưng cũng sáng
  scene.add(sun, rim, fill, floor);
  return { scene, sun, rim, fill };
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
    Object.assign(this, createScene(this.renderer));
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
    this.onEnd = () => {};
    this.chained = false; // chạy liền cả bài: hết thức này thì báo onEnd thay vì lặp lại
    this.stay = null; // giữ thế giãn cơ: xem hold
    this.upcoming = null;
    this.framing = null;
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
    this.running = true;
    this.ticket = requestAnimationFrame(this.frame);
  }

  unmount() {
    this.running = false;
    cancelAnimationFrame(this.ticket);
    this.playing = false;
    this.resizer.disconnect();
    this.canvas.remove();
  }

  /** Tải trước chuyển động của thức sau. */
  prepare(id) {
    if (this.upcoming?.id === id) return;
    this.upcoming = { id, buffer: loadBuffer(`data/motion/${id}.bin`) };
    this.upcoming.buffer.catch(() => { this.upcoming = null; });
  }

  /** Mở một bài. continues: nối tiếp từ khung cuối của bài đang chiếu, máy quay không nhảy. */
  async open(move, continues = false) {
    if (!continues) this.clear();
    const token = this.token = Symbol(move.id);
    const motionFile = this.upcoming?.id === move.id ? this.upcoming.buffer : loadBuffer(`data/motion/${move.id}.bin`);
    const [person, buffer] = await Promise.all([getPerson(), motionFile]);
    if (isDressed(move)) await dress(person);
    if (this.token !== token) return false;
    const end = continues && this.actor ? this.standing(this.actor.duration) : null;
    this.clear();
    const motion = readMotion(buffer);
    const props = createProps(move.props);
    person.object.add(props);
    const mixer = new AnimationMixer(person.object);
    mixer.clipAction(createClip(motion)).play();
    this.move = move;
    this.actor = { person, mixer, props, duration: motion.duration, trails: [] };
    this.scene.add(person.object);
    this.actor.cyclic = this.isCyclic();
    this.showBody(layerFor(move), true, isDressed(move));
    Object.assign(this, { step: -1, time: 0, hold: 0, swing: null, stay: null });
    const start = this.standing(0);
    if (end) {
      const moved = start.sub(end);
      this.controls.target.add(moved);
      this.camera.position.add(moved);
      this.turnTo(this.turnedByHand ? this.controls.getAzimuthalAngle() : move.view ?? DEFAULT_VIEW, JOIN);
    } else {
      this.framing = { ...move.frame };
      this.turnedByHand = false;
      const { x, z } = this.middle();
      this.controls.target.set(x, move.frame.y, z);
      this.look(move.view ?? DEFAULT_VIEW);
    }
    return true;
  }

  /** Chỗ đứng trên sàn (vị trí khớp gốc) tại một thời điểm. */
  standing(time) {
    this.pose(time);
    return this.bone('root').getWorldPosition(new Vector3()).setY(0);
  }

  clear() {
    this.token = null;
    if (!this.actor) return;
    const { person, mixer, props, trails } = this.actor;
    mixer.stopAllAction();
    mixer.uncacheRoot(person.object);
    this.scene.remove(person.object);
    const shown = trails.filter(Boolean);
    person.object.remove(props, ...shown);
    for (const group of [props, ...shown]) group.traverse(node => node.geometry?.dispose());
    person.unpaint();
    this.actor = this.move = null;
  }

  bone(name) { return this.actor.person.object.getObjectByName(PropertyBinding.sanitizeNodeName(name)); }

  /** Đặt người vào tư thế ở một thời điểm; delta là số giây thật cho vải chạy thêm. Dừng ngay trước khung cuối, vì đúng khung cuối thì mixer quay về khung đầu. */
  pose(time, delta = 0) {
    this.actor.mixer.setTime(Math.min(time, this.actor.duration - 0.001));
    this.actor.person.object.updateMatrixWorld(true);
    this.actor.person.update(delta);
  }

  /** Sau đoạn vào thế (lead), tay và chân ở khung cuối có về đúng chỗ khung đầu không. */
  isCyclic() {
    const ends = [this.move.lead ?? 0, this.actor.duration].map(time => {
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
    this.actor.person.object.add(group);
    return group;
  }

  /** Chỉ hiện đường đi của một bước. Đường nào cần tới mới dựng. */
  showTrail(index) {
    const { trails } = this.actor, step = this.move.steps[index];
    if (step) trails[index] ??= this.createTrails(step);
    trails.forEach((group, i) => { group.visible = i === index; });
  }

  /** Điểm giữa người, để máy quay đi theo khi bước ngang. Bài có `travels` thì theo cả khi bước tới, bước lui. */
  middle() {
    const at = new Vector3(), sum = new Vector3();
    for (const name of ['root', 'wrist.L', 'wrist.R']) sum.add(this.bone(name).getWorldPosition(at));
    return { x: sum.x / 3, z: this.move.travels ? sum.z / 3 : 0 };
  }

  /** Khoảng cách vừa đủ để thấy cả người, ở mọi tỉ lệ khung hình. */
  distance(aspect) {
    const { height, width } = this.framing;
    return Math.max(height, width / aspect) / 2 / Math.tan(FIELD * Math.PI / 360) + 0.25;
  }

  place(camera, angle, x, z) {
    const distance = this.distance(camera.aspect);
    camera.position.set(x + Math.sin(angle) * distance, this.framing.y + CAMERA_LIFT, z + Math.cos(angle) * distance);
  }

  look(angle) {
    this.angle = angle;
    this.place(this.camera, angle, this.controls.target.x, this.controls.target.z);
    this.controls.update();
  }

  /** Đưa máy quay êm về khung hình của bài, ở góc cho trước, đi đường ngắn hơn. */
  turnTo(angle, seconds = TURN) {
    const from = this.controls.getAzimuthalAngle();
    const gap = Math.atan2(Math.sin(angle - from), Math.cos(angle - from));
    this.swing = { from, gap, seconds: Math.max(seconds, Math.abs(gap) * SPIN), progress: 0, z: this.controls.target.z - this.middle().z, framing: { ...this.framing } };
  }

  setView(angle) { this.turnedByHand = true; this.turnTo(angle); }

  setStep(index) {
    if (!this.actor) return;
    const step = this.move.steps[index];
    this.stay = null;
    this.step = index;
    this.hold = 0;
    this.time = step ? step.time[0] : 0;
    this.showTrail(index);
    if (!this.turnedByHand) this.turnTo(step?.view ?? this.move.view ?? DEFAULT_VIEW);
  }

  /** Giãn cơ: vào thế của lượt `turn` rồi giữ ở đó, chỉ nhích nhẹ theo hơi thở. Lượt thứ hai là bên kia, nhìn từ phía đối diện. */
  keep(turn) {
    if (!this.actor) return;
    const stay = this.move.hold[turn], view = this.move.view ?? DEFAULT_VIEW;
    this.setStep(-1);
    this.stay = { ...stay, ahead: stay.from - this.move.hold[0].from };
    this.time = stay.from;
    if (!this.turnedByHand) this.turnTo(turn ? -view : view);
  }

  /** Đã chạy hết và đang đứng ở khung cuối. */
  get finished() { return Boolean(this.actor) && this.step < 0 && this.time >= this.actor.duration; }

  /** Bước đang diễn ra khi chạy cả bài. */
  currentStep() {
    if (this.step >= 0) return this.step;
    const time = this.time - (this.stay?.ahead ?? 0); // bên thứ hai làm giống bên thứ nhất, chỉ đổi trái phải
    return Math.max(0, this.move.steps.findLastIndex(step => time >= step.time[0] - 0.05));
  }

  /** layer: 'skin' lớp da một màu, 'muscles' lớp cơ. painted: tô nhóm cơ tác động, chỉ ở lớp cơ. dressed: mặc quần áo, chỉ thấy ở lớp da. */
  showBody(layer, painted = true, dressed = false) {
    if (!this.actor) return;
    const { person } = this.actor;
    person.show(VIEWS[layer]);
    person.wear(dressed);
    if (dressed) dress(person).then(() => { if (this.actor) this.actor.person.wear(isDressed(this.move)); });
    lightStage(this, VIEWS[layer]);
    this.showMuscles(painted && layer !== 'skin');
  }

  showMuscles(on) {
    const { person } = this.actor, { main = [], support = [] } = (on && this.move.muscles) || {};
    person.unpaint();
    for (const id of support) person.paint(id, SUPPORT);
    for (const id of main) person.paint(id, MAIN);
  }

  resize() {
    if (!this.host) return;
    const { clientWidth: width, clientHeight: height } = this.host;
    if (!width || !height) return;
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.setSize(width, height, false);
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    if (this.actor && !this.swing) this.look(this.controls.getAzimuthalAngle());
  }

  advance(delta) {
    const { cyclic, duration } = this.actor;
    const [from, to] = this.step < 0 ? [cyclic ? this.move.lead ?? 0 : 0, duration] : this.move.steps[this.step].time;
    if (this.hold > 0) {
      this.hold -= delta;
      if (this.hold <= 0) { this.time = from; this.onLoop(); }
      return;
    }
    this.time += delta * this.speed;
    if (this.stay) {
      const [start, end] = this.stay.loop;
      if (this.time < start && !this.stay.swing) return;
      this.stay.swing = (this.stay.swing ?? 0) + delta * Math.PI / (end - start); // đưa qua đưa lại êm giữa hai đầu, không nhảy hình
      this.time = start + (end - start) * (1 - Math.cos(this.stay.swing)) / 2;
      return;
    }
    if (this.time < to) return;
    if (this.step < 0 && this.chained) {
      this.time = to;
      this.playing = false;
      this.onEnd();
    } else if (this.step < 0 && cyclic) {
      this.time = from;
      this.onLoop();
    }
    else { this.time = to; this.hold = HOLD; }
  }

  frame(now) {
    if (!this.running) return;
    this.ticket = requestAnimationFrame(this.frame);
    const delta = Math.min(0.05, (now - this.last) / 1000);
    this.last = now;
    if (!this.actor || document.hidden) return;
    const before = this.currentStep();
    if (this.playing) this.advance(delta);
    if (!this.actor) return; // hết bài, onEnd vừa dọn sân khấu
    this.pose(this.time, delta);
    if (this.step < 0 && this.currentStep() !== before) this.onStep(this.currentStep());
    const middle = this.middle(), pace = Math.min(1, delta * 3);
    const shift = new Vector3(middle.x - this.controls.target.x, 0, middle.z - this.controls.target.z).multiplyScalar(pace);
    this.controls.target.add(shift);
    this.camera.position.add(shift);
    if (this.swing) {
      const { from, gap, seconds, z, framing } = this.swing, { target } = this.controls;
      this.swing.progress = Math.min(1, this.swing.progress + delta / seconds);
      const rest = (1 + Math.cos(Math.PI * this.swing.progress)) / 2; // vào êm, ra êm
      for (const key in framing) this.framing[key] = this.move.frame[key] + (framing[key] - this.move.frame[key]) * rest;
      target.set(target.x, this.framing.y, middle.z + z * rest);
      this.place(this.camera, from + gap * (1 - rest), target.x, target.z);
      if (this.swing.progress === 1) this.swing = null;
    }
    this.controls.update();
    this.draw(this.camera);
  }

  draw(camera) {
    this.fill.position.copy(camera.position);
    this.renderer.render(this.scene, camera);
  }

  /** Chụp một hình tĩnh. Chỉ dùng cho tools/pictures.mjs. */
  shoot({ width, height, time, trail = -1, angle, closeup }) {
    const camera = new PerspectiveCamera(FIELD, width / height, 0.05, 40);
    this.showTrail(trail);
    this.pose(time);
    this.actor.person.outfit?.settle();
    if (closeup) {
      const target = this.bone(closeup.bone).getWorldPosition(new Vector3()).add(new Vector3(...closeup.offset));
      camera.position.copy(target).add(new Vector3(...closeup.from));
      camera.lookAt(target);
    } else {
      const { x, z } = this.middle();
      this.place(camera, angle ?? this.move.view ?? DEFAULT_VIEW, x, z);
      camera.lookAt(x, this.move.frame.y, z);
    }
    this.renderer.setPixelRatio(1);
    this.renderer.setSize(width, height, false);
    this.draw(camera);
    return this.canvas;
  }
}
