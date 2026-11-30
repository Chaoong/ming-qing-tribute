"""Reproducible, conservative index of tribute passages in public shilu transcriptions.
An index hit is NOT automatically an accepted tribute event.
"""
import re,json,pathlib,hashlib,bisect,collections
ROOT=pathlib.Path(__file__).resolve().parent
CN='元正一二三四五六七八九十百千零〇○两廿卅拾佰贰'
STEMS='甲乙丙丁戊己庚辛壬癸'
BRANCHES='子丑寅卯辰巳午未申酉戌亥'
ERA={'洪武':1368,'建文':1399,'永乐':1403,'洪熙':1425,'宣德':1426,'正统':1436,'景泰':1450,'天顺':1457,'成化':1465,'弘治':1488,'正德':1506,'嘉靖':1522,'隆庆':1567,'万历':1573,'泰昌':1620,'天启':1621,'崇祯':1628,'天命':1616,'天聪':1627,'崇德':1636,'顺治':1644,'康熙':1662,'雍正':1723,'乾隆':1736,'嘉庆':1796,'道光':1821,'咸丰':1851,'同治':1862,'光绪':1875,'宣统':1909,'至正':1341}
POLITIES={
 '高丽':['高丽','高麗'],'朝鲜':['朝鲜','朝鮮'],'琉球':['琉球','琉毬','琉球'],'日本':['日本'],
 '安南':['安南'],'越南':['越南'],'占城':['占城'],'真腊':['真腊','真臘'],'暹罗':['暹罗','暹羅'],'爪哇':['爪哇'],
 '满剌加':['满剌加','滿剌加','满剌伽'],'苏门答剌':['苏门答剌','蘇門答剌','须文达那'],'浡泥':['浡泥','渤泥','勃泥'],'三佛齐':['三佛齐','三佛齊'],
 '苏禄':['苏禄','蘇祿'],'南掌':['南掌'],'缅甸':['缅甸','緬甸'],'廓尔喀':['廓尔喀','廓爾喀'],'孟加剌':['孟加剌','榜葛剌'],'锡兰山':['锡兰山','錫蘭山'],
 '古里':['古里'],'柯枝':['柯枝'],'小葛兰':['小葛兰','小葛蘭'],'大葛兰':['大葛兰','大葛蘭'],'溜山':['溜山'],'彭亨':['彭亨'],'苏门答腊阿鲁':['阿鲁国','阿魯國'],
 '渤泥':['婆罗国','婆羅國'],'娑罗':['娑罗国','娑羅國'],'西洋琐里':['西洋琐里','西洋瑣里'],'古麻剌朗':['古麻剌朗'],
 '三屿':['三屿国','三嶼國'],'南巫里':['南巫里'],'阿丹':['阿丹'],'天方':['天方'],'忽鲁谟斯':['忽鲁谟斯','忽魯謨斯'],
 '木骨都束':['木骨都束'],'卜剌哇':['卜剌哇'],'竹步':['竹步'],'卜剌':['卜剌国','卜剌國'],
 '苏吉丹':['苏吉丹','蘇吉丹'],'淡巴':['淡巴国','淡巴國'],'白花':['白花国','白花國'],'甘巴里':['甘巴里']}
ALIASES={a:p for p,aa in POLITIES.items() for a in aa}
PATR=re.compile('|'.join(sorted(ALIASES,key=len,reverse=True)))
TRIBUTE=re.compile(r'[贡貢]|[献獻](?:方物|土物|马|馬|象|犀|麒麟)')
HEAD=re.compile(r'(?m)^[ \t　]*[（(]?(?P<title>[^\n]{0,110}?(?:实录|實錄|政纪)[（(]?卷(?:之卷)?(?:之)?(?P<v>['+CN+r']+)(?P<part>[上中下]?))[）)]?(?:卷?终|完|敕修|（梁本）|昭|六月无)?[）)]?[ \t　]*(?=$|万历|乾隆)')
DATE=re.compile('('+ '|'.join(ERA)+')(['+CN+']+)年(?:['+STEMS+']['+BRANCHES+'])?[春夏秋冬孟仲季]?((?:闰)?['+CN+']+)月(['+STEMS+']['+BRANCHES+'])?(朔)?')
MONTH=re.compile(r'^[春夏秋冬]?(闰?['+CN+']+)月(['+STEMS+']['+BRANCHES+'])(朔)?')
DAY=re.compile(r'^(['+STEMS+']['+BRANCHES+'])(?:朔)?')
def cn(s):
 s=s.replace('元','一').replace('正','一').replace('廿','二十').replace('卅','三十').replace('两','二').replace('拾','十').replace('佰','百').replace('贰','二')
 digs={'零':0,'〇':0,'○':0,'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9}
 total=0;n=0
 for c in s:
  if c in digs:n=digs[c]
  elif c in '十百千':total+=(n or 1)*{'十':10,'百':100,'千':1000}[c];n=0
  else:raise ValueError(s)
 return total+n
def compact(s):return re.sub(r'[\s。．｡，、；：·]','',s).strip('○△')
def analyze_book(f):
 t=f.read_text(encoding='utf-8-sig'); newlines=[-1]+[m.start() for m in re.finditer('\n',t)]
 def line(pos):return bisect.bisect_right(newlines,pos)
 heads=list(HEAD.finditer(t));out=[];volumes=[];dates_missing=[];seen=set();duplicate=0
 for i,h in enumerate(heads):
  v=cn(h['v']); vp=str(v)+h['part'];start=h.end();end=heads[i+1].start() if i+1<len(heads) else len(t)
  raw=t[start:end]
  if len(compact(raw))<30:continue
  # Split entry markers, and separate standalone full-date / month headings.
  boundaries=[0]+[m.end() for m in re.finditer('[○△]',raw)]
  boundaries += [m.start() for m in re.finditer(r'(?m)^[ \t　]*(?:'+ '|'.join(ERA)+r')[。\s]*['+CN+r']+年',raw)]
  boundaries += [m.start() for m in re.finditer(r'(?m)^[ \t　]*[春夏秋冬]?(?:闰)?['+CN+r']+月[。\s]*['+STEMS+']['+BRANCHES+']',raw)]
  boundaries=sorted(set(boundaries))+[len(raw)]
  context=None;day='';hasdate=False;bodylen=len(compact(raw));header_text=''
  for j,a in enumerate(boundaries[:-1]):
   b=boundaries[j+1];s=raw[a:b].strip();c=compact(s)
   if not c:continue
   d=DATE.match(c)
   if d is None and context is None:
    ds=list(DATE.finditer(c))
    # Introductory biographies end with the actual reign/month header.
    ds=[x for x in ds if x.group(4)]
    if ds:d=ds[-1]
   if d:
    era,yn,month,day,shuo=d.groups();ynum=cn(yn)
    context={'year':ERA[era]+ynum-1,'era':era,'era_year':yn,'month':month};day=day or '';hasdate=True;header_text=d.group()
   else:
    mm=MONTH.match(c)
    if mm and context:context=context|{'month':mm.group(1)};day=mm.group(2)
    dd=DAY.match(c)
    if dd:day=dd.group(1)
   if not(TRIBUTE.search(c) and PATR.search(c)):continue
   ps=list(dict.fromkeys(ALIASES[m.group()] for m in PATR.finditer(c)))
   # Duplicate printed volumes often repeat the same source entry verbatim.
   key=(vp,c)
   if key in seen:duplicate+=1;continue
   seen.add(key)
   rid=hashlib.sha256((f.name+'|'+vp+'|'+c).encode()).hexdigest()[:12]
   record={'candidate_id':rid,'book':f.stem,'file':f.name,'volume':vp,'line_start':line(start+a),'line_end':line(start+b),'year':context['year'] if context else None,'era':context['era'] if context else '', 'era_year':context['era_year'] if context else '', 'month':context['month'] if context else '', 'day':day,'date_header':header_text,'polities':ps,'text':s,'compact':c}
   out.append(record)
  volumes.append({'book':f.stem,'volume':vp,'volume_number':v,'line_start':line(h.start()),'body_characters':bodylen,'has_date':hasdate})
  if not hasdate and any(x['volume']==vp for x in out):dates_missing.append(vp)
 return out,volumes,{'book':f.stem,'characters':len(t),'headings':len(heads),'body_sections':len(volumes),'distinct_volume_numbers':len({v['volume_number'] for v in volumes}),'minimum_volume':min((v['volume_number'] for v in volumes),default=0),'maximum_volume':max((v['volume_number'] for v in volumes),default=0),'candidate_passages':len(out),'duplicate_hits_removed':duplicate,'undated_candidates':sum(x['year'] is None for x in out),'undated_volumes':sorted(set(dates_missing))}
def main():
 allrows=[];vols=[];stats=[]
 for f in sorted(ROOT.glob('*实录.txt')):
  if '崇祯' in f.name:continue # not the official Ming shilu; preserve separately in source inventory.
  r,v,s=analyze_book(f);allrows+=r;vols+=v;stats.append(s);print(json.dumps(s,ensure_ascii=False),flush=True)
 for n,obj in [('candidates',allrows),('volumes',vols),('parse_stats',stats)]: (ROOT/(n+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2))
 print('TOTAL',len(allrows),'DATED',sum(r['year'] is not None for r in allrows))
if __name__=='__main__':main()
