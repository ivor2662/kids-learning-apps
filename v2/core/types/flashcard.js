export function validate(q) {
  return Boolean((q.front?.text || q.front?.image) && (q.back?.text || q.back?.image));
}

export function browseOnly(q) {
  return q.id.endsWith('#char-card');
}
