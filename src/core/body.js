// Công thức sức khoẻ. Chỉ tính toán, không biết gì về giao diện. Áp dụng cho người từ 19 tuổi.

/** Ngưỡng BMI cho người châu Á trưởng thành, theo hướng dẫn của Bộ Y tế (Quyết định 2892/QĐ-BYT, 2022). */
export const BMI_LEVELS = [
  { id: 'thin', name: 'Thiếu cân', from: 0 },
  { id: 'normal', name: 'Bình thường', from: 18.5 },
  { id: 'over', name: 'Thừa cân', from: 23 },
  { id: 'obese1', name: 'Béo phì độ 1', from: 25 },
  { id: 'obese2', name: 'Béo phì độ 2', from: 30 },
];

export const ACTIVITY = [
  { id: 'sedentary', name: 'Ít vận động, ngồi là chính', factor: 1.2 },
  { id: 'light', name: 'Tập nhẹ 1 đến 3 buổi mỗi tuần', factor: 1.375 },
  { id: 'moderate', name: 'Tập vừa 3 đến 5 buổi mỗi tuần', factor: 1.55 },
  { id: 'high', name: 'Tập nặng 6 đến 7 buổi mỗi tuần', factor: 1.725 },
];

export const GOALS = [
  { id: 'lose', name: 'Giảm cân', change: -500, protein: [1.6, 2.2] },
  { id: 'keep', name: 'Giữ cân', change: 0, protein: [1.2, 1.6] },
  { id: 'gain', name: 'Tăng cơ', change: 250, protein: [1.6, 2.2] },
];

/** Năng lượng tiêu hao theo Compendium of Physical Activities 2024 (MET). */
export const WORKOUTS = [
  { id: 'qigong', name: 'Dưỡng sinh, thái cực quyền', met: 3.3 },
  { id: 'light', name: 'Calisthenics vừa sức', met: 3.8 },
  { id: 'hard', name: 'Calisthenics nặng, nghỉ ít', met: 7.5 },
];

/**
 * Bốn mùa ở Hà Nội. Nhiệt độ là khoảng trung bình đêm và ngày, giai đoạn 1991 tới 2020.
 * extra (phần nước tăng thêm so với mùa đông) là ước tính của app, chưa có bảng chính thức theo mùa.
 * sweat: lít nước bù cho mỗi giờ tập.
 */
export const SEASONS = [
  { id: 'spring', name: 'Xuân', months: [3, 4], range: 'tháng 3 đến 4', warmth: '19 đến 28°C', extra: 0.05, sweat: 0.5 },
  { id: 'summer', name: 'Hạ', months: [5, 6, 7, 8, 9], range: 'tháng 5 đến 9', warmth: '24 đến 34°C', extra: 0.25, sweat: 0.8 },
  { id: 'autumn', name: 'Thu', months: [10, 11], range: 'tháng 10 đến 11', warmth: '19 đến 30°C', extra: 0.1, sweat: 0.5 },
  { id: 'winter', name: 'Đông', months: [12, 1, 2], range: 'tháng 12 đến 2', warmth: '15 đến 22°C', extra: 0, sweat: 0.4 },
];

const MIN_ENERGY = { male: 1500, female: 1200 };
const WAIST_LIMIT = { male: 90, female: 80 };

export const ageFrom = (birthYear, now = new Date()) => now.getFullYear() - birthYear;
export const bmi = (weight, height) => weight / (height / 100) ** 2;
export const bmiLevel = value => BMI_LEVELS.findLast(level => value >= level.from);
/** Khoảng cân nặng có BMI bình thường. */
export const healthyWeight = height => [18.5, 22.9].map(value => value * (height / 100) ** 2);

/** Năng lượng lúc nghỉ, công thức Mifflin-St Jeor (kcal mỗi ngày). */
export const restingEnergy = ({ sex, weight, height, age }) => 9.99 * weight + 6.25 * height - 4.92 * age + (sex === 'male' ? 5 : -161);

export function dailyEnergy(person) {
  const rest = restingEnergy(person);
  const keep = rest * ACTIVITY.find(item => item.id === person.activity).factor;
  const goal = GOALS.find(item => item.id === person.goal);
  const target = goal.change < 0 ? Math.max(keep + goal.change, MIN_ENERGY[person.sex]) : keep + goal.change;
  return { rest, keep, target: Math.min(target, keep + Math.max(0, goal.change)), protein: goal.protein.map(gram => gram * person.weight) };
}

export const workoutEnergy = (met, weight, minutes) => met * weight * minutes / 60;

/** Lít nước mỗi ngày, tính cả canh, trà, sữa. Nền 35 ml/kg, từ 55 tuổi là 30 ml/kg. */
export function water({ weight, age }, season, minutes = 0) {
  const base = weight * (age >= 55 ? 30 : 35) / 1000;
  return base * (1 + season.extra) + season.sweat * minutes / 60;
}

export const seasonOf = (date = new Date()) => SEASONS.find(season => season.months.includes(date.getMonth() + 1));
export const waistIsHigh = (waist, sex) => waist >= WAIST_LIMIT[sex];
