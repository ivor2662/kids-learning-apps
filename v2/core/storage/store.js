import { record } from '../engine/progress.js';
import { upgrade } from './upgrade.js';

export function keyFor(kid, semester) {
  if (!['kid-a', 'kid-b'].includes(kid) || !/^\d{3}-[12]$/.test(semester)) {
    throw new Error('孩子或學期無效');
  }
  return 'klv2:p:' + kid + ':' + semester;
}

export function progressStore(storage, kid, semester) {
  const key = keyFor(kid, semester);
  function read() {
    const raw = storage.getItem(key);
    return raw === null ? {v: 1, q: {}, mistakes: {}} : upgrade(JSON.parse(raw), semester);
  }
  return {
    read,
    save(id, result, date) {
      try {
        const data = read();
        data.q[id] = record(data.q[id], result, date);
        storage.setItem(key, JSON.stringify(upgrade(data, semester)));
        return {saved: true};
      } catch (error) {
        return {saved: false, error};
      }
    }
  };
}
