import {games} from './catalog.js';
export {games};
const q=(id,title,options,multi=false)=>({id,title,options,multi});
export const baseQuestions=[
 q('platform','这次准备使用什么设备？',['Windows PC','Mac','Android','iPhone / iPad'],true),
 q('payment','你能接受哪些付费方式？',['免费游玩','一次性购买','订阅'],true),
 q('session','通常一次能玩多久？',['15 分钟以内','15–30 分钟','30–60 分钟','1 小时以上']),
 q('social','这次希望怎样与其他玩家互动？',['单人','朋友合作','在线竞技','无所谓'],true),
 {...q('liked','哪些游戏让你愿意继续玩？',[]),history:true,optional:true},
 {...q('disliked','哪些游戏让你玩不下去？',[]),history:true,optional:true},
 q('challenge','这次希望承受多大挑战？',['轻松推进','适度挑战','反复练习','无所谓']),
 q('control','更想用什么方式解决问题？',['即时操作','规划决策','两者结合','无所谓']),
 q('freedom','希望游戏怎样提供目标？',['清晰指引','主线与探索兼具','自由寻找目标','无所谓']),
 q('story','剧情和角色对这次体验有多重要？',['核心体验','有会加分','不太在意']),
 q('growth','希望怎样体验成长？',['尽快体验完整内容','适量积累','长期养成经营','无所谓']),
 q('exclude','哪些内容这次明确不想碰？',['恐怖惊吓','第一人称','高强度操作','重复刷取','每日任务压力','玩家对抗','无'],true),
 q('genre','这次最想体验哪些核心玩法？',['动作战斗','射击','策略','经营建造','探索冒险','解谜','角色扮演','休闲','音乐节奏','体育竞速','卡牌桌游','无所谓'],true),
 q('visual','更偏好怎样的视觉风格？',['写实','风格化 / 卡通','像素 / 2D','无所谓'],true),
 q('commitment','愿意为这款游戏投入多长时间？',['几个晚上','几周','持续数月','无所谓'])
];
export function questions(a){const list=[...baseQuestions];const g=a.genre||[];
 if(g.includes('策略'))list.push(q('strategy','策略玩法中，更偏好哪种节奏？',['回合制','即时调度','无所谓']));
 if(g.includes('动作战斗')||g.includes('射击'))list.push(q('combat','更享受哪一种战斗？',['近身战斗','射击瞄准','无所谓']));
 if(a.growth==='长期养成经营')list.push(q('grind','是否接受重复获取装备和材料？',['接受','不接受','无所谓']));
 if((a.social||[]).some(x=>['朋友合作','在线竞技'].includes(x)))list.push(q('party','多人游玩时，通常如何找到队友？',['已有朋友','在线匹配','都可以']));
 return list;
}

export const normalizeSearch=value=>String(value).normalize('NFKC').toLocaleLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
export function searchGames(query){const needle=normalizeSearch(query);if(!needle)return [];return games.filter(g=>[g.title,g.originalName,...g.aliases].some(value=>normalizeSearch(value).includes(needle))).sort((a,b)=>Number(normalizeSearch(b.title)===needle)-Number(normalizeSearch(a.title)===needle)||a.title.localeCompare(b.title,'zh-CN'));}
export function eligibleOffers(game,answers){return game.offers.filter(o=>{
 if(!(answers.platform||[]).includes(o.platform)||!(answers.payment||[]).includes(o.payment))return false;
 if(o.payment==='一次性购买'&&answers.budget!==undefined&&answers.budget!=='不限')return o.currency==='CNY'&&Number.isFinite(o.price)&&o.price<=Number(answers.budget);
 return true;
});}
export function recommend(answers,hidden=[],catalog=games){
 const a={...answers};const active=new Set(questions(a).map(q=>q.id));for(const id of ['strategy','combat','grind','party'])if(!active.has(id))delete a[id];
 const played=new Set([...(a.liked||[]),...(a.disliked||[])].map(x=>x.id));const excluded=new Set(hidden);
 const limits={'15 分钟以内':15,'15–30 分钟':30,'30–60 分钟':60,'1 小时以上':Infinity};
 const wantedModes=(a.social||[]).filter(x=>x!=='无所谓');
 return catalog.flatMap(g=>{
  if(played.has(g.id)||excluded.has(g.id))return [];
  const offers=eligibleOffers(g,a);if(!offers.length)return [];
  let modes=g.modes.filter(m=>!wantedModes.length||wantedModes.includes(m));
  if(a.noParty)modes=modes.filter(m=>m==='单人'&&g.noParty===true);
  if(a.pause)modes=modes.filter(m=>g.pause===true&&m===g.pauseMode);
  if(!modes.length||(a.exclude||[]).some(f=>g.flags.includes(f))||(a.grind==='不接受'&&g.flags.includes('重复刷取')))return [];
  let score=0;const reasons=[];const caveats=g.caution?[g.caution]:[];
  if(g.flags.length)caveats.push(`可能涉及：${g.flags.join('、')}（编辑判断）`);
  const preferred=(a.genre||[]).filter(x=>x!=='无所谓');const matched=g.genres.filter(t=>preferred.includes(t));
  if(matched.length){score+=12*matched.length/preferred.length;reasons.push(`包含你想体验的${matched.join('、')}玩法`);}else if(preferred.length){score-=8;caveats.push('核心玩法与你本次首选类型不同');}
  for(const [key,weight] of [['challenge',3],['control',3],['freedom',2],['story',2],['growth',2],['commitment',2],['strategy',3],['combat',3]]){
   if(!a[key]||a[key]==='无所谓'||!g[key])continue;
   if(a[key]===g[key]){score+=weight;reasons.push(`偏好标签符合你选择的「${a[key]}」`);}else score-=weight/2;
  }
  if((a.visual||[]).includes(g.visual)){score++;reasons.push(`视觉分类符合「${g.visual}」偏好`);}
  for(const row of a.liked||[])for(const reason of row.reasons||[])if(g.genres.includes(reason)){score+=0.5;reasons.push(`包含你在过往体验中喜欢的「${reason}」`);}
  for(const row of a.disliked||[])for(const reason of row.reasons||[])if(g.flags.includes(reason)){score-=1;caveats.push(`包含你曾不喜欢的「${reason}」要素`);}
  if(g.minutes>limits[a.session]){score-=3;caveats.push('建议预留的游玩时间超过你本次计划');}
  if(a.challenge==='轻松推进'&&g.challenge!=='轻松推进')caveats.push('部分内容需要练习，可能超过你期待的轻松程度');
  if(a.commitment==='几个晚上'&&g.commitment==='持续数月')caveats.push('长期成长比重较大，不适合短时间体验完整内容');
  if(a.visual&&!a.visual.includes('无所谓')&&!a.visual.includes(g.visual))caveats.push('视觉风格与你的偏好不同');
  if(offers.some(o=>o.payment==='免费游玩'))caveats.push('免费进入不代表无内购；消费项目以商店为准');
  if(offers.some(o=>['Windows PC','Mac'].includes(o.platform)))caveats.push('请核对最低配置；电脑性能档位不足以保证运行效果');
  if(a.pause)caveats.push('暂停依据仅适用于单人模式，不代表退出时会自动保存');
  if(!caveats.length)caveats.push('玩法与时长为编辑判断，实际体验因模式和熟练度而异');
  if(!reasons.length)reasons.push('支持所选设备、付费方式和游玩模式');
  return [{...g,offers,matchedModes:modes,score,reasons:[...new Set(reasons)].slice(0,3),caveats:[...new Set(caveats)].slice(0,4)}];
 }).sort((x,y)=>y.score-x.score||x.title.localeCompare(y.title,'zh-CN'));
}
