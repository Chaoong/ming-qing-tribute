"""Optional downloader. Fixed commit/revisions only; never execute source text.

The distributed ZIP already contains the exact raw snapshots. GitHub files are
downloaded byte-for-byte and hash checked. Wiki Taizong revisions are requested
by revid; the JSON response can differ in formatting while text stays fixed.
"""
import argparse,hashlib,json,time,urllib.parse,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
COMMIT='4a6d6f2088825f132521d848c2ea86cf9c9a7620'
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'TributeResearch/1.0 (public historical text; conservative single-threaded retrieval)'})
    with urllib.request.urlopen(req,timeout=60) as r:return r.read()
def download(out):
    out.mkdir(parents=True,exist_ok=True)
    inventory=json.loads((ROOT/'data/raw_inventory.json').read_text(encoding='utf-8'))
    for row in inventory:
        if row['provider']!='GitHub':continue
        dest=out/row['path'];dest.parent.mkdir(parents=True,exist_ok=True)
        if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()==row['sha256']:continue
        url='https://raw.githubusercontent.com/garychowcmu/daizhigev20/'+COMMIT+'/史藏/别史/'+dest.name
        raw=get(urllib.parse.quote(url,safe=':/'))
        if hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('Snapshot hash mismatch: '+dest.name)
        dest.write_bytes(raw);print(dest.name);time.sleep(.2)
    pages=json.loads((ROOT/'sources/qing_taizong_pages.json').read_text(encoding='utf-8'))
    collected=[]
    for page in pages:
        rev=page['revisions'][0];rid=rev['revid']
        query=urllib.parse.urlencode({'action':'query','prop':'revisions','revids':rid,'rvprop':'ids|content','rvslots':'main','format':'json','formatversion':2})
        doc=json.loads(get('https://zh.wikisource.org/w/api.php?'+query))
        current=doc['query']['pages'][0]
        assert current['revisions'][0]['slots']['main']['content']==rev['slots']['main']['content']
        collected.append(current);time.sleep(.2)
    (out/'qing_taizong_pages_downloaded.json').write_text(json.dumps(collected,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Taizong: all 65 fixed revision texts match bundled snapshot.')
    print('Taizu Kangxi transcription is retained in the ZIP as a dated local snapshot; this script does not replace it with a live revision.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();download(a.out)
