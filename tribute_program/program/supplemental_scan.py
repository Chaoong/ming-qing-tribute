"""Full-text safety scans for the supplementary Chongzhen/Taizu/Xuantong texts.

These hits are evidence only. No hit is automatically admitted to the main CSV.
"""
import argparse,bisect,hashlib,json,re
from pathlib import Path
import legacy_parser as E
ROOT=Path(__file__).resolve().parent

def run(corpus,extra):
    outputs=[];manifest=[]
    for f in [corpus/'明实录崇祯实录.txt', extra/'清太祖高皇帝实录_康熙本_维基文库.txt', extra/'清太祖武皇帝实录.txt',corpus/'清实录宣统朝政纪.txt']:
        if not f.exists():
            if '崇祯' in f.name:f=next(corpus.glob('*崇祯*.txt'))
            else:raise FileNotFoundError(f)
        t=f.read_text(encoding='utf-8-sig');rows=[]
        # Scan every character, including text outside machine-recognized volumes.
        hits=list(re.finditer(r'贡|貢|献|獻',t))
        for i,m in enumerate(hits):
            a=max(0,m.start()-180);b=min(len(t),m.end()+260)
            s=t[a:b]
            rows.append({'file':f.name,'offset':m.start(),'line':t.count('\n',0,m.start())+1,'keyword':m.group(),'context':s})
        outputs+=rows
        manifest.append({'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size,'full_text_keyword_hits':len(rows)})
    (ROOT/'data/supplemental_fulltext_hits.json').write_text(json.dumps(outputs,ensure_ascii=False,indent=2))
    (ROOT/'data/supplemental_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    # Chongzhen uses two-space entry separators instead of circles.
    f=next(corpus.glob('*崇祯*.txt'));t=f.read_text(encoding='utf-8-sig');heads=list(re.finditer(r'崇祯实录卷之(['+E.CN+']+)',t));out=[]
    for i,h in enumerate(heads):
        vol=E.cn(h[1]);body=t[h.end():heads[i+1].start() if i+1<len(heads) else len(t)]
        for m in re.finditer(r'[^\n]+',body):
            for s in re.split(r'[ \t　]{2,}',m.group()):
                c=E.compact(s)
                if E.PATR.search(c) and E.TRIBUTE.search(c):
                    out.append({'book':f.stem,'volume':str(vol),'year':1627+vol,'text':s,'compact':c})
    (ROOT/'data/chongzhen_fullscan.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
    print('fulltext keyword hits',len(outputs),'Chongzhen country/tribute clauses',len(out))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--corpus',type=Path,required=True);p.add_argument('--extra',type=Path,required=True);a=p.parse_args();run(a.corpus,a.extra)
