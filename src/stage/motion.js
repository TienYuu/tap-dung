import { AnimationClip, PropertyBinding, QuaternionKeyframeTrack, VectorKeyframeTrack } from '../../vendor/three.min.js';

const nodeName = name => PropertyBinding.sanitizeNodeName(name);

/**
 * Đọc tệp chuyển động do dung-hinh/xuat_app.py ghi:
 * u32 độ dài phần đầu, JSON phần đầu, vị trí khớp gốc (f32), góc xoay từng xương (i16), vị trí và góc xoay dụng cụ (f32).
 */
export function readMotion(buffer) {
  const length = new DataView(buffer).getUint32(0, true);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, length)));
  const { frames, bones, props } = head;
  let offset = 4 + length;
  const root = new Float32Array(buffer, offset, frames * 3);
  offset += root.byteLength;
  const turns = new Int16Array(buffer, offset, frames * bones.length * 4);
  offset += turns.byteLength;
  const propData = new Float32Array(buffer.slice(offset, offset + frames * props * 28));
  return { ...head, root, turns, propData, duration: (frames - 1) / head.fps };
}

/** Tạo đoạn chuyển động cho AnimationMixer. Dụng cụ là các nút tên prop0, prop1... */
export function createClip(motion) {
  const { fps, frames, bones, still, turns, props, propData } = motion;
  const times = Float32Array.from({ length: frames }, (_, i) => i / fps);
  const tracks = [new VectorKeyframeTrack(`${nodeName('root')}.position`, times, motion.root)];
  bones.forEach((bone, b) => {
    const values = new Float32Array(frames * 4);
    for (let f = 0; f < frames; f++) for (let k = 0; k < 4; k++) values[f * 4 + k] = turns[(f * bones.length + b) * 4 + k] / 32767;
    tracks.push(new QuaternionKeyframeTrack(`${nodeName(bone)}.quaternion`, times, values));
  });
  for (const [bone, turn] of Object.entries(still)) tracks.push(new QuaternionKeyframeTrack(`${nodeName(bone)}.quaternion`, [0], turn));
  for (let p = 0; p < props; p++) {
    const place = new Float32Array(frames * 3), turn = new Float32Array(frames * 4);
    for (let f = 0; f < frames; f++) {
      const at = (f * props + p) * 7;
      place.set(propData.subarray(at, at + 3), f * 3);
      turn.set(propData.subarray(at + 3, at + 7), f * 4);
    }
    tracks.push(new VectorKeyframeTrack(`prop${p}.position`, times, place), new QuaternionKeyframeTrack(`prop${p}.quaternion`, times, turn));
  }
  return new AnimationClip('move', motion.duration, tracks);
}
