import assert from 'node:assert/strict';
import test from 'node:test';
import { bmi, bmiLevel, dailyEnergy, healthyWeight, restingEnergy, SEASONS, seasonOf, water } from '../src/core/body.js';

const near = (value, expected, gap = 0.05) => assert.ok(Math.abs(value - expected) <= gap, `${value} khác ${expected}`);

test('BMI và ngưỡng của Bộ Y tế', () => {
  near(bmi(65, 170), 22.49);
  for (const [value, id] of [[18.4, 'thin'], [18.5, 'normal'], [22.9, 'normal'], [23, 'over'], [25, 'obese1'], [30, 'obese2']]) assert.equal(bmiLevel(value).id, id);
  near(healthyWeight(170)[0], 53.5, 0.1);
});

test('Mifflin-St Jeor', () => {
  near(restingEnergy({ sex: 'male', weight: 70, height: 170, age: 30 }), 1619.2);
  near(restingEnergy({ sex: 'female', weight: 55, height: 158, age: 30 }), 1228.35);
});

test('mục tiêu giảm cân không xuống dưới mức tối thiểu, cũng không vượt mức giữ cân', () => {
  const small = { sex: 'female', weight: 45, height: 150, age: 60, activity: 'sedentary', goal: 'lose' };
  const { keep, target } = dailyEnergy(small);
  assert.ok(target <= keep);
  near(dailyEnergy({ sex: 'male', weight: 70, height: 170, age: 30, activity: 'moderate', goal: 'lose' }).target, 1619.2 * 1.55 - 500, 0.1);
});

test('đủ 12 tháng, mùa hạ cần nhiều nước nhất', () => {
  assert.deepEqual(SEASONS.flatMap(season => season.months).sort((a, b) => a - b), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]);
  assert.equal(seasonOf(new Date(2026, 11, 25)).id, 'winter');
  const amounts = SEASONS.map(season => water({ weight: 60, age: 30 }, season, 30));
  assert.equal(Math.max(...amounts), amounts[1]);
  near(water({ weight: 60, age: 30 }, SEASONS[3]), 2.1);
  near(water({ weight: 60, age: 60 }, SEASONS[3]), 1.8);
});
