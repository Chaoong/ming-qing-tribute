import sys,json,re
from review_tools import *
O=[B[k] for k in json.loads((ROOT/'data/other_queue_ids.json').read_text())]
for i in range(int(sys.argv[1]),min(int(sys.argv[2]),len(O))):
 r=O[i];s=r['compact'];print(f'{i}|{r["year"]}|{r["book"]}:{r["volume"]}')
 if len(s)<=350:print(s)
 else:
  spans=[]
  import legacy_parser as P
  for m in P.PATR.finditer(s):
   lo=max(0,m.start()-15);hi=min(len(s),m.end()+190)
   if spans and lo<=spans[-1][1]:spans[-1]=(spans[-1][0],max(hi,spans[-1][1]))
   else:spans.append((lo,hi))
  print(' [节录] '.join(s[a:b] for a,b in spans))
