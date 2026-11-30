"""Explicit editorial decisions. Each reviewed range refers to a fixed queue SHA.

Rebuilding never converts an unreviewed quantity into 未载. Reviews are loaded
only for identified source passages, with recorded item/quantity overrides.
"""
import re,json,collections
from review_tools import ROOT,C,B,OLD
QUEUE=[B[rid] for rid in json.loads((ROOT/'data/reviewed_old_queue_ids.json').read_text())]
DEC={}
MERGES=[]
GENERIC=re.compile('未载|贡物|礼物|土物|表笺')

def item(name,quantity='未载',unit=''):
    return {'name':name,'quantity':str(quantity),'unit':unit}
def base(rid):
    groups=collections.OrderedDict()
    for r in OLD[rid]:
        rawname=r['物品']
        if GENERIC.search(rawname) and not rawname.startswith('方物'):continue
        name=re.sub(r'（未详）','',rawname)
        name=re.sub('（原(?:文称谓|称“.*?”|文“.*?”)）','',name)
        name=name.replace('被奴役者','黑奴男女').replace('被奴役儿童','小番奴').replace('役使人员','象奴').replace('宦官','阉竖').replace('侍童','侍童')
        name=re.sub(r'（两批合记|四贡合记|合记）','',name)
        q=r['数量'];u=r['单位']
        if r['数量数值']:
            q=r['数量数值'];q=re.sub(r'\.0$','',q)
            if not u:u='单位未载'
        elif q=='待核（自动抽取未解析）' or q=='未载':q='未载';u=''
        elif q.startswith('待核'):raise ValueError('Explicit variant choice required: '+rid)
        elif q=='各数百（单位未载）':q='各数百';u='单位未载'
        elif q=='数千斤':q='数千';u='斤'
        g=groups.setdefault(r['朝贡国'],[])
        x=item(name,q,u)
        if x not in g:g.append(x)
    return [{'country':k,'items':v} for k,v in groups.items() if v]

def accept(rid,events=None,note='核读该条电子转录；数量仅取本次进贡语句，未记数者标未载。'):
    ev=base(rid) if events is None else events
    if not ev:
        return reject(rid,'原文未列可辨识贡物名称且未称方物；不符合本次主表品名条件。')
    DEC[rid]={'decision':'include','events':ev,'reason':note,'review_method':'逐条核读电子文本'}
def reject(rid,reason):DEC[rid]={'decision':'exclude','reason':reason,'review_method':'逐条核读电子文本'}
def E(country,*goods):
    return {'country':country,'items':[item(x) if isinstance(x,str) else item(*x) for x in goods]}
def batch(a,b,skip=()):
    for r in QUEUE[a:b]:
        if r['candidate_id'] not in skip:accept(r['candidate_id'])
def merge(keep,other,reason):MERGES.append({'keep':keep,'other':other,'reason':reason})

# 0–104: complete passages read, including the long founding-era edicts.
batch(0,105,{'8847416b435a','f89411903935'})
accept('b680e1643dcb',[E('暹罗','黑熊','白猴','苏木','胡椒','丁香')])
accept('401da6fc95b7',[E('高丽','海错','细布','方物')])
accept('13b895490646',[E('暹罗','方物','本国地图')])
accept('d66fa41a2c88',[E('淡巴','苾布','兜罗绵被','沉香','檀香','速香','胡椒')])
accept('a23c9505d810',[E('爪哇','马','白鹿','孔雀','犀角')])
accept('cf07b5dcafa1',[E('占城','象','马','茄南木香')])
accept('6b2a7c757a3a',[E('日本','马','刀','甲','硫黄')])
reject('55fd5127bac3','本次贡物明令退还；不列已被接纳的朝贡。')
accept('8847416b435a',[E('琉球（中山）',('马',20,'匹'),('硫黄',20,'斤'))],note='采用固定电子底本明载的二十斤；未采用旧表另一译文的二千斤。本表忠实录文，不声称校勘消除版本差异。')
accept('008dc0c87e68',[E('暹罗','胡椒','苏木','乳香')])
accept('f89411903935',[E('真腊',('象',59,'只'),('香',60000,'斤')),E('暹罗',('胡椒',10000,'斤'),('苏木',100000,'斤'),'翠羽','香物')],note='取本电子底本苏木十万斤；合记的暹罗使臣所献另列未载数，不分配给真腊。')
accept('031108f1fbed',[E('暹罗','马','苏木','丁香')])
accept('d95f8bca5904',[E('暹罗','番马','象齿','硫黄','胡椒','降香')])

# 105–234.
batch(105,235,{'7f8f1811f0d2'})
accept('7f8f1811f0d2',[E('琉球（中山）',('马',31,'匹'),('硫黄',6000,'斤'),('胡椒',700,'斤'),('苏木',600,'斤')),E('琉球（山北）',('马',10,'匹'),('硫黄',2000,'斤'))],note='中山王及王子随同一使团进呈，逐品相加；山北另遣李仲使团另列；通事附带私货已退回，剔除。山北马取底本一十匹。')
accept('b3a96b4bd2e4',[E('琉球（中山）',('马',27,'匹'),'方物'),E('琉球（山南）',('马',21,'匹'),'方物'),E('琉球（山南）',('马',52,'匹'),('硫黄',7000,'斤'),('苏木',1300,'斤'))],note='三个主体分别遣使，保留三个独立使团；山南王和王叔不因同国同年而合并。')
accept('3fd5fc5c2440',[E('琉球（中山）',('马','本国未载；二国合计36','匹'),('硫黄','本国未载；二国合计4000','斤')),E('琉球（山南）',('马','本国未载；二国合计36','匹'),('硫黄','本国未载；二国合计4000','斤'))],note='原文明确两使团，只载共同总量。两行显示同一总量的归属限制，不能相加；不推算各团数量。')
accept('b5d8e577d53c',[E('朝鲜','金银器','布','席')])
accept('a65b7452f243',[E('占城','胡椒','降香','象牙')])
accept('95a39a117584',[E('朝鲜','方物')],note='沉香等是求购及皇帝所赐药物，布50端是携带购药支付物且退还，均非贡物。')
accept('fb2fc409167e',[E('爪哇','方物'),E('碟里','方物'),E('日夏罗治','方物'),E('金猫里','方物')],note='原文三国各遣人同来，分别列出；新增国名沿用原文，不强配现代国家。')
accept('d4da6e8606b8',[E('朝鲜','方物')],note='贡马属于同段思南宣慰使田宗鼎，不属于朝鲜。')
accept('8d008547b83a',[E('朝鲜','马','金银器','方物')],note='各遣使的并列主体以共同贡物列举；无数，不分摊任何数量。')
accept('7f1930c637ef',[E('朝鲜','马','方物')],note='并列朝鲜等遣人来贡马及方物；未载可分国数量。')
accept('6bef6005aa4b',[E('朝鲜','方物'),E('撒马儿罕','方物')],note='两个主体各有具名来使，人数150是合计使团人数，非货物。')

# 235–379.
batch(235,380)
accept('6a08927e6b9c',[E('占城','方物'),E('满剌加','方物'),E('南巫里','方物'),E('失剌北','方物')])
accept('32d019753c55',[E('阿罗','方物'),E('南巫里','方物')],note='17国合记的宝石等未能分配给具体使团，另存合记证据；其后阿罗、喃渤利各有明确方物记载，可单列。')
accept('2785f7477146',[E('苏门答剌','马','方物')])
accept('bffd6336ce33',[E('朝鲜','金饰鞍辔','名马','金银器')])
accept('15df809a8f06',[E('朝鲜','方物')])
accept('fc02f3ad0753',[E('占城','象牙','犀角','奇蓝香')])
accept('1b8647b47a16',[E('占城','奇蓝香','象牙','犀角')])
accept('1a292ae4a578',[E('占城','金','银','象牙','犀角')])
accept('aedd27da5efd',[E('日本','马','铠甲','盔','刀')])
accept('5383e0d58b00',[E('爪哇','象牙')])
for rid,country in [('47828b12f68c','朝鲜'),('b27ae7dcbb95','爪哇'),('550f63b763b0','朝鲜'),('864b56793a7d','琉球（中山）'),('b904e554b3dc','琉球（中山）'),('d72d9c76d9de','朝鲜'),('9876ea00fe0c','朝鲜'),('24477465b9bc','琉球（中山）')]:
    accept(rid,[E(country,'马','方物')],note='核对并列主体后的共同贡物断语；只确定品目列举，原文没有各使团数量，均记未载。')
accept('7cff391b45fd',[E('占城','方物')])
merge('9b60b0604989','b01479ea50cd','原文明言阿蒲察都与浮那姑是同行异舟、遇风相失后至，合为同一使团的分批到达。')
merge('1435a66a0af7','8a5aa619f048','原文明言义鲁结制与步马结制同行遇风后至，合为同一使团。')

# 380–534 (455–468 re-opened separately after output truncation).
batch(380,535)
accept('15141f6d2303',[E('爪哇','方物')])
accept('345f0b9dbafa',[E('安南','金银器皿')])
accept('cba9b9e56741',[E('爪哇','胡椒','苏木','乌爹泥')])
accept('5a264f2dc097',[E('孟加剌','麒麟','白鹦鹉','红鹦哥','白鸠')])
accept('b07802125e09',[E('安南',('黄金',100,'两'),('白金',200,'两'),('沉香',100,'斤'),('土绢','数百','单位未载'),('降真香','数百','单位未载'),('线香','数百','单位未载'),('象牙','数百','单位未载'),('牙扇','数百','单位未载'))])
accept('8b7457de4c62',[E('占城','紫象','方物')])
accept('d32e7b3e53cb',[E('朝鲜','方物'),E('朝鲜','马')],note='郑麟趾谢恩与李名晨贺正旦是两个分别具名的使团，拆为两行。')
accept('927798009520',[E('朝鲜','方物')])
accept('da2ad8b4b464',[E('琉球（中山）','马','驼','方物')],note='按底本明确马驼录入，不因品目不常见删改。')
accept('6af8ae45abe2',[E('朝鲜','马','方物')])
accept('f6283f881221',[E('朝鲜','骡','马','方物')],note='朝鲜和三卫合记的贡物列举；不从人数或赏赐推量。')
merge('c96a2341d34f','73520f34f4b2','同年同使坤普论直的贡入与贡物给价奏报；给价条补充碗石1380斤，不另计使团。')
merge('d07f458abdac','cd07bd3bef5f','同年黎麟之子黎浚遣黎傅请封的贡入与请封赐宴重复记载。')

# 535–644.
batch(535,645)
accept('833a1124c8f1',[E('朝鲜','马','方物'),E('朝鲜','青文鱼')],note='金磏和续遣李孟孙分为两次；后者品名忠实保留电子文本青文鱼，不擅补海字。')
accept('b63769760e4b',[E('朝鲜','马','白鹊')])
accept('ff88fe3f2b20',[E('日本','马','聚扇','盔','甲','刀','剑')])
accept('d90dca6c6ab6',[E('琉球（中山）','马','方物'),E('琉球（中山）','马','方物')],note='先遣李荣、续遣程鹏，原文明说各奉表贡，拆为两使团。')
merge('098d0c21c8d0','af3a0b12c266','正使坤怗谢提先至，随后明确记续到副使坤禄群谢堤，合为同一使团分批抵达。')
merge('5d8d5de12251','a8061059a6c5','同年黎公路使团贡入和归赐记载，后一条补国王姓名，未见再遣使的断语。')

# 645–774.
batch(645,775)
accept('77d2528e45c9',[E('占城','象','虎','方物')])
accept('ad185d44a676',[E('朝鲜','种马')],note='只收入别遣李荪的贡种马；李仍亨贺正旦未列贡物。')
accept('ae87d4d2bc78',[E('朝鲜','马'),E('朝鲜','马')],note='沈贞谢恩与另遣成希颜公干贡马分为两行。')
accept('e64b1046e0b4',[E('朝鲜','马','方物'),E('朝鲜','马','方物')],note='李长坤、柳希渚等各贡，分别列出两组使团。')
accept('665e3acf10ee',[E('朝鲜','方物'),E('朝鲜','马','方物')],note='合并相邻年月李陆贺正旦与安瑚别贡马的两条记录；仍为两使团，不能合成一个。')
merge('665e3acf10ee','c4cd150f2ae8','跨纪年相邻两卷的李陆、安瑚使团记录；依前条别遣分为两团，安瑚马并入第二团。')
merge('b137a7bc5df0','96705016ccc6','同一暹罗坤江悦使团，后条讨论所携表文文字，不新增使团。')
merge('76875ef383e6','ec55da8b8ee0','同年同一占城王孙沙不登古鲁使团，后条补同行使臣偃善挐巴地。')

# 775–884.
batch(775,885)
accept('52970da8288e',[E('朝鲜','方物'),E('朝鲜','方物')],note='孙澍与沈顺径分别奉不同使命、各献方物，拆两行。')
accept('9693683ed076',[E('朝鲜','方物'),E('朝鲜','方物')],note='申继宗贺万寿与尹希仍贺徽号两使团，拆两行。')
accept('b94f1cf2929d',[E('朝鲜','方物'),E('朝鲜','马')],note='甲公济贺正旦与复遣孔瑞麟贡马，拆两行。')
accept('b32fd89963d3',[E('天方','马','驼','方物')])
reject('286700fca1dd','原文为额麻都抗等八王各遣使合记，未列其余使团主体，不能据一条文字伪造八条可识别朝贡。保留合记证据。')
accept('6b8a48720c17',[E('天方','马','方物'),E('撒马儿罕','马','方物')])
merge('6b8a48720c17','bdd7997cae26','同年同一火者哈只等使团的后续进方物给赏记载，补入原两国行。')
accept('78263cda5a26',[E('天方','马')])
accept('1bb27f99c78f',[E('朝鲜','马','方物')])
accept('3538789856fa',[E('朝鲜','马')],note='各贡马；三百人为来使人数。')
reject('a62f8cede989','明言还其贡物，属被拒朝贡，主表不作为接纳事件。')
accept('f92a17c6d492',[E('朝鲜','方物')])
accept('f0f4c5f078e8',[E('朝鲜','马','方物'),E('朝鲜','马','方物')],note='金万钧谢恩与元混贺千秋分别差遣，拆两行。')
for rid in ['97eaf9f4bace','f3427b4b638e','c78988d5c345']:
    accept(rid,[E('朝鲜','马','方物')],note='各来朝贺贡马及方物的明确并列句；无贡物数量。')
merge('b87cdaaf2b82','2dacda3a0479','相邻两卷跨年同一梁显使团的贡入赐宴重复记载。')
merge('92bf0514f531','76047ecbde08','1539年日本恢复通贡的到岸奏报与1540年硕鼎使团入京记录，后者补明马及方物。')

# 885–984; the complete long 38226d6690c3 passage is reopened separately.
batch(885,985)
accept('3b5c061c9b35',[E('朝鲜','方物','马')])
accept('1449ddec9cc5',[E('安南','银器','象牙','方物')],note='补九年、十二年两贡由同一使团携来，不按名义贡年拆行。')
accept('7f4de90a8633',[E('朝鲜','方物')])
accept('aa4947e778ff',[E('朝鲜','方物')],note='原表文明确不腆方物，且阅视后察收；不沿用旧表礼物占位。')
accept('aaa7239abb36',[E('朝鲜','皮币')],note='朝鲜所贡皮币财物明确见本段后半，蒙古奥巴所献马甲不列朝鲜贡物。皮币按原称保留。')
accept('f6e8afdd0489',[E('朝鲜','苏木','纸张')])
merge('b82b9cb2e059','c193616b7032','同一崇德三年锦阳君朴瀰使团先后呈万寿、冬至表，合为一次使团。')

# 985–1089.
batch(985,1090)
accept('c588da3ad805',[E('暹罗','方物')],note='表文明确金叶表文方物；马字出现在国王名中，不能当贡马。')
accept('1a8edc815eb6',[E('暹罗','方物')],note='诏答明确进贡方物，附载货物贸易不等于贡物清单。')
accept('e5d58dbc8a1c',[E('朝鲜','方物')],note='诏语明载进贡方物；军需捐枪3000杆另存军事捐输证据，黄金百两是以后停止的年额，不计本次。')
reject('d6d4a972bbce','明言贡物交来使带回，属于退贡。')
merge('a74dfdd7d8b1','435642557bc9','同一琉球尚质首次缴明敕印请新敕印的贡入及礼部议奏。')
merge('c3636b52f48c','124b9825ce52','相邻两卷跨年同一锦林君李恺允使团，后条补三节和谢恩使命。')
merge('99c38d9cae74','f329b92935d5','同卷暹罗贡入与短缺核验，后者不新增使团。')
merge('3c73c902fe4d','b8db4d09dda2','同一黎维正使团的进岁贡与贡物短缺核验；补入金银器皿。')
merge('b5da1e535685','8442aee9bfb1','同年同三名陪臣阮仲常、武晖、武惟宰告哀兼补岁贡，合为一次使团。')

# 1090–1199.
batch(1090,1200)
accept('31691b392a17',[E('朝鲜','方物')],note='诏答两次明称随表方物；同次报送贺、谢两表不按表数增为两使团。')
accept('72be288c6d83',[E('朝鲜','方物')])
merge('453da0e1577b','cf0936857231','同年三大节贡入与礼部移准盈余的核收，后者不另算新使团。')

# 1200–1296: remaining nineteenth-century original passages read in full.
batch(1200,1297)
accept('e5fec83157c6',[E('朝鲜','方物')],note='原文所进方物著留抵例贡，确有本次进呈；不以留抵重复计未来贡次。')

def save():
    (ROOT/'data/decisions.json').write_text(json.dumps(DEC,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'data/merges.json').write_text(json.dumps(MERGES,ensure_ascii=False,indent=2),encoding='utf-8')
    print('reviewed',len(DEC),'included',sum(d['decision']=='include' for d in DEC.values()))
if __name__=='__main__':save()
