"""Screening excerpts; full text remains in candidates.json. No acceptance is automatic."""
import sys,json,re
from review_tools import *
import legacy_parser as P
O=[B[k] for k in json.loads((ROOT/'data/other_queue_ids.json').read_text())]
GOODS=re.compile(r'方物|[贡貢献獻进進].{0,14}(?:马|馬|象|金|银|銀|布|皮|绢|絹|硫|胡椒|狮|獅|麒麟|香|龙|龍|海青|珠|玳|龟|龜|鹿|虎|犀|文鱼|文魚|贡物|貢物|礼物|禮物)')
for i in range(int(sys.argv[1]),min(int(sys.argv[2]),len(O))):
 r=O[i];s=r['compact']
 ms=list(GOODS.finditer(s))
 if not ms:continue
 print(f'{i}|{r["year"]}|{r["book"]}:{r["volume"]}|len={len(s)}')
 if len(s)<=440:print(s);continue
 spans=[]
 for m in ms:
  lo=max(0,m.start()-100);hi=min(len(s),m.end()+150)
  # Avoid spending the review window on unconnected domestic entries in whole-volume hits.
  if len(s)>1500 and not P.PATR.search(s[max(0,m.start()-180):m.end()+180]):continue
  if spans and lo<=spans[-1][1]:spans[-1]=(spans[-1][0],max(hi,spans[-1][1]))
  else:spans.append((lo,hi))
 print(' [节录] '.join(s[a:b] for a,b in spans))
