let audio = null;

/** Một tiếng bíp ngắn. Trình duyệt chỉ cho phát sau khi người dùng đã chạm vào trang. */
export function beep(high = false) {
  try {
    audio ??= new AudioContext();
    if (audio.state === 'suspended') audio.resume();
    const tone = audio.createOscillator(), volume = audio.createGain(), start = audio.currentTime, length = high ? 0.45 : 0.14;
    tone.frequency.value = high ? 1175 : 784;
    volume.gain.setValueAtTime(0.25, start);
    volume.gain.exponentialRampToValueAtTime(0.001, start + length);
    tone.connect(volume).connect(audio.destination);
    tone.start(start);
    tone.stop(start + length);
  } catch { /* máy không có Web Audio */ }
}

export const buzz = () => navigator.vibrate?.(200);

/** Giữ màn hình sáng cho tới khi gọi hàm trả về. */
export function keepAwake() {
  let lock = null, wanted = true;
  const ask = async () => {
    if (!wanted || document.hidden) return;
    try {
      lock = await navigator.wakeLock.request('screen');
      if (!wanted) lock.release();
    } catch { /* máy không hỗ trợ hoặc đang tiết kiệm pin */ }
  };
  document.addEventListener('visibilitychange', ask); // trình duyệt tự nhả khoá khi app bị ẩn
  ask();
  return () => {
    wanted = false;
    document.removeEventListener('visibilitychange', ask);
    lock?.release().catch(() => {});
  };
}
