const KEY = 'tap-dung-ho-so';
const EMPTY = { sex: 'male', birthYear: null, height: null, activity: 'light', goal: 'keep', minutes: 30, waist: null, pulse: null, issues: [], note: '', weights: [] };

/** Chỗ cần giữ gìn. Bài có mã trùng sẽ hiện lời nhắc. */
export const ISSUES = [
  { id: 'back', name: 'Đau lưng' }, { id: 'shoulder', name: 'Đau vai' }, { id: 'elbow', name: 'Đau khuỷu, cổ tay' },
  { id: 'knee', name: 'Đau gối' }, { id: 'pressure', name: 'Huyết áp cao' }, { id: 'balance', name: 'Dễ mất thăng bằng' },
];

const isNumber = value => typeof value === 'number' && Number.isFinite(value);

/** Chỉ giữ những trường đúng kiểu, để file sao lưu hỏng không làm hỏng app. */
function clean(raw) {
  const data = raw && typeof raw === 'object' ? raw : {};
  const profile = { ...EMPTY };
  if (['male', 'female'].includes(data.sex)) profile.sex = data.sex;
  for (const key of ['birthYear', 'height', 'minutes', 'waist', 'pulse']) if (isNumber(data[key])) profile[key] = data[key];
  if (['sedentary', 'light', 'moderate', 'high'].includes(data.activity)) profile.activity = data.activity;
  if (['lose', 'keep', 'gain'].includes(data.goal)) profile.goal = data.goal;
  if (Array.isArray(data.issues)) profile.issues = ISSUES.map(issue => issue.id).filter(id => data.issues.includes(id));
  if (typeof data.note === 'string') profile.note = data.note.slice(0, 2000);
  if (Array.isArray(data.weights)) {
    profile.weights = data.weights.filter(item => /^\d{4}-\d{2}-\d{2}$/.test(item?.date) && isNumber(item.kg) && item.kg > 0)
      .map(({ date, kg }) => ({ date, kg })).sort((a, b) => a.date.localeCompare(b.date));
  }
  return profile;
}

function read() {
  try { return clean(JSON.parse(localStorage.getItem(KEY))); } catch { return clean(null); }
}

export let profile = read();

/** Tên những chỗ đau có ghi trong hồ sơ mà động tác này dồn lực vào. */
export const worriesOf = move => ISSUES.filter(issue => profile.issues.includes(issue.id) && move.avoid?.includes(issue.id)).map(issue => issue.name.toLowerCase());

/** Trả về false nếu máy không cho lưu. */
export function saveProfile(changes) {
  profile = clean({ ...profile, ...changes });
  try { localStorage.setItem(KEY, JSON.stringify(profile)); return true; } catch { return false; }
}

/** Ngày theo giờ trên máy, không phải giờ quốc tế. */
export function today(now = new Date()) {
  return [now.getFullYear(), now.getMonth() + 1, now.getDate()].map(part => String(part).padStart(2, '0')).join('-');
}

/** Mỗi ngày giữ một số cân, nhập lại thì thay số cũ. */
export const saveWeight = (kg, date = today()) => saveProfile({ weights: [...profile.weights.filter(item => item.date !== date), { date, kg }] });
export const removeWeight = date => saveProfile({ weights: profile.weights.filter(item => item.date !== date) });
export const currentWeight = () => profile.weights.at(-1)?.kg ?? null;
