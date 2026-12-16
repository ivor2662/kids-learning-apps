import * as choice from '../types/choice.js';
import * as binary from '../types/true-false.js';
import { browseOnly } from '../types/flashcard.js';
import { validate } from './validate.js';

// 每題獨立狀態。只在首次確定結果時傳回非空字串，供呼叫端存檔。
export function attempt(q) {
  validate(q);
  const flash = q.type === 'flashcard';
  let done = false, flipped = false, result = null;
  const rejected = new Set();
  function finish(value) {
    result = value;
    return value;
  }
  return {
    get done() { return done; },
    get result() { return result; },
    get flipped() { return flipped; },
    disabled(value) { return done || rejected.has(value); },
    flip() {
      if (flash && !done) flipped = !flipped;
    },
    peek() {
      if (flash || done || result) return null;
      return finish('peeked');
    },
    submit(value) {
      if (done || rejected.has(value)) return null;
      if (flash) {
        if (!flipped || browseOnly(q)) return null;
        if (typeof value !== 'boolean') throw new Error('自評需要布林值');
        done = true;
        return finish(value ? 'self-ok' : 'self-ng');
      }
      const single = q.type === 'single-choice';
      const correct = (single ? choice : binary).judge(q, value);
      if (!correct && !rejected.size && (q.retry ?? single)) {
        rejected.add(value);
        return null;
      }
      done = true;
      if (result) return null;
      return finish(correct ? (rejected.size ? 'second' : 'first') : 'wrong');
    }
  };
}
