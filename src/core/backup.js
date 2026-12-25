import { profile, saveProfile } from './profile.js';
import { cleanWorkouts, saveWorkouts, workouts } from './workouts.js';

export const exportBackup = () => JSON.stringify({ app: 'tap-dung', version: 2, profile, workouts }, null, 2);

/** Mở file sao lưu. Bài trong file thay bài cùng mã, bài khác trên máy vẫn giữ. Trả về false nếu máy không cho lưu. */
export function importBackup(text) {
  const data = JSON.parse(text);
  if (data?.app !== 'tap-dung' || !data.profile) throw new Error('Không phải file sao lưu của Tập Đúng');
  const added = cleanWorkouts(data.workouts); // bản 1 chưa có bài tập
  const kept = workouts.filter(item => !added.some(other => other.id === item.id));
  return [saveProfile(data.profile), saveWorkouts([...kept, ...added])].every(Boolean);
}
