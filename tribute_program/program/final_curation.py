"""Final corrections and identity decisions, all tied to source IDs."""
from new_curation import *

# Missing/damaged date headers resolved with adjacent volumes of the same edition.
DATE_FIXES={
 '2f27dc5adcd9':(1407,'太宗卷63永乐五年正月、卷64二月'),
 '37369ea30f43':(1407,'太宗卷63永乐五年正月、卷65三月'),
 'f7d9b0927cd0':(1407,'太宗卷66永乐五年四月、卷67五月'),
 '35f43f1ff443':(1414,'太宗卷153永乐十二年七月、卷154八月'),
 'eae89ca5ae79':(1414,'太宗卷153永乐十二年七月、卷154八月'),
 'd09a2f95db92':(1396,'太祖卷247洪武二十九年九月、卷248十一月、卷249三十年正月'),
 'a344fc12ac97':(1396,'太祖卷247洪武二十九年九月、卷248十一月、卷249三十年正月'),
 '43841a61118f':(1494,'孝宗卷89弘武七年为弘治七年误字，卷88五月、卷90七月夹证'),
 '95b15286276d':(1465,'宪宗卷18成化元年六月、卷19七月、卷20八月'),
 '835d547331dc':(1624,'熹宗梁本卷38天启四年正月、卷39二月、卷40三月；与另一版本同卷号异年分别处理'),
 'ced4f545ba8e':(1453,'英宗卷227泰四年三月脱景字，卷226、228均景泰四年'),
 '4a7a5a7c35a6':(1458,'英宗卷287□顺二年二月，卷286、288均天顺二年'),
 'a3d6732ce6c2':(1754,'乾隆卷456十八年甲戌矛盾；甲戌及卷455、457和维基文库卷456标题均指十九年'),
}
for rid,(year,evidence) in DATE_FIXES.items():
    DEC[rid]['year_override']=year;DEC[rid]['date_evidence']=evidence
DEC['a3d6732ce6c2']['date_source_url']='https://zh.wikisource.org/w/index.php?title=清實錄/大清高宗純皇帝實錄/卷之四百五十六&oldid=4960091'

accept('aca4880053dc',[E('真腊',('象',28,'只'),('象奴',34,'人'),('番奴',45,'人'))],note='品名依原文番奴，不将原文未限定的身份改称黑奴男女。')
accept('3b4dff6a9b1a',[E('暹罗','象牙','诸品香','蔷薇水','龙脑','五色织文丝缦','毯','苾布')],note='毯的修饰字底本作红■毯，保留可确定的物类毯；不擅补损字，数量确未载。')
DEC['580ababc5449']['reason']='底本品名龟同保留字面形式；识典古籍同卷同条亦为龟同，不据惯例擅改龟筒。两项数量均未载。'
DEC['580ababc5449']['parallel_source_url']='https://www.shidianguji.com/zh/book/LS0026/chapter/1k6tnujez7ho3'

merge('eeaee2ba1671','7e40969e0fb8','景泰四年允澎使团来贡与同年贡物议价清单，数量只取今所贡。')
merge('ad185d44a676','52eb08e9609e','弘治十一年末李荪种马使团与十二年初收贡赏赉。')
merge('d3b9dadd3821','dd812769484f','同卷朝鲜姜士弼贺登极长至使团与冬至日概述同一贡入。')
merge('88bc2519f70c','cb63590d61c1','同一1724年安南范谦益使团由桂林进京及后续收贡。')
merge('e6bdf7f027c7','7134a364927b','1672年暹罗抵粤核贡额与1673年进京表贡请印。')
reject('bdd7997cae26','天方等处合记是同一火者哈只使团后续，合入6b8a48720c17两国事件的来源，不单造天方等处这一国家。')
merge('0e3c06cb9008','2b70c8e65357','1792年同一廓尔喀降后使团，后条明载驯象五只；其中分赐西藏二只不从贡入总量扣除。')
merge('8d87792d2b07','8a6172493fc7','1798年正月同一琉球尚温使团贡入与两日后答敕。')
merge('eea28cd71a48','cc9cbbfc871e','1831年正月朝鲜贡使所送布匹的抬送案，补入当月三节岁贡的物品，不按案件另计使团。')
merge('09c5b634ac0f','85625c4b49cc','1853年缅甸贡使十一月免来京并收象，十二月同批收贡的简记。')
merge(O[1598]['candidate_id'],'bec44504be76','1814年补贡两船漂散后1815年赴京；另起补贡船明确留粤抵1816年，因此1815年京师收贡归前一使团。')
merge('0260382d52c5','740f9f9e9830','1736年三节岁贡的二月核收移准，余黄细苎补入同批实物。')

# Two missions are explicitly distinguished in the same passage. Preserve that
# identity in an editorial locator before the unchanged original quotation.
for rid,envoys in {
 'd90dca6c6ab6':['李荣','程鹏'],'ae87d4d2bc78':['沈贞','成希颜'],
 'e64b1046e0b4':['李长坤','柳希渚'],'52970da8288e':['孙澍','沈顺径'],
 '9693683ed076':['申继宗','尹希仍'],'f0f4c5f078e8':['金万钧','元混']}.items():
    for e,n in zip(DEC[rid]['events'],envoys):
        assert n in B[rid]['compact'];e['envoy_locator']=n

if __name__=='__main__':save()
