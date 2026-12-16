import { shuffle } from './rng.js';
import { validate } from './validate.js';

export function round(questions, grade, random) {
  if (![1, 3].includes(grade)) throw new Error('未知年級');
  const groups = new Map(), ids = new Set();
  for (const q of shuffle(questions, random)) {
    validate(q);
    if (ids.has(q.id)) throw new Error('重複題目 ' + q.id);
    ids.add(q.id);
    const item = q.id.split('#')[0];
    if (!groups.has(item)) groups.set(item, []);
    groups.get(item).push(q);
  }
  const output = [];
  let last;
  while (output.length < Math.min(grade === 1 ? 8 : 10, questions.length)) {
    // 優先消耗剩餘題數最多的教材，避免最後只剩同組。
    const next = [...groups].filter(([id, qs]) => id !== last && qs.length)
      .sort((a, b) => b[1].length - a[1].length)[0];
    if (!next) throw new Error('題庫無法隔開同教材的題目');
    last = next[0];
    const q = next[1].pop();
    output.push(q.options ? {...q, options: shuffle(q.options, random)} : {...q});
  }
  return output;
}
