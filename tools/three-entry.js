// Những phần của three.js mà app dùng. Gộp lại bằng lệnh ghi trong PROJECT_NOTES.md, mục Thư viện ngoài.
export {
  ACESFilmicToneMapping, AnimationMixer, BoxGeometry, CatmullRomCurve3, CircleGeometry,
  ConeGeometry, CylinderGeometry, DirectionalLight, Group, Mesh, MeshBasicMaterial,   MeshStandardMaterial, Object3D,
  PCFShadowMap, PerspectiveCamera, PMREMGenerator, PropertyBinding, Quaternion, Scene,
  ShadowMaterial, TorusGeometry, TubeGeometry, Vector3, WebGLRenderer,
} from 'three';
export { OrbitControls } from 'three/addons/controls/OrbitControls.js';
export { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
// Người mẫu và cách đọc chuyển động: kho TienYuu/nguoi-mau-3d.
export { createClip, lightStage, parseFigure, readMotion, unpack } from 'nguoi-mau-3d';
// Quy chuẩn chuyển động: dùng khi kiểm thử (tests/motion.test.mjs, tests/technique.test.mjs).
export { checkMotion, checkTechnique, Skeleton, TECHNIQUE } from 'nguoi-mau-3d';
