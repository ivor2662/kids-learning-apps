import { object, upgrade } from './upgrade.js';

const keyPattern = /^klv2:p:kid-[ab]:(\d{3}-[12])$/;

function checked(key, value) {
  const match = keyPattern.exec(key);
  if (!match) throw new Error('非學習進度欄位');
  return upgrade(value, match[1]);
}

export function exportProgress(storage) {
  const data = {};
  for (let i = 0; i < storage.length; i++) {
    const key = storage.key(i);
    if (keyPattern.test(key)) data[key] = checked(key, JSON.parse(storage.getItem(key)));
  }
  return JSON.stringify({app: 'kids-learning-v2', v: 1, exportedAt: new Date().toISOString(), data});
}

// 只覆蓋備份明列的進度。家長區完成備份並取得確認後才可寫入。
export async function restore(storage, json, confirmWithBackup) {
  const file = JSON.parse(json);
  if (file?.app !== 'kids-learning-v2' || file.v !== 1 || file.spike ||
      !object(file.data) || !Object.keys(file.data).length ||
      !Number.isFinite(Date.parse(file.exportedAt))) throw new Error('無效備份');
  const plan = Object.entries(file.data).map(([key, value]) => ({
    key, value: JSON.stringify(checked(key, value)), before: storage.getItem(key)
  }));
  if (await confirmWithBackup(exportProgress(storage), plan.map(p => p.key)) !== true) return false;
  if (plan.some(p => storage.getItem(p.key) !== p.before)) throw new Error('進度已變更，請重新確認');
  const written = [];
  try {
    for (const step of plan) {
      storage.setItem(step.key, step.value);
      written.push(step);
    }
  } catch (error) {
    for (const {key, before} of written.reverse()) {
      if (before === null) storage.removeItem(key);
      else storage.setItem(key, before);
    }
    throw error;
  }
  return true;
}
