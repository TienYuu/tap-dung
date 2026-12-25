const KEY = 'tap-dung-dang-tap';
const READY = 10, READY_AGAIN = 5; // giây chuẩn bị trước hiệp đầu, và khi quay lại hoặc bỏ qua
const KEEP = 3 * 3600 * 1000; // sau từng này thì không hỏi tập tiếp nữa

/**
 * Một buổi tập, đi lần lượt qua các hiệp trong `sets` (xem setsOf ở workouts.js).
 * phase: 'ready' chuẩn bị, 'work' đang tập, 'rest' nghỉ trước hiệp `index`, 'done' xong.
 * left: số giây còn lại, null là chờ người tập bấm xong.
 */
export class Session {
  constructor(sets, { index = 0, done = 0, spent = 0 } = {}) {
    Object.assign(this, { sets, index, done, spent, paused: false });
    this.enter('ready', index ? READY_AGAIN : READY);
  }

  get current() { return this.sets[this.index]; }

  enter(phase, left) {
    this.phase = phase;
    this.left = left;
  }

  work() { this.enter('work', this.current.kind === 'time' ? this.current.amount : null); }

  /** Cho thời gian trôi. Trả về true nếu vừa sang pha khác. Mỗi lần chỉ sang một pha, nên máy ngủ quên cũng không nhảy cóc. */
  tick(seconds) {
    if (this.paused || this.phase === 'done') return false;
    this.spent += Math.min(seconds, this.left ?? seconds);
    if (this.left === null) return false;
    this.left -= seconds;
    if (this.left > 0) return false;
    this.next();
    return true;
  }

  /** Xong pha hiện tại, sang pha kế. */
  next() {
    if (this.phase !== 'work') { if (this.phase !== 'done') this.work(); return; }
    this.done = Math.min(this.sets.length, this.done + 1);
    const { rest } = this.current;
    if (this.index === this.sets.length - 1) this.enter('done', null);
    else {
      this.index++;
      if (rest) this.enter('rest', rest); else this.work();
    }
  }

  /** Tới hoặc lui một hiệp mà không tính là đã tập. Bỏ qua hiệp cuối thì xong bài. */
  jump(by) {
    if (this.index + by >= this.sets.length) { this.enter('done', null); return; }
    this.index = Math.max(0, this.index + by);
    this.enter('ready', READY_AGAIN);
  }

  extend(seconds) { if (this.left !== null) this.left += seconds; }
}

/** Nhớ buổi tập đang dở, để lỡ thoát app thì tập tiếp được. */
export function keepSession(id, session, now = Date.now()) {
  try {
    if (session.phase === 'done') localStorage.removeItem(KEY);
    else localStorage.setItem(KEY, JSON.stringify({ id, index: session.index, done: session.done, spent: Math.round(session.spent), total: session.sets.length, at: now }));
  } catch { /* không lưu được thì chỉ mất phần tập tiếp */ }
}

/** Buổi tập dở của bài này, hoặc null. total: số hiệp hiện có, khác lúc trước nghĩa là bài đã sửa. */
export function unfinished(id, total, now = Date.now()) {
  try {
    const kept = JSON.parse(localStorage.getItem(KEY));
    const fits = kept?.id === id && kept.total === total && now - kept.at < KEEP && kept.index < total && (kept.index > 0 || kept.done > 0);
    return fits ? { index: kept.index, done: kept.done, spent: kept.spent } : null;
  } catch { return null; }
}

export function dropSession() {
  try { localStorage.removeItem(KEY); } catch { /* không có gì để xoá */ }
}
