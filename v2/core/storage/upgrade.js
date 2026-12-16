import { questionId } from '../engine/validate.js';

export function object(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

export function upgrade(data, semester) {
  if (!object(data) || data.v !== 1 || !object(data.q) || !object(data.mistakes)) {
    throw new Error('不支援的進度格式或版本');
  }
  if (Object.keys(data.mistakes).length) throw new Error('P0 尚不支援錯題本');
  for (const [id, entry] of Object.entries(data.q)) {
    if (!questionId.test(id) || id.split('.')[1] !== semester || !object(entry)) {
      throw new Error('題目與學期不符');
    }
    const {n, ok, first, peek, last} = entry;
    if (![n, ok, first, peek].every(x => Number.isSafeInteger(x) && x >= 0) ||
        first > ok || ok + peek > n || typeof last !== 'string' ||
        !/^\d{4}-\d{2}-\d{2}$/.test(last) || !Number.isFinite(Date.parse(last)) ||
        new Date(last).toISOString().slice(0, 10) !== last) {
      throw new Error('進度計數或日期錯誤');
    }
  }
  return data;
}
