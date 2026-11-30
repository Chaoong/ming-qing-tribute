"""Local review queue. Does not authorize or silently accept candidates."""
import csv,json,re,collections,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
C=json.loads((ROOT/'data/candidates.json').read_text())
B={r['candidate_id']:r for r in C}
OLD=collections.defaultdict(list)
for r in csv.DictReader(open(ROOT/'data/old_detail.csv',encoding='utf-8-sig')):OLD[r['史料条目编号'][3:]].append(r)
SEL={r['candidate_id']:r for r in json.loads((ROOT/'data/old_selected.json').read_text())}

def review_text(r,limit=0):
    s=r['compact']
    if limit and len(s)>limit:
        # Explicitly mark omitted text. Open full candidate before accepting.
        spans=[]
        for m in re.finditer('朝鲜|高丽|琉球|安南|暹罗|占城|日本|南掌|廓尔喀|越南|缅甸|苏禄|方物|贡(?:马|金|银|象|狮|麒麟|硫|胡|苏|海|文|鹰)|献(?:马|金|银|象|狮|麒麟|硫|胡|苏|海|文|鹰)',s):
            lo=max(0,m.start()-50);hi=min(len(s),m.end()+150)
            if spans and lo<=spans[-1][1]:spans[-1]=(spans[-1][0],max(hi,spans[-1][1]))
            else:spans.append((lo,hi))
        return ' …[省略]… '.join(s[lo:hi] for lo,hi in spans)
    return s

if __name__=='__main__':
    kind=sys.argv[1]; start=int(sys.argv[2]) if len(sys.argv)>2 and kind!='id' else 0;end=int(sys.argv[3]) if len(sys.argv)>3 and kind!='id' else start+100
    if kind=='old':rs=[r for r in C if r['candidate_id'] in OLD]
    elif kind=='other':rs=[r for r in C if r['candidate_id'] not in OLD]
    elif kind=='id':rs=[B[i] for i in sys.argv[2:]];start=0;end=len(rs)
    else:raise ValueError(kind)
    rs.sort(key=lambda r:(r['year'] or 0,r['book'],int(re.sub(r'\D','',r['volume']) or 0),r.get('line_start',0)))
    for i,r in enumerate(rs[start:end],start):
        oo=OLD.get(r['candidate_id'],[])
        goods=';'.join(x['物品']+':'+x['数量'] for x in oo)
        print(f"{i}|{r['candidate_id']}|{r['year']}|{r['book']}:{r['volume']}|{goods}\n{review_text(r,0 if kind=='id' else 2000)}")
