export function record(previous, result, date = new Date()) {
  if (!['first','second','wrong','peeked','self-ok','self-ng'].includes(result)) {
    throw new Error('無效的作答結果');
  }
  const counts = previous ?? {n: 0, ok: 0, first: 0, peek: 0};
  const last = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Asia/Taipei'}).format(date);
  return {
    n: counts.n + 1,
    ok: counts.ok + Number(['first','second','self-ok'].includes(result)),
    first: counts.first + Number(result === 'first'),
    peek: counts.peek + Number(result === 'peeked'),
    last
  };
}
