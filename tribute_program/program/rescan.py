"""Repeat candidate discovery in isolation; preserve the reviewed dataset."""
import argparse,json,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT.parent/'rescan_output');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    raw=ROOT.parent/'raw'
    with tempfile.TemporaryDirectory(prefix='tribute-rescan-') as td:
        work=Path(td)/'program';shutil.copytree(ROOT,work,ignore=shutil.ignore_patterns('__pycache__','output'))
        def run(name,*args):subprocess.run([sys.executable,str(work/name),*map(str,args)],check=True)
        run('scan.py','--corpus',raw/'github','--extra',raw/'extra')
        run('residual_scan.py','--corpus',raw/'github')
        run('supplemental_scan.py','--corpus',raw/'github','--extra',raw/'extra')
        C=json.loads((work/'data/candidates.json').read_text());R=json.loads((work/'data/residual_candidates.json').read_text())
        byid={r['candidate_id']:r for r in C+R};frozen=json.loads((ROOT/'data/decisions.json').read_text())
        for name in ['candidates.json','residual_candidates.json','supplemental_fulltext_hits.json','chongzhen_fullscan.json','source_manifest.json','supplemental_manifest.json']:
            shutil.copy2(work/'data'/name,a.out/name)
        result={'discovered_candidates':len(byid),'reviewed_snapshot_candidates':len(frozen),'new_ids_requiring_a_new_review':sorted(set(byid)-set(frozen)),
                'frozen_ids_not_rediscovered':sorted(set(frozen)-set(byid)),
                'main_table_modified':False,'note':'新候选绝不自动写成未载，也不自动追加主表。'}
        (a.out/'comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(result,ensure_ascii=False))
