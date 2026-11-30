"""Build 200 distinct games from checked store snapshots and explicit editorial profiles."""
import collections
import html
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DATE = '2026-11-30'
def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf8'))
def plain(value):
    return html.unescape(re.sub('<[^>]+>', ' ', str(value or ''))).strip()

# Preferences and session lengths are editorial estimates, never storefront facts.
# profile -> genres, visual, challenge, control, freedom, story, growth, commitment, minutes, risk tags
PROFILE_ROWS = '''farm|经营建造,休闲|像素 / 2D|轻松推进|规划决策|自由寻找目标|有会加分|长期养成经营|持续数月|30|重复刷取
sandbox|探索冒险,经营建造|风格化 / 卡通|适度挑战|两者结合|自由寻找目标|不太在意|长期养成经营|持续数月|45|重复刷取
survival|探索冒险,经营建造|写实|适度挑战|两者结合|自由寻找目标|有会加分|长期养成经营|持续数月|60|重复刷取
survivalpvp|探索冒险,射击|写实|反复练习|即时操作|自由寻找目标|不太在意|长期养成经营|持续数月|60|重复刷取,高强度操作,玩家对抗,第一人称
actionstory|动作战斗,探索冒险|写实|适度挑战|即时操作|主线与探索兼具|核心体验|适量积累|几周|45|高强度操作
rpg|角色扮演,探索冒险|写实|适度挑战|两者结合|自由寻找目标|核心体验|适量积累|几周|60|高强度操作
fpsrpg|射击,角色扮演,探索冒险|写实|适度挑战|两者结合|自由寻找目标|核心体验|适量积累|几周|60|第一人称,高强度操作
fps|射击|写实|适度挑战|即时操作|清晰指引|有会加分|适量积累|几周|30|第一人称,高强度操作
competitivefps|射击|写实|反复练习|即时操作|清晰指引|不太在意|长期养成经营|持续数月|30|第一人称,高强度操作,玩家对抗
coopfps|射击,探索冒险|写实|适度挑战|即时操作|清晰指引|不太在意|适量积累|几周|45|第一人称,高强度操作
moba|策略,动作战斗|风格化 / 卡通|反复练习|两者结合|清晰指引|不太在意|长期养成经营|持续数月|30|高强度操作,玩家对抗
crpg|角色扮演,策略|写实|适度挑战|规划决策|主线与探索兼具|核心体验|适量积累|几周|60|
jrpg|角色扮演|风格化 / 卡通|适度挑战|规划决策|清晰指引|核心体验|适量积累|几周|45|重复刷取
narrative|探索冒险,解谜|风格化 / 卡通|轻松推进|规划决策|清晰指引|核心体验|尽快体验完整内容|几个晚上|30|
metroid|动作战斗,探索冒险|像素 / 2D|反复练习|即时操作|自由寻找目标|有会加分|适量积累|几周|30|高强度操作
platform|动作战斗,解谜|像素 / 2D|适度挑战|即时操作|清晰指引|有会加分|尽快体验完整内容|几个晚上|20|高强度操作
rogueaction|动作战斗|像素 / 2D|反复练习|即时操作|清晰指引|有会加分|长期养成经营|几周|30|高强度操作,重复刷取
deck|策略,卡牌桌游|风格化 / 卡通|适度挑战|规划决策|清晰指引|不太在意|适量积累|几周|30|重复刷取
deckhorror|策略,卡牌桌游,解谜|风格化 / 卡通|适度挑战|规划决策|清晰指引|核心体验|适量积累|几个晚上|30|恐怖惊吓,第一人称
rhythm|音乐节奏|风格化 / 卡通|反复练习|即时操作|清晰指引|不太在意|适量积累|持续数月|15|高强度操作
action|动作战斗|风格化 / 卡通|反复练习|即时操作|清晰指引|有会加分|适量积累|几周|30|高强度操作
souls|动作战斗,角色扮演|写实|反复练习|即时操作|主线与探索兼具|有会加分|适量积累|几周|60|高强度操作,重复刷取
hunt|动作战斗,角色扮演|写实|反复练习|即时操作|清晰指引|有会加分|长期养成经营|持续数月|45|高强度操作,重复刷取
grandstrategy|策略,经营建造|写实|适度挑战|规划决策|自由寻找目标|不太在意|长期养成经营|持续数月|60|
turnstrategy|策略,经营建造|风格化 / 卡通|适度挑战|规划决策|自由寻找目标|不太在意|长期养成经营|持续数月|60|
rts|策略|写实|适度挑战|两者结合|清晰指引|有会加分|适量积累|几周|45|高强度操作
tower|策略|风格化 / 卡通|适度挑战|规划决策|清晰指引|不太在意|适量积累|几周|20|
colony|经营建造,策略|像素 / 2D|适度挑战|规划决策|自由寻找目标|有会加分|长期养成经营|持续数月|60|
factory|经营建造,策略|风格化 / 卡通|适度挑战|规划决策|自由寻找目标|不太在意|长期养成经营|持续数月|60|重复刷取
city|经营建造,策略|写实|适度挑战|规划决策|自由寻找目标|不太在意|长期养成经营|持续数月|60|
sim|经营建造,休闲|写实|轻松推进|两者结合|自由寻找目标|不太在意|长期养成经营|持续数月|45|第一人称
management|经营建造,策略|风格化 / 卡通|适度挑战|规划决策|自由寻找目标|不太在意|长期养成经营|几周|30|
sport|体育竞速|写实|适度挑战|即时操作|清晰指引|不太在意|长期养成经营|持续数月|20|高强度操作,玩家对抗
racing|体育竞速|写实|适度挑战|即时操作|清晰指引|不太在意|适量积累|几周|20|高强度操作
arpg|动作战斗,角色扮演|写实|适度挑战|即时操作|主线与探索兼具|有会加分|长期养成经营|持续数月|45|重复刷取,高强度操作
horror|探索冒险,动作战斗|写实|适度挑战|即时操作|清晰指引|核心体验|尽快体验完整内容|几个晚上|45|恐怖惊吓,高强度操作
horrorfps|射击,探索冒险|写实|适度挑战|即时操作|清晰指引|核心体验|尽快体验完整内容|几个晚上|45|恐怖惊吓,第一人称,高强度操作
horrorsurvival|探索冒险,经营建造|写实|适度挑战|即时操作|自由寻找目标|有会加分|长期养成经营|几周|60|恐怖惊吓,第一人称,高强度操作,重复刷取
horrorpvp|探索冒险,动作战斗|写实|反复练习|即时操作|清晰指引|有会加分|长期养成经营|持续数月|30|恐怖惊吓,高强度操作,玩家对抗
horrorcoop|探索冒险|写实|适度挑战|两者结合|自由寻找目标|有会加分|适量积累|几周|30|恐怖惊吓,第一人称
social|策略,休闲|风格化 / 卡通|轻松推进|规划决策|清晰指引|不太在意|尽快体验完整内容|几个晚上|15|玩家对抗
coop|动作战斗,解谜|风格化 / 卡通|适度挑战|两者结合|清晰指引|核心体验|尽快体验完整内容|几个晚上|45|高强度操作
explore|探索冒险,解谜|写实|适度挑战|两者结合|自由寻找目标|核心体验|尽快体验完整内容|几周|30|第一人称
puzzlefps|解谜,探索冒险|写实|适度挑战|规划决策|清晰指引|有会加分|尽快体验完整内容|几个晚上|30|第一人称
cozy|经营建造,探索冒险,休闲|风格化 / 卡通|轻松推进|两者结合|主线与探索兼具|有会加分|适量积累|几周|30|
casual|休闲,解谜|风格化 / 卡通|轻松推进|规划决策|清晰指引|不太在意|适量积累|几周|10|
party|休闲,动作战斗|风格化 / 卡通|适度挑战|即时操作|清晰指引|不太在意|适量积累|持续数月|15|玩家对抗
runner|休闲,动作战斗|风格化 / 卡通|适度挑战|即时操作|清晰指引|不太在意|适量积累|几周|10|高强度操作
board|卡牌桌游,策略|风格化 / 卡通|适度挑战|规划决策|清晰指引|不太在意|适量积累|持续数月|20|玩家对抗
autochess|策略,卡牌桌游|风格化 / 卡通|适度挑战|规划决策|清晰指引|不太在意|长期养成经营|持续数月|35|玩家对抗
gacha|角色扮演,探索冒险|风格化 / 卡通|适度挑战|两者结合|主线与探索兼具|核心体验|长期养成经营|持续数月|30|重复刷取,每日任务压力
mmorpg|角色扮演,策略|风格化 / 卡通|适度挑战|规划决策|清晰指引|有会加分|长期养成经营|持续数月|45|重复刷取,每日任务压力,玩家对抗
competitiveaction|动作战斗|风格化 / 卡通|反复练习|即时操作|清晰指引|不太在意|长期养成经营|持续数月|15|高强度操作,玩家对抗
puzzle|解谜,休闲|风格化 / 卡通|轻松推进|规划决策|清晰指引|有会加分|尽快体验完整内容|几个晚上|15|'''
PROFILES = {}
for line in PROFILE_ROWS.splitlines():
    key, genres, visual, challenge, control, freedom, story, growth, commitment, minutes, flags = line.split('|')
    PROFILES[key] = dict(genres=genres.split(','), visual=visual, challenge=challenge, control=control,
                         freedom=freedom, story=story, growth=growth, commitment=commitment,
                         minutes=int(minutes), flags=flags.split(',') if flags else [])

ALIASES = {'413150': ['星露谷', 'Stardew'], '1245620': ['老头环', 'Elden Ring'], '292030': ['巫师三', 'Witcher 3'],
           '1091500': ['2077', 'Cyberpunk'], '1174180': ['大表哥2', 'RDR2'], '1086940': ['博德3', 'BG3'],
           '730': ['CS2', 'CSGO'], '570': ['刀塔', 'DOTA'], '646570': ['Slay the Spire', 'STS'],
           '2379780': ['Balatro'], '1145360': ['黑帝斯'], '294100': ['边缘世界', 'RimWorld'],
           '427520': ['Factorio'], '753640': ['Outer Wilds', '星际拓荒'], '1426210': ['It Takes Two']}
PAUSE = {'413150': 'https://stardewvalleywiki.com/Day_Cycle',
         '427520': 'https://wiki.factorio.com/Controls',
         '289070': 'https://steamcdn-a.akamaihd.net/steam/apps/289070/manuals/CIV_VI_25TH_ONLINE_MANUAL_ENG.pdf'}
# Explicit corrections/risks for titles whose profiles alone are insufficient.
EXTRA_FLAGS = {'108600':['恐怖惊吓'], '322330':['恐怖惊吓'], '219740':['恐怖惊吓'],
 '264710':['第一人称','恐怖惊吓'], '848450':['第一人称','恐怖惊吓'], '275850':['第一人称'],
 '346110':['第一人称'], '2399830':['第一人称'], '251570':['第一人称','恐怖惊吓'],
 '648800':['第一人称'], '305620':['第一人称'], '526870':['第一人称'], '1888930':['恐怖惊吓'],
 '250900':['恐怖惊吓'], '311690':['高强度操作'], '48000':['恐怖惊吓'], '304430':['恐怖惊吓'],
 '413410':['恐怖惊吓'], '413420':['恐怖惊吓'], '567640':['恐怖惊吓'],
 '1330863325':['第一人称'], '1243986797':['第一人称'], '6749542417':['高强度操作']}

def preferences(row):
    p = {**PROFILES[row['profile']]}
    p['flags'] = sorted(set(p['flags'] + EXTRA_FLAGS.get(row['id'], [])))
    p['pause'] = True if row['id'] in PAUSE else None
    p['pauseMode'] = '单人' if p['pause'] else None
    p['hardware'] = None  # A broad computer-age label cannot prove compatibility.
    p['strategy'] = '回合制' if row['profile'] in ['turnstrategy','deck','deckhorror','jrpg','autochess','board'] else '即时调度' if row['profile']=='rts' else None
    p['combat'] = '射击瞄准' if row['profile'] in ['fps','fpsrpg','coopfps','competitivefps'] else '近身战斗' if row['profile'] in ['souls','action','hunt'] else None
    p['assessment'] = {'kind':'editorial', 'profile':row['profile'], 'reviewedAt':DATE,
        'note':'玩法、难度、视觉、风险标签及建议游玩时长为编辑分类与估计，不是商店评分或经过统计验证的数据。'}
    if row['id'] in ['1145360','1145350','632360']:
        p['visual']='风格化 / 卡通'
    if row['id']=='1462040':
        p['control']='两者结合'
        p['flags']=sorted(set(p['flags']+['高强度操作']))
    if row['id']=='6755228041':
        p['challenge']='适度挑战'
        p['growth']='适量积累'
        p['caution']='潜水有资源限制，也包含战斗，并非全程轻松经营。'
    return p

def steam_game(row):
    d = row['store']; categories = {x['id'] for x in d.get('categories') or []}
    modes = []
    if 2 in categories: modes.append('单人')
    if categories & {9,24,37,38}: modes.append('朋友合作')
    if categories & {36,47,49}: modes.append('在线竞技')
    if row['profile'] in ['moba','competitivefps','survivalpvp','horrorpvp','social'] and '在线竞技' not in modes: modes.append('在线竞技')
    offers=[]
    for platform, field in [('Windows PC','windows'),('Mac','mac')]:
        if not d['platforms'].get(field):continue
        price=0 if d['is_free'] else d['price_overview']['final']/100
        offers.append({'platform':platform,'region':'CN','currency':'CNY','price':price,
            'payment':'免费游玩' if d['is_free'] else '一次性购买',
            'url':f"https://store.steampowered.com/app/{row['id']}/?cc=cn",'store':'Steam',
            'checkedAt':DATE,'priceBasis':'store','requirements':plain((d.get('mac_requirements' if field=='mac' else 'pc_requirements') or {}).get('minimum'))})
    p=preferences(row)
    if '在线竞技' in modes:p['flags']=sorted(set(p['flags']+['玩家对抗']))
    return {**p,'id':'steam-'+row['id'],'title':row['title'],'originalName':d['name'],
        'aliases':ALIASES.get(row['id'],[]),'platforms':[o['platform'] for o in offers],
        'offers':offers,'modes':modes,'noParty':True if '单人' in modes else None,
        'description':plain(d['short_description']),'status':'sourced','checkedAt':DATE,
        'sources':[{'url':row['source'],'kind':'Steam store metadata','checkedAt':DATE}]+([{'url':PAUSE[row['id']],'kind':'单人暂停/回合规则','checkedAt':DATE}] if row['id'] in PAUSE else []),
        'image':{'src':f"assets/games/steam-{row['id']}.jpg",'source':d['header_image'],'kind':'Steam 商店封面'},
        'languages':plain(d.get('supported_languages')),'group':'PC'}

def mobile_game(row, android):
    d=row['store']; offers=[{'platform':'iPhone / iPad','region':'CN','currency':d['currency'],
        'price':d['price'],'payment':'免费游玩' if d['price']==0 else '一次性购买',
        'url':d['trackViewUrl'],'store':'App Store','checkedAt':DATE,'priceBasis':'store',
        'requirements':'iOS '+str(d['minimumOsVersion'])+' 或更高；具体兼容设备见商店'}]
    sources=[{'url':row['source'],'kind':'Apple CN store metadata','checkedAt':DATE}]
    if row['id'] in android:
        a=android[row['id']]
        offers.append({'platform':'Android','region':'CN','currency':'CNY','price':None,
            'payment':'免费游玩','url':a['source'],'store':'应用宝 / 游戏官网','checkedAt':DATE,
            'priceBasis':'unknown','requirements':'以官网或商店列出的兼容设备为准'})
        sources.append({'url':a['source'],'kind':'Android listing / official download','checkedAt':DATE})
    p=preferences(row)
    competitive=row['profile'] in ['moba','competitivefps','competitiveaction','board','autochess','party','horrorpvp']
    online=row['id'] in ['1344733855','1561903786','6475668638','1243986797','1170455562']
    modes=['在线竞技'] if competitive else ['朋友合作'] if row['profile']=='horrorcoop' else ['单人','朋友合作'] if online or row['profile']=='gacha' else ['单人']
    if row['id'] in ['1606359076','6502622479']:
        modes=['单人']
    if competitive:p['flags']=sorted(set(p['flags']+['玩家对抗']))
    if d['price']==0 and row['profile'] not in ['rhythm']:
        p['flags']=sorted(set(p['flags']+['每日任务压力']))
    return {**p,'id':'mobile-'+row['id'],'title':row['title'],'originalName':d['trackName'],
        'aliases':row['aliases'],'platforms':[o['platform'] for o in offers],
        'offers':offers,'modes':modes,'noParty':True if '单人' in modes else None,
        'description':plain(d['description'])[:600],'status':'sourced','checkedAt':DATE,
        'image':{'src':f"assets/games/mobile-{row['id']}.jpg",'source':d['artworkUrl512'],'kind':'App Store 游戏图标'},
        'sources':sources,'languages':', '.join(d.get('languageCodesISO2A') or []),'group':'手游'}

def build():
    seeds={line.split('|')[0]:i for i,line in enumerate((ROOT/'data/pc-seeds.txt').read_text(encoding='utf-8-sig').splitlines())}
    excluded={'72850','346110','113200','1743850','2688950','343860','397740','960910','319630','532210'}
    candidates=[]
    for r in read('steam-snapshot.json'):
        d=r.get('store',{})
        if r['id'] in excluded or d.get('type')!='game' or d.get('release_date',{}).get('coming_soon'):continue
        if not d.get('platforms',{}).get('windows'):continue
        if not d.get('is_free') and (not d.get('price_overview') or d['price_overview']['currency']!='CNY'):continue
        candidates.append(r)
    # Round-robin across curated genres; prevent a single AAA category consuming the catalog.
    groups=collections.defaultdict(list)
    for r in sorted(candidates,key=lambda r:seeds[r['id']]):groups[r['profile']].append(r)
    selected=[]
    while len(selected)<150:
        before=len(selected)
        for group in groups.values():
            if group and len(selected)<150:selected.append(group.pop(0))
        if len(selected)==before:raise RuntimeError('Insufficient verified PC listings')
    android={r['id']:r for r in read('android-snapshot.json') if r.get('store')}
    for r in read('android-evidence.json'):
        if any('<a' in s and ('android' in s.lower() or '安卓' in s) for s in r.get('evidence',[])):
            android.setdefault(r['id'],{'source':r['url']})
    mobile=read('mobile-snapshot.json')
    assert len(mobile)==50 and all(r.get('store') and r['store']['primaryGenreId']==6014 for r in mobile)
    games=[steam_game(r) for r in selected]+[mobile_game(r,android) for r in mobile]
    assert len(games)==200 and len({g['id'] for g in games})==200
    (ROOT/'dist/catalog.js').write_text('// Generated from checked storefront snapshots; see scripts/build-catalog.py.\nexport const games = '+json.dumps(games,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    report={'total':len(games),'pc':150,'mobile':50,'byPlatform':dict(collections.Counter(p for g in games for p in g['platforms'])),
        'checkedAt':DATE,'status':'Store identity/platform/price sourced; preference labels editorial; missing facts remain unknown',
        'excludedCandidates':sorted(excluded),'selectedSteamIds':[r['id'] for r in selected]}
    (ROOT/'data/catalog-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(report,ensure_ascii=True))

if __name__=='__main__':build()
