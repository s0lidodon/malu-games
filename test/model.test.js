import test from 'node:test';
import assert from 'node:assert/strict';
import {baseQuestions,questions,games,recommend,searchGames,eligibleOffers} from '../dist/model.js';
const a={platform:['Windows PC'],payment:['一次性购买','免费游玩','订阅'],social:['无所谓'],genre:['探索冒险','动作战斗','策略'],challenge:'适度挑战',control:'规划决策',session:'30–60 分钟',exclude:['无'],budget:'不限'};
test('exactly 200 distinct sourced games with documented offers',()=>{
 assert.equal(games.length,200);assert.equal(new Set(games.map(g=>g.id)).size,200);assert.equal(new Set(games.map(g=>g.title)).size,200);
 assert.equal(games.filter(g=>g.group==='PC').length,150);assert.equal(games.filter(g=>g.group==='手游').length,50);
 for(const g of games){assert.equal(g.status,'sourced');assert.ok(g.sources.length);assert.ok(g.offers.length);assert.ok(g.genres.length);assert.equal(g.assessment.kind,'editorial');assert.ok(!g.id.startsWith('demo-'));for(const o of g.offers){assert.ok(o.url.startsWith('https://'));assert.ok(o.checkedAt);assert.ok(o.price===null||Number.isFinite(o.price));assert.ok(g.platforms.includes(o.platform));}}
});
test('15 base questions and at most four relevant follow-ups',()=>{assert.equal(baseQuestions.length,15);assert.equal(questions({...a,growth:'长期养成经营',social:['朋友合作']}).length,19);assert.equal(questions({...a,genre:['休闲']}).length,15);});
test('Chinese, English, aliases and normalized case resolve real games',()=>{assert.equal(searchGames('星露谷')[0].id,'steam-413150');assert.ok(searchGames('hAdEs').some(g=>g.id==='steam-1145360'));assert.equal(searchGames('老头环')[0].id,'steam-1245620');assert.ok(searchGames('王者荣耀').some(g=>g.id==='mobile-989673964'));assert.equal(searchGames('不存在的游戏xyz').length,0);});
test('platform/payment/budget and exclusions are applied to the SAME offer',()=>{
 const fixture={...games[0],offers:[{platform:'Windows PC',payment:'一次性购买',price:100,currency:'CNY'},{platform:'iPhone / iPad',payment:'一次性购买',price:10,currency:'CNY'}]};
 assert.equal(eligibleOffers(fixture,{platform:['Windows PC'],payment:['一次性购买'],budget:'30'}).length,0);
 assert.equal(eligibleOffers(fixture,{platform:['iPhone / iPad'],payment:['一次性购买'],budget:'30'}).length,1);
});
test('unknown and foreign-currency prices cannot satisfy a CNY budget',()=>{
 for(const offer of [{price:null,currency:'CNY'},{price:5,currency:'USD'}])assert.deepEqual(eligibleOffers({offers:[{...offer,platform:'Windows PC',payment:'一次性购买'}]},{platform:['Windows PC'],payment:['一次性购买'],budget:'30'}),[]);
});
test('paid iOS games under 30 yuan are real and respect hard constraints',()=>{
 const result=recommend({...a,platform:['iPhone / iPad'],payment:['一次性购买'],budget:'30',exclude:['高强度操作']});assert.ok(result.length);
 for(const g of result){assert.ok(!g.flags.includes('高强度操作'));for(const o of g.offers){assert.equal(o.platform,'iPhone / iPad');assert.equal(o.payment,'一次性购买');assert.ok(o.price<=30);}}
});
test('Android recommendations have Android sources and do not borrow iOS prices',()=>{
 const result=recommend({...a,platform:['Android'],payment:['免费游玩'],genre:['策略']});assert.ok(result.length);
 for(const g of result)for(const o of g.offers){assert.equal(o.platform,'Android');assert.equal(o.price,null);assert.ok(/sj.qq.com|qq.com|163.com|yysls.cn/.test(o.url));}
});
test('unknown pause support is rejected and sourced pause is mode-specific',()=>{
 const result=recommend({...a,pause:true});assert.ok(result.length);for(const g of result){assert.equal(g.pause,true);assert.deepEqual(g.matchedModes,['单人']);assert.ok(g.sources.length>1);}
 const fixture={...games[0],pause:null};assert.deepEqual(recommend({...a,pause:true},[],[fixture]),[]);
 assert.deepEqual(recommend({...a,pause:true,social:['朋友合作']}),[]);
});
test('no-party option uses confirmed solo modes conservatively',()=>{const result=recommend({...a,noParty:true});assert.ok(result.length);for(const g of result){assert.equal(g.noParty,true);assert.deepEqual(g.matchedModes,['单人']);}});
test('played and dismissed games cannot reappear',()=>{const first=recommend(a)[0];assert.ok(first);assert.ok(!recommend({...a,liked:[{id:first.id,reasons:[]}]}).some(g=>g.id===first.id));assert.ok(!recommend(a,[first.id]).some(g=>g.id===first.id));});
test('impossible subscription selection returns no invented results',()=>{assert.deepEqual(recommend({...a,payment:['订阅']}),[]);});
test('key preference changes alter ordering and provide reasons',()=>{const x=recommend({...a,genre:['策略']});const y=recommend({...a,genre:['动作战斗'],challenge:'反复练习',control:'即时操作'});assert.notEqual(x[0].id,y[0].id);assert.ok(x.every(g=>g.reasons.length));});
test('disabled follow-up answers cannot affect recommendations',()=>{const clean={...a,genre:['休闲'],growth:'适量积累',social:['单人']};assert.deepEqual(recommend(clean).map(g=>[g.id,g.score]),recommend({...clean,strategy:'回合制',combat:'近身战斗',grind:'不接受',party:'已有朋友'}).map(g=>[g.id,g.score]));});
test('all explicitly excluded risk tags are absent from returned games',()=>{const exclude=['恐怖惊吓','第一人称','高强度操作','重复刷取','每日任务压力','玩家对抗'];const result=recommend({...a,exclude});assert.ok(result.length);for(const g of result)assert.ok(!g.flags.some(f=>exclude.includes(f)));});
