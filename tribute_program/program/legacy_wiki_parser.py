import json,re,hashlib,urllib.parse
import extract_shilu as E
ROOT=E.ROOT
# Matching normalisation only; original traditional text is always retained.
T2S=dict(zip('貢國鮮進來馬賜賞禮題歲銀兩織紬綿緞疋絹紙張領魚鷹獻書謝後華繡錦羅將諭請說徵遼東歸聰閏見遣饋納車載從軍師俘歲貂冊爾殿為與數條錫銅鐵內減罷詔鞍帶龍頭黃黑紅藍綠黃金方物',
            '贡国鲜进来马赐赏礼题岁银两织紬绵缎疋绢纸张领鱼鹰献书谢后华绣锦罗将谕请说征辽东归聪闰见遣馈纳车载从军师俘岁貂册尔殿为与数条锡铜铁内减罢诏鞍带龙头黄黑红蓝绿黄金方物'))
def norm(s):return s.translate(str.maketrans(T2S))
def extract():
 pages=json.loads((ROOT/'qing_taizong_pages.json').read_text());records=[];seen=set()
 for p in pages:
  title=p['title'];rev=p['revisions'][0];text=rev['slots']['main']['content'];vol=E.cn(title.split('卷之')[-1])
  hs=list(re.finditer(r'(?m)^.*?／編年／清實錄／太宗文皇帝實錄／[^\n]*',text))
  for i,h in enumerate(hs):
   meta=h.group();em=re.search(r'(天命|天聰|崇德)(['+E.CN+']+)年',meta)
   if not em:continue
   era=norm(em.group(1));year=E.ERA[era]+E.cn(em.group(2))-1
   parts=meta.split('／');month=norm(parts[6]).replace('月','') if len(parts)>6 else ''
   dm=re.search(r'／(\d+)日',meta);day_numeric=dm.group(1) if dm else ''
   body=text[h.end():hs[i+1].start() if i+1<len(hs) else len(text)]
   for chunk in body.split('○'):
    c=E.compact(norm(chunk));c=re.split('大清太宗.*实录卷',c)[0]
    if not(E.TRIBUTE.search(c) and E.PATR.search(c)):continue
    key=(vol,c)
    if key in seen:continue
    seen.add(key)
    rid=hashlib.sha256((title+'|'+c).encode()).hexdigest()[:12]
    sm=E.DAY.match(c)
    records.append({'candidate_id':rid,'book':'清实录太宗文皇帝实录','file':'wikisource_qing_taizong','volume':str(vol),'line_start':0,'line_end':0,'year':year,'era':era,'era_year':em.group(2),'month':month,'day':sm.group(1) if sm else '', 'lunar_day':day_numeric,'date_header':meta,'polities':list(dict.fromkeys(E.ALIASES[m.group()] for m in E.PATR.finditer(c))),'text':chunk.strip(),'compact':c,'source_url':'https://zh.wikisource.org/w/index.php?title='+urllib.parse.quote(title)+'&oldid='+str(rev['revid']),'source_page':re.search(r'\(P\.[^)]*\)',meta).group() if '(P.' in meta else ''})
 (ROOT/'wikisource_candidates.json').write_text(json.dumps(records,ensure_ascii=False,indent=2));print('Qing Taizong candidates',len(records))
 return records
if __name__=='__main__':extract()
