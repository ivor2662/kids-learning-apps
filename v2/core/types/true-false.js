export function validate(q) {
  return typeof q.answer === 'boolean';
}

export function judge(q, value) {
  if (typeof value !== 'boolean') throw new Error('是非題需要布林值');
  return q.answer === value;
}
