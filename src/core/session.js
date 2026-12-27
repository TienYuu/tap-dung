const KEY = 'tap-dung-dang-tap';
const READY = 10, READY_AGAIN = 5; // giây chuẩn bị trước hiệp đầu, và khi quay lại hoặc bỏ qua
const KEEP = 3 * 3600 * 1000; // sau từng này thì không hỏi tập tiếp nữa

/**
 * Một buổi tập, đi lần lượt qua các hiệp trong `sets` (xem setsOf ở workouts.js).
 * phase: 'ready' chuẩn bị, 'work' đang tập, 'rest' nghỉ trước hiệp `index`, 'done' xong.
 * left: số giây còn lại, null là chờ người tập bấm xong.
 * Hiệp có `part` là khởi động hay giãn cơ (xem warmup.js): không tính vào số hiệp đã tập và không ghi nhật ký.
 * log: số đã làm của từng hiệp, { amount, kg }, hiệp chưa tập thì trống. entry: mã buổi này trong nhật ký.
 */
export class Session {
  constructor(sets, { index = 0, spent = 0, log = [], entry = Date.now().toString(36), lastKg = () => null } = {}) {
    Object.assign(this, { sets, index, spent, log, entry, lastKg, paused: false });
    this.enter('ready', index ? READY_AGAIN : READY);
  }

  get current() { return this.sets[this.index]; }
  /** Số hiệp đã tập và số hiệp cả bài, không kể khởi động và giãn cơ. */
  get done() { return this.log.filter((set, i) => set?.amount && !this.sets[i].part).length; }
  get total() { return this.sets.filter(set => !set.part).length; }

  /** Mức tạ điền sẵn cho hiệp hiện tại: hiệp gần nhất của cùng động tác trong buổi này, chưa có thì hỏi lastKg(mã) về buổi trước. */
  get usualKg() {
    for (let i = this.index - 1; i >= 0; i--) if (this.log[i] && this.sets[i].move === this.current.move) return this.log[i].kg;
    return this.lastKg(this.current.move);
  }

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

  /** Xong pha hiện tại, sang pha kế. done: số đã làm nếu khác số đặt ra, và mức tạ. */
  next(done = {}) {
    if (this.phase !== 'work') { if (this.phase !== 'done') this.work(); return; }
    const { rest, amount } = this.current;
    this.log[this.index] = { amount, kg: this.usualKg, ...done };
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

  /** Bỏ phần khởi động hay giãn cơ đang tập: sang hiệp đầu của phần sau, không còn phần nào thì xong bài. */
  skipPart() {
    const { part } = this.current, next = this.sets.findIndex((set, i) => i > this.index && set.part !== part);
    this.jump((next < 0 ? this.sets.length : next) - this.index);
  }

  extend(seconds) { if (this.left !== null) this.left += seconds; }
}

/** Nhớ buổi tập đang dở, để lỡ thoát app thì tập tiếp được. */
export function keepSession(id, session, now = Date.now()) {
  try {
    if (session.phase === 'done') localStorage.removeItem(KEY);
    else localStorage.setItem(KEY, JSON.stringify({ id, entry: session.entry, index: session.index, log: Array.from(session.log, set => set ?? null), spent: Math.round(session.spent), total: session.sets.length, at: now }));
  } catch { /* không lưu được thì chỉ mất phần tập tiếp */ }
}

/** Buổi tập dở của bài này, hoặc null. total: số hiệp hiện có, khác lúc trước nghĩa là bài đã sửa. */
export function unfinished(id, total, now = Date.now()) {
  try {
    const kept = JSON.parse(localStorage.getItem(KEY));
    const fits = kept?.id === id && kept.total === total && now - kept.at < KEEP && kept.index < total && (kept.index > 0 || kept.log?.length > 0);
    return fits ? { index: kept.index, spent: kept.spent, log: kept.log, entry: kept.entry } : null; // buổi giữ từ bản app cũ chưa có log và entry
  } catch { return null; }
}

/** entry: chỉ xoá khi buổi đang dở đúng là buổi này trong nhật ký. */
export function dropSession(entry) {
  try { if (!entry || JSON.parse(localStorage.getItem(KEY))?.entry === entry) localStorage.removeItem(KEY); } catch { /* không có gì để xoá */ }
}
