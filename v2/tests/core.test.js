import test from 'node:test';
import assert from 'node:assert/strict';
import {attempt} from '../core/engine/judge.js';
import {seeded} from '../core/engine/rng.js';
import {round} from '../core/engine/round.js';
import {keyFor,progressStore} from '../core/storage/store.js';
import {exportProgress,restore} from '../core/storage/backup.js';

const id = 'gy.115-1.kh-g1.l03.c-79cb';
const q = {id:id+'#zhuyin-to-char',type:'single-choice',prompt:{text:'ㄑㄧㄡ'},
  options:['秋','冬','春'].map(text=>({id:text,text})),answer:'秋'};
const card = {id:'zr.115-1.kh-g3.u2.k-root',type:'flashcard',front:{text:'根'},back:{text:'吸水'}};

test('單選答對與防重複送出',()=>{
  const a=attempt(q);
  assert.equal(a.submit('秋'),'first');
  assert.equal(a.submit('秋'),null);
  assert.equal(a.peek(),null);
});
test('單選第一次錯誤停用選項，第二次答對',()=>{
  const a=attempt(q);
  assert.equal(a.submit('春'),null);
  assert.ok(a.disabled('春'));
  assert.equal(a.submit('春'),null);
  assert.equal(a.submit('秋'),'second');
});
test('單選兩次錯誤',()=>{
  const a=attempt(q);
  a.submit('春');
  assert.equal(a.submit('冬'),'wrong');
});
test('看答案立即記錄，後續作答不再計分',()=>{
  const a=attempt(q);
  assert.equal(a.peek(),'peeked');
  assert.equal(a.peek(),null);
  assert.equal(a.submit('秋'),null);
  assert.ok(a.done);
  assert.equal(a.result,'peeked');
});
test('是非題預設一次，可明確允許重試',()=>{
  const binary={...q,type:'true-false',answer:false};
  assert.equal(attempt(binary).submit(true),'wrong');
  const a=attempt({...binary,retry:true});
  a.submit(true);
  assert.equal(a.submit(false),'second');
});
test('閃卡先翻面，自評只記一次，生字卡只瀏覽',()=>{
  const a=attempt(card);
  assert.equal(a.submit(true),null);
  a.flip();
  assert.equal(a.submit(false),'self-ng');
  assert.equal(a.submit(true),null);
  const b=attempt({...card,id:id+'#char-card'});
  b.flip();
  assert.equal(b.submit(true),null);
});
test('拒絕不合法題目、重複 ID 和未知選項',()=>{
  assert.throws(()=>attempt({...q,answer:'夏'}));
  assert.throws(()=>round([q,q],1));
  assert.throws(()=>attempt(q).submit('夏'));
});
test('年級上限、選項洗牌、固定種子、原題不變',()=>{
  const pool=Array.from({length:14},(_,i)=>({...q,id:id+i}));
  const before=JSON.stringify(pool);
  assert.equal(round(pool,1).length,8);
  assert.equal(round(pool,3).length,10);
  assert.deepEqual(round(pool,1,seeded(42)),round(pool,1,seeded(42)));
  assert.equal(JSON.stringify(pool),before);
});
test('題數不足全出，同教材隔開',()=>{
  const a=round([q,{...card,id:id+'#char-card'},card],1,seeded(3));
  assert.equal(a.length,3);
  assert.equal(a[1].id,card.id);
});
class Memory extends Map {
  get length(){return this.size}
  key(i){return [...this.keys()][i]}
  getItem(k){return this.get(k)??null}
  setItem(k,v){if(k===this.fail)throw Error('quota');this.set(k,v)}
  removeItem(k){this.delete(k)}
}
const store=(s,k='kid-a',term='115-1')=>progressStore(s,k,term);
test('重開、跨日與孩子學期隔離',()=>{
  const s=new Memory();
  for(const r of ['first','second','wrong','peeked','self-ok','self-ng'])
    assert.ok(store(s).save(q.id,r,new Date('2026-12-15T16:30Z')).saved);
  assert.deepEqual(store(s).read().q[q.id],{n:6,ok:3,first:1,peek:1,last:'2026-12-16'});
  assert.deepEqual(store(s,'kid-b').read().q,{});
  assert.deepEqual(store(s,'kid-a','115-2').read().q,{});
  assert.equal(store(s,'kid-a','115-2').save(q.id,'first').saved,false);
});
test('拒絕覆蓋損毀紀錄，配額不足可回報',()=>{
  const s=new Memory(), k=keyFor('kid-a','115-1');
  s.set(k,'bad');
  assert.equal(store(s).save(q.id,'first').saved,false);
  assert.equal(s.get(k),'bad');
  s.clear();s.fail=k;
  assert.equal(store(s).save(q.id,'first').saved,false);
});
function source(){
  const s=new Memory();
  store(s).save(q.id,'first');
  store(s,'kid-b').save(card.id,'self-ok');
  s.set('klv2spike:results','private');
  return exportProgress(s);
}
test('備份不含驗證資料，取消不寫入，確認後還原',async()=>{
  const s=new Memory(), json=source();
  assert.ok(!json.includes('private'));
  assert.equal(await restore(s,json,()=>false),false);
  assert.equal(s.size,0);
  assert.ok(await restore(s,json,previous=>Object.keys(JSON.parse(previous).data).length===0));
  assert.deepEqual(JSON.parse(exportProgress(s)).data,JSON.parse(json).data);
});
test('拒絕格式錯誤及非進度欄位，確認期間有更新即停止',async()=>{
  const s=new Memory(), f=JSON.parse(source());
  f.data.foreign={};
  await assert.rejects(restore(s,JSON.stringify(f),()=>true));
  assert.equal(s.size,0);
  await assert.rejects(restore(s,source(),()=>store(s).save(q.id,'wrong').saved));
  assert.equal(store(s).read().q[q.id].ok,0);
});
test('第二筆寫入失敗回復第一筆',async()=>{
  const s=new Memory();
  store(s).save(q.id,'wrong');
  const before=[...s];
  s.fail=keyFor('kid-b','115-1');
  await assert.rejects(restore(s,source(),()=>true),/quota/);
  assert.deepEqual([...s],before);
});
