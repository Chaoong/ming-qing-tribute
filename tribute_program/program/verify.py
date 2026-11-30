"""Validate the authored table against closed decisions and source snapshots."""
import csv,hashlib,json,re
from pathlib import Path
from build_database import HEADERS,ROOT,load

def verify(out,raw=None):
    C={r['candidate_id']:r for r in load('candidates.json')};D=load('decisions.json')
    assert set(C)==set(D)
    assert all(d['decision'] in ('include','exclude') for d in D.values())
    events=json.loads((out/'events.json').read_text(encoding='utf-8'))
    with (out/'tribute_data.cvs').open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f);assert reader.fieldnames==HEADERS;rows=list(reader)
    assert len(rows)==len(events)
    assert len({tuple(r[h] for h in HEADERS) for r in rows})==len(rows)
    numbers=0;items=0;shared=0
    for r,e in zip(rows,events):
        assert r=={k:str(v) for k,v in e['row'].items()}
        assert all(r[h].strip() for h in HEADERS)
        assert re.fullmatch(r'1[3-9]\d\d',r['年份'])
        assert r['王朝'] in ('明','清')
        assert '待核' not in r['物品'] and '自动抽取未解析' not in r['物品']
        assert len(r['史料原文'])<32767
        assert all(u.startswith('https://') for u in r['来源连接'].splitlines())
        assert len(r['来源题名'].split('；'))==len(r['卷号'].split('；'))==len(r['来源连接'].splitlines())
        assert all(g['name'] not in ['贡物','贡品','礼物','物品未载','土物'] for g in e['items'])
        q=''.join(C[i]['compact'] for i in e['candidate_ids'])
        for g in e['items']:
            items+=1
            if g['name']=='方物':assert '方物' in q
            if g['quantity']=='未载':assert not g['unit']
            else:numbers+=1;assert g['unit'] or any(x in g['quantity'] for x in ['未载','各'])
        if any('合计' in g['quantity'] for g in e['items']):shared+=1
    checked=[]
    inventory=ROOT/'data/raw_inventory.json'
    if raw and inventory.exists():
        for entry in load('raw_inventory.json'):
            p=raw/entry['path'];assert p.exists(),p
            assert hashlib.sha256(p.read_bytes()).hexdigest()==entry['sha256'],p
            checked.append(entry['path'])
    report={'rows':len(rows),'columns':HEADERS,'all_candidates_closed':len(C),
        'item_entries':items,'item_entries_with_reported_quantity_or_shared_total':numbers,
        'rows_with_only_cross_country_total_restriction':shared,'identical_rows':0,
        'raw_snapshot_hashes_verified':len(checked),
        'csv_sha256':hashlib.sha256((out/'tribute_data.cvs').read_bytes()).hexdigest(),
        'checks_passed':True,
        'meaning':'结构、闭合判定、逐行导出一致性与源文件哈希校验；不能替代影印本校勘或证明历史事件零漏收。'}
    (out/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False));return report

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'output');p.add_argument('--raw',type=Path)
    a=p.parse_args();verify(a.out,a.raw)
