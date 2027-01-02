import { cardio, cleanCardio, saveCardio } from './cardio.js';
import { cleanFood, food, saveFood } from './food.js';
import { cleanJournal, journal, saveJournal } from './journal.js';
import { profile, saveProfile } from './profile.js';
import { saveSchedule, schedule } from './schedule.js';
import { cleanWorkouts, saveWorkouts, workouts } from './workouts.js';

export const exportBackup = () => JSON.stringify({ app: 'tap-dung', version: 5, profile, workouts, journal, schedule, cardio, food }, null, 2);

/** Mở file sao lưu. Bài và buổi tập trong file thay cái cùng mã, cái khác trên máy vẫn giữ. Lịch tuần thì thay cả. Trả về false nếu máy không cho lưu. */
export function importBackup(text) {
  const data = JSON.parse(text);
  if (data?.app !== 'tap-dung' || !data.profile) throw new Error('Không phải file sao lưu của Tập Đúng');
  const added = cleanWorkouts(data.workouts); // bản 1 chưa có bài tập
  const kept = workouts.filter(item => !added.some(other => other.id === item.id));
  const past = cleanJournal(data.journal); // bản 2 chưa có nhật ký và lịch
  const keptPast = journal.filter(item => !past.some(other => other.id === item.id));
  const active = cleanCardio(data.cardio); // bản 3 chưa có đi bộ, chạy, đạp xe
  const keptActive = cardio.filter(item => !active.some(other => other.id === item.id));
  const labels = cleanFood(data.food).products; // bản 4 chưa có nhãn thực phẩm
  const keptLabels = food.products.filter(item => !labels.some(other => other.id === item.id));
  return [saveProfile(data.profile), saveWorkouts([...kept, ...added]), saveJournal([...keptPast, ...past]), saveCardio([...keptActive, ...active]), saveFood({ products: [...keptLabels, ...labels] }), !data.schedule || saveSchedule(data.schedule)].every(Boolean);
}
