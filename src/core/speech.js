const synth = globalThis.speechSynthesis;
synth?.getVoices(); // một số trình duyệt chỉ nạp danh sách giọng sau lần gọi đầu

const START_TIMEOUT = 2500;
let current = null; // giữ lại, nếu không trình duyệt có thể dọn mất khi đang đọc

export function stopSpeaking() {
  current = null;
  if (synth?.speaking || synth?.pending) synth.cancel();
}

/** Đọc bằng giọng tiếng Việt có sẵn trên máy. Trả về 'done', 'stopped', 'unsupported' hoặc 'no-voice'. */
export async function speak(text) {
  if (!synth) return 'unsupported';
  const voices = synth.getVoices();
  const voice = voices.find(v => v.lang.toLowerCase().startsWith('vi'));
  if (voices.length && !voice) return 'no-voice';
  // Trên Android, gọi cancel() khi không có gì đang đọc có thể làm mất câu kế tiếp.
  if (synth.speaking || synth.pending) synth.cancel();
  return new Promise(resolve => {
    const mine = new SpeechSynthesisUtterance(text);
    current = mine;
    mine.lang = 'vi-VN';
    if (voice) mine.voice = voice;
    mine.rate = 0.95;
    let started = false;
    mine.onstart = () => { started = true; };
    mine.onend = () => resolve(current === mine ? 'done' : 'stopped');
    mine.onerror = () => resolve(current === mine ? 'no-voice' : 'stopped');
    // Có máy kê tên giọng nhưng chưa tải dữ liệu nên im lặng.
    setTimeout(() => { if (!started) resolve(current === mine ? 'no-voice' : 'stopped'); }, START_TIMEOUT);
    synth.speak(mine);
  });
}
