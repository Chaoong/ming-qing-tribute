"""Scan complete archived electronic texts; retain all country/action hits for review.

No candidate is a database record until a recorded editorial decision accepts it.
Usage: python scan.py --corpus /path/to/shilu_expansion
"""
import argparse, bisect, collections, hashlib, importlib.util, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
import legacy_parser as E

def dump(name,obj):
    (ROOT/'data'/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--corpus',type=Path,required=True)
    ap.add_argument('--extra',type=Path)
    a=ap.parse_args()
    # Permit variant numeral glyphs and headings followed immediately by body text.
    E.HEAD=re.compile(r'(?m)^[ \t　]*[（(]?(?P<title>[^\n○△]{0,110}?(?:实录|實錄|政纪)[（(]?卷(?:之卷)?(?:之)?(?P<v>['+E.CN+r']+)(?P<part>[上中下]?))[）)]?')
    files=sorted(a.corpus.glob('*实录.txt'))+sorted(a.corpus.glob('*政纪.txt'))
    if a.extra:
        files+=list(a.extra.glob('清太祖武皇帝实录.txt'))
    rows=[]; manifests=[]; vols=[]
    for f in files:
        if '崇祯' in f.name:
            # Separately supplied legacy parser handles this non-official annal.
            continue
        rr,v,s=E.analyze_book(f)
        rows+=rr; vols+=v
        manifests.append(s|{'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size})
    # Preserve the 65 fixed Wiki revisions used for Qing Taizong.
    old=ROOT/'sources'/'qing_taizong_pages.json'
    spec=importlib.util.spec_from_file_location('extract_shilu',ROOT/'legacy_parser.py')
    import sys
    sys.modules['extract_shilu']=E
    import legacy_wiki_parser as W
    W.ROOT=ROOT/'sources'
    wr=W.extract()
    rows+=wr
    pages=json.loads(old.read_text())
    manifests.append({'book':'清实录太宗文皇帝实录','file':old.name,'sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'bytes':old.stat().st_size,'distinct_volume_numbers':len(pages),'maximum_volume':65,'candidate_passages':len(wr),'source':'Wikisource fixed oldid per volume'})
    # Every old candidate remains visible even if its paragraph boundaries changed.
    oldrows=[]
    for n in ['candidates.json','wikisource_candidates.json','chongzhen_candidates.json']:
        p=ROOT/'sources'/n
        if p.exists():oldrows+=json.loads(p.read_text())
    bykey={(r['book'],r['volume'],r['compact']):r for r in oldrows}
    seen=set(); unique=[]
    for r in rows:
        k=(r['book'],r['volume'],r['compact'])
        if k in seen:continue
        seen.add(k)
        if k in bykey:r['candidate_id']=bykey[k]['candidate_id']
        unique.append(r)
    newkeys=set(seen)
    for r in oldrows:
        k=(r['book'],r['volume'],r['compact'])
        if k not in seen:
            unique.append(r|{'legacy_boundary_only':True}); seen.add(k)
    unique.sort(key=lambda r:(r['book'],int(re.sub(r'\D','',r['volume']) or 0),r.get('line_start',0),r['candidate_id']))
    dump('candidates.json',unique); dump('source_manifest.json',manifests); dump('volumes.json',vols)
    dump('scan_summary.json',{'candidate_count':len(unique),'new_candidate_count':sum((r['book'],r['volume'],r['compact']) not in bykey for r in unique),'legacy_boundary_count':sum(r.get('legacy_boundary_only',False) for r in unique),'books':len(manifests)})
    print(json.dumps(json.loads((ROOT/'data/scan_summary.json').read_text()),ensure_ascii=False))

if __name__=='__main__':main()
