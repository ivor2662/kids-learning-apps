import * as choice from '../types/choice.js';
import * as binary from '../types/true-false.js';
import * as card from '../types/flashcard.js';

export const questionId = /^[a-z]{2}\.\d{3}-[12]\.[a-z]{2}-g[1-6]\.[a-z0-9-]+(\.[a-z]-[a-z0-9-]+)?(#[a-z0-9-]+)?$/;

export function validate(q) {
  if (typeof q?.id !== 'string' || !questionId.test(q.id)) throw new Error('缺少題目 ID');
  if (q.retry !== undefined && typeof q.retry !== 'boolean') throw new Error('retry 格式錯誤');
  const prompt = q.prompt?.text || q.prompt?.image;
  switch (q.type) {
    case 'single-choice': if (prompt && choice.validate(q)) return; break;
    case 'true-false': if (prompt && binary.validate(q)) return; break;
    case 'flashcard': if (card.validate(q)) return; break;
  }
  throw new Error('無效的 P0 題目 ' + q.id);
}
