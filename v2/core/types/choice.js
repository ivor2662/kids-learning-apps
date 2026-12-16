export function validate(q) {
  const opts = q.options;
  return Array.isArray(opts) && opts.length >= 2 && opts.length <= 4 &&
    opts.every(o => typeof o?.id === 'string' && o.id.trim() && (o.text || o.image)) &&
    new Set(opts.map(o => o.id)).size === opts.length &&
    opts.some(o => o.id === q.answer);
}

export function judge(q, value) {
  if (!q.options.some(o => o.id === value)) throw new Error('未知選項');
  return value === q.answer;
}
