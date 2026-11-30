"""Offline entry point: python program/rebuild.py --out rebuilt"""
import argparse
from pathlib import Path
from build_database import ROOT,build
from verify import verify
if __name__=='__main__':
    p=argparse.ArgumentParser(description='从固定核查决定重建九列朝贡表，不自动接受未核候选。')
    p.add_argument('--out',type=Path,default=ROOT.parent/'rebuilt')
    a=p.parse_args();build(a.out);verify(a.out,ROOT.parent/'raw')
