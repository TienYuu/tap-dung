import { DataTexture, FloatType, MeshDepthMaterial, NearestFilter, Quaternion, RGBADepthPacking, RGBAFormat, Vector3 } from '../../vendor/three.min.js';

// Cách da và cơ đi theo xương. Số liệu theo đỉnh do dung-hinh/giai_phau_co.py tính sẵn trong tệp người mẫu:
// `_tam` tâm xoay, `_co` (số cơ, độ dày bụng cơ, độ căng thẳng của da nách), `_doc` độ dốc của độ dày, `_xuong` và `_nang` bốn xương phụ.
const BELLY = 0.55; // phần dài co giãn được của một cơ, còn lại là gân
const BULGE = 2; // cơ thật chỉ phồng vài mm khi co, tô đậm lên cho dễ thấy
const THINNEST = -0.4, THICKEST = 1; // giới hạn phồng, xẹp, tính theo độ dày bụng cơ
const WIDTH = 256, ROWS = 3; // hàng 0: góc xoay xương, hàng 1: dời chỗ, hàng 2: độ phồng của cơ

const DECLARE = `#include <common>
attribute vec3 _tam;
attribute vec3 _doc;
attribute vec4 _co;
attribute vec4 _xuong;
attribute vec4 _nang;
uniform sampler2D flesh;
uniform vec2 fleshSize; // đơn vị của toạ độ đỉnh (m), độ dày ghi bằng 255 (m)
vec4 fleshTurn;
vec3 fleshPlace, fleshNormal;
float fleshSwell;
vec3 turnBy(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void poseFlesh() {
  float inner = dot(_nang, vec4(1.0)) / 255.0;
  vec4 far = _nang / 255.0 / max(1.0 - inner, 0.01);
  float total = dot(skinWeight, vec4(1.0)) + dot(far, vec4(1.0));
  fleshSwell = _co.x < 254.5 ? texelFetch(flesh, ivec2(int(_co.x + 0.5), 2), 0).x : 0.0;
  vec3 swollen = position * fleshSize.x + normal * (fleshSwell * _co.y / 255.0 * fleshSize.y);
  vec3 center = _tam * fleshSize.x, moved = vec3(0.0), spread = vec3(0.0);
  vec4 turn = vec4(0.0);
  for (int i = 0; i < 8; i++) {
    float weight = (i < 4 ? skinWeight[i] : far[i - 4]) / total;
    if (weight <= 0.0) continue;
    int bone = int((i < 4 ? skinIndex[i] : _xuong[i - 4]) + 0.5);
    vec4 q = texelFetch(flesh, ivec2(bone, 0), 0);
    turn += weight * q;
    vec3 place = texelFetch(flesh, ivec2(bone, 1), 0).xyz;
    moved += weight * (turnBy(q, center) + place);
    spread += weight * (turnBy(q, swollen) + place);
  }
  fleshTurn = normalize(turn);
  fleshPlace = mix(turnBy(fleshTurn, swollen - center) + moved, spread, _co.z / 255.0);
  fleshNormal = turnBy(fleshTurn, normalize(normal - fleshSwell * _doc));
}`;

function dress(material, uniforms, isVisible) {
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `${DECLARE}\n${isVisible ? 'varying float vTense;' : ''}`)
      .replace('#include <skinbase_vertex>', `poseFlesh();\n${isVisible ? 'vTense = fleshSwell * min(_co.y / 90.0, 1.0);' : ''}`)
      .replace('#include <skinnormal_vertex>', 'objectNormal = fleshNormal;')
      .replace('#include <skinning_vertex>', 'transformed = fleshPlace;');
    if (!isVisible) return;
    // Thớ cơ nổi rõ khi co, mờ đi khi bị kéo giãn.
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying float vTense;')
      .replace('#include <normal_fragment_maps>', `
        vec3 grain = texture2D(normalMap, vNormalMapUv).xyz * 2.0 - 1.0;
        grain.xy *= normalScale * clamp(1.0 + 0.45 * vTense, 0.6, 1.5);
        normal = normalize(tbn * grain);`);
  };
  material.customProgramCacheKey = () => `flesh-${isVisible}`;
  material.needsUpdate = true;
}

/** Thịt của người mẫu: giữ khối khi khớp gập, cơ phồng khi ngắn lại và dẹt đi khi bị kéo dài. */
export class Flesh {
  constructor(skin) {
    const { bones, boneInverses } = skin.skeleton;
    const { day: depth, co: muscles } = skin.userData;
    const unit = boneInverses[0].elements[0];
    this.bones = bones.map((bone, i) => ({
      bone, parent: bones.indexOf(bone.parent), turn: new Quaternion(), shift: new Vector3(),
      head: new Vector3().setFromMatrixPosition(boneInverses[i]).negate(),
    }));
    this.muscles = muscles.map(({ ten: name, diem }) => ({
      name,
      points: diem.map(([x, y, z, ...pull]) => {
        const holds = [];
        for (let i = 0; i < pull.length; i += 2) holds.push([this.bones[pull[i]], pull[i + 1]]);
        return { rest: new Vector3(x, y, z), holds };
      }),
    }));
    for (const muscle of this.muscles) muscle.rest = this.lengthOf(muscle);
    this.data = new Float32Array(WIDTH * ROWS * 4);
    this.texture = new DataTexture(this.data, WIDTH, ROWS, RGBAFormat, FloatType);
    this.texture.minFilter = this.texture.magFilter = NearestFilter;
    const uniforms = { flesh: { value: this.texture }, fleshSize: { value: { x: unit, y: depth } } };
    dress(skin.material, uniforms, true);
    skin.customDepthMaterial = new MeshDepthMaterial({ depthPacking: RGBADepthPacking });
    dress(skin.customDepthMaterial, uniforms, false);
  }

  /** Chiều dài đường giữa của một cơ ở tư thế hiện tại. */
  lengthOf({ points }) {
    const last = new Vector3(), now = new Vector3(), held = new Vector3();
    let length = 0;
    points.forEach(({ rest, holds }, i) => {
      let total = 0;
      now.set(0, 0, 0);
      for (const [{ turn, shift }, weight] of holds) {
        now.addScaledVector(held.copy(rest).applyQuaternion(turn).add(shift), weight);
        total += weight;
      }
      now.divideScalar(total);
      if (i) length += now.distanceTo(last);
      last.copy(now);
    });
    return length;
  }

  /** Gọi sau mỗi lần đổi tư thế, khi ma trận của xương đã cập nhật. */
  update() {
    const { data } = this;
    this.bones.forEach((item, i) => {
      const { bone, parent, turn, shift, head } = item;
      turn.setFromRotationMatrix(bone.matrixWorld);
      // Cùng dấu với xương cha, để trộn góc xoay luôn đi đường ngắn.
      if (parent >= 0 && turn.dot(this.bones[parent].turn) < 0) turn.set(-turn.x, -turn.y, -turn.z, -turn.w);
      shift.setFromMatrixPosition(bone.matrixWorld).sub(head.clone().applyQuaternion(turn));
      turn.toArray(data, i * 4);
      shift.toArray(data, (WIDTH + i) * 4);
    });
    this.muscles.forEach((muscle, i) => {
      // Thể tích cơ không đổi: ngắn lại bao nhiêu thì dày lên bấy nhiêu.
      const belly = Math.max(0.4, 1 + (this.lengthOf(muscle) / muscle.rest - 1) / BELLY);
      const swell = (belly ** -0.5 - 1) * BULGE;
      const limit = swell < 0 ? THINNEST : THICKEST;
      data[(WIDTH * 2 + i) * 4] = limit * Math.tanh(swell / limit);
    });
    this.texture.needsUpdate = true;
  }
}
