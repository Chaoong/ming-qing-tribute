"""Rebuild nine-column event database using explicit evidence decisions.

Python 3.10+, standard library only. No network or model call needed for rebuild.
"""
import argparse,collections,csv,hashlib,json,re,sys
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parent
import legacy_parser as E
sys.modules['extract_shilu']=E
from legacy_wiki_parser import norm
HEADERS=['年份','王朝','朝贡国','物品','来源题名','卷号','史料原文','转录来源','来源连接']
COMMIT='4a6d6f2088825f132521d848c2ea86cf9c9a7620'

def load(n):return json.loads((ROOT/'data'/n).read_text(encoding='utf-8'))
def canonical(c):return '琉球' if c in ['琉球','琉球（中山）'] else c
def fmt(g):return g['name']+'（'+g['quantity']+(' '+g['unit'] if g['unit'] else '')+'）'
def link(r):
    if r.get('source_url'):return r['source_url']
    u='https://github.com/garychowcmu/daizhigev20/blob/'+COMMIT+'/史藏/别史/'+r['file']
    return quote(u,safe=':/')+'#L'+str(r['line_start'])+'-L'+str(r['line_end'])
def title(r):
    b=r['book']
    if b=='清实录宣统朝政纪':return '《宣统政纪》'
    if b=='清实录太宗文皇帝实录':return '《清太宗文皇帝实录》'
    return '《'+b.replace('明实录','明').replace('清实录','清')+'》'
def source(r):return '维基文库（固定修订版）' if r.get('source_url') else 'GitHub：garychowcmu/daizhigev20（固定提交）'
def write_csv(p,headers,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=headers,lineterminator='\r\n');w.writeheader();w.writerows(rows)

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    C={r['candidate_id']:r for r in load('candidates.json')};D=load('decisions.json');M=load('merges.json')
    assert set(C)==set(D),'Every candidate requires an explicit include/exclude decision'
    nodes={};byrid=collections.defaultdict(list);parent={};extra=collections.defaultdict(set)
    for rid,d in D.items():
        if d['decision']!='include':continue
        for i,e in enumerate(d['events']):
            k=f'{rid}:{i}';nodes[k]={'rid':rid,'index':i,**e};parent[k]=k;byrid[rid].append(k)
    def find(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    def union(a,b):
        a=find(a);b=find(b)
        if a!=b:parent[b]=a
    linkage=[]
    for m in M:
        keep=byrid.get(m['keep'],[]);other=byrid.get(m['other'],[])
        if not keep:raise ValueError('Merge keeper excluded: '+str(m))
        if other:
            matched=0
            for b in other:
                targets=[a for a in keep if canonical(nodes[a]['country'])==canonical(nodes[b]['country'])]
                if len(targets)>1:
                    # The prior episode spells out An Hu's horse mission separately.
                    if m['keep']=='665e3acf10ee':targets=[keep[1]]
                    else:raise ValueError('Ambiguous multi-mission merge: '+str(m))
                if len(targets)==1:union(targets[0],b);matched+=1;linkage.append(m|{'keep_event':targets[0],'other_event':b})
            if not matched:raise ValueError('No shared country in merge: '+str(m))
        else:
            targets=keep
            if len(keep)>1:
                names=C[m['other']]['polities'];targets=[a for a in keep if canonical(nodes[a]['country']) in names]
                if not targets:targets=keep
            for a in targets:extra[a].add(m['other'])
            linkage.append(m|{'evidence_only':True})
    groups=collections.defaultdict(list)
    for k in nodes:groups[find(k)].append(k)
    rows=[];events=[]
    for root,keys in groups.items():
        keep=nodes[root];rids=list(dict.fromkeys(nodes[k]['rid'] for k in keys))
        evidence=rids+sorted(set().union(*(extra[k] for k in keys))-set(rids))
        goods=collections.OrderedDict();yearlist=[]
        for k in keys:
            n=nodes[k];d=D[n['rid']];r=C[n['rid']]
            year=d.get('year_override',r['year']);assert year is not None,n
            yearlist.append(year)
            for g in n['items']:
                assert g['name'] and g['quantity'] and '待核' not in str(g),g
                old=goods.get(g['name'])
                if old and old['quantity']!='未载' and g['quantity']!='未载' and old!=g:raise ValueError(('conflicting quantities',keys,old,g))
                if not old or g['quantity']!='未载':goods[g['name']]=g
        country=keep['country'];year=min(yearlist)
        # Event data reflects an actual receipt, not the earlier request to send it.
        if any(x=='1686909ad170' for x in rids):year=1871
        texts=[];titles=[];vols=[];urls=[];sources=[]
        for rid in evidence:
            r=C[rid];d=D[rid];t=r['text'].strip()
            if d.get('excerpt_compact'):
                needle=d['excerpt_compact'];chars=[];positions=[]
                for j,ch in enumerate(t):
                    if not re.match(r'[\s。．｡，、；：·○△]',ch):chars.append(norm(ch) if r.get('source_url') else ch);positions.append(j)
                q=''.join(chars);a=q.find(needle)
                assert a>=0,('excerpt missing',rid)
                t=t[positions[a]:positions[a+len(needle)-1]+1]
            texts.append('【'+title(r)+' 卷'+r['volume']+'】\n'+t)
            titles.append(title(r));vols.append(r['volume']);urls.append(link(r));sources.append(source(r))
        row={'年份':year,'王朝':'明' if C[rids[0]]['book'].startswith(('明','崇祯')) else '清','朝贡国':country,
             '物品':'；'.join(fmt(g) for g in goods.values()),'来源题名':'；'.join(titles),'卷号':'；'.join(vols),
             '史料原文':'\n\n'.join(texts),'转录来源':'；'.join(sources),'来源连接':'\n'.join(urls)}
        if keep.get('envoy_locator'):
            row['史料原文']='【编者定位：本行对应原文中的“'+keep['envoy_locator']+'”使团；下引原文合载数团】\n'+row['史料原文']
        rows.append(row);events.append({'event_id':root,'candidate_ids':evidence,'merged_events':keys,'row':row,'items':list(goods.values())})
    events.sort(key=lambda e:(e['row']['年份'],e['row']['王朝'],e['row']['朝贡国'],e['event_id']))
    rows=[e['row'] for e in events]
    # Independent missions may share year/country/items, but cannot be collapsed by those fields.
    dup=collections.defaultdict(list)
    for e in events:dup[tuple(str(e['row'][h]) for h in HEADERS)].append(e['event_id'])
    duplicates=[x for x in dup.values() if len(x)>1]
    (out/'identical_rows.json').write_text(json.dumps(duplicates,ensure_ascii=False,indent=2))
    (out/'events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2))
    (out/'payload.json').write_text(json.dumps({'tribute_data.cvs':{'headers':HEADERS,'rows':rows}},ensure_ascii=False))
    write_csv(out/'tribute_data.cvs',HEADERS,rows)
    audit=[]
    for rid,r in C.items():
        d=D[rid];audit.append({'候选编号':rid,'判定':'纳入或合并' if d['decision']=='include' else '不单独入表','理由':d['reason'],'年份':d.get('year_override',r['year']) or '',
          '来源题名':title(r),'卷号':r['volume'],'史料原文':r['text'],'来源连接':link(r)})
    write_csv(out/'candidate_audit.csv',list(audit[0]),audit)
    (out/'merge_audit.json').write_text(json.dumps(linkage,ensure_ascii=False,indent=2))
    counts=collections.Counter(r['王朝'] for r in rows)
    stats={'candidate_passages':len(C),'included_passages':sum(d['decision']=='include' for d in D.values()),'excluded_passages':sum(d['decision']=='exclude' for d in D.values()),
        'event_rows':len(rows),'dynasties':dict(counts),'years':[min(r['年份'] for r in rows),max(r['年份'] for r in rows)],
        'countries':len(set(r['朝贡国'] for r in rows)),'rows_with_reported_quantity':sum(any(g['quantity']!='未载' for g in e['items']) for e in events),
        'rows_all_quantities_unreported':sum(all(g['quantity']=='未载' for g in e['items']) for e in events),'identical_row_groups':len(duplicates)}
    (out/'statistics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2));print(json.dumps(stats,ensure_ascii=False))
    return events
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'output');a=p.parse_args();build(a.out)
