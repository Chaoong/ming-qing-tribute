"""Check newly encountered country names and non-贡 presentation verbs."""
import argparse,json,re,hashlib
from pathlib import Path
import legacy_parser as E
ROOT=Path(__file__).resolve().parent
def run(corpus):
    C=json.loads((ROOT/'data/candidates.json').read_text());D=json.loads((ROOT/'data/decisions.json').read_text());seen={(r['book'],r['volume'],r['compact']) for r in C}
    # Explicit names, never a generic 国 heuristic. Preserve geographic scope.
    # Keep names discovered during review even if their only mission was later
    # excluded (e.g. all White-Baghdad goods lost at sea). Inclusion status must
    # never shrink the next candidate scan's dictionary.
    alias_file=ROOT/'data/extended_aliases.json'
    added=json.loads(alias_file.read_text()) if alias_file.exists() else {}
    for d in D.values():
        for e in d.get('events',[]):
            n=e['country'].split('（')[0]
            if n not in E.ALIASES and len(n)>1:added[n]=n
    added.update({'倭国':'日本','倭國':'日本','琉求':'琉球','溜球':'琉球','暹国':'暹罗','暹國':'暹罗','罗斛':'暹罗','羅斛':'暹罗','暹逻':'暹罗','暹邏':'暹罗','安浪':'安南','呱哇':'爪哇'})
    E.ALIASES.update(added);E.PATR=re.compile('|'.join(sorted(E.ALIASES,key=len,reverse=True)))
    E.TRIBUTE=re.compile(r'[贡貢]|[献獻](?:方物|土物|马|馬|象|犀|麒麟)|[进進](?:[献獻]|方物|土物|马|馬|金银|金銀|礼物|禮物|香品)')
    E.HEAD=re.compile(r'(?m)^[ \t　]*[（(]?(?P<title>[^\n○△]{0,110}?(?:实录|實錄|政纪)[（(]?卷(?:之卷)?(?:之)?(?P<v>['+E.CN+r']+)(?P<part>[上中下]?))[）)]?')
    out=[]
    for f in sorted(corpus.glob('*.txt')):
        if '崇祯' in f.name or not ('实录' in f.name or '政纪' in f.name):continue
        rows,_,_=E.analyze_book(f)
        out.extend(r for r in rows if (r['book'],r['volume'],r['compact']) not in seen)
    byid={r['candidate_id']:r for r in out};out=list(byid.values())
    (ROOT/'data/residual_candidates.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
    (ROOT/'data/extended_aliases.json').write_text(json.dumps(added,ensure_ascii=False,indent=2))
    print('residual candidates',len(out),'additional aliases',added)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--corpus',type=Path,required=True);a=p.parse_args();run(a.corpus)
