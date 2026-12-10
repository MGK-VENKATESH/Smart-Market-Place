"""Run the six exact/advanced-structure sessions in Module 2."""
import importlib
from pathlib import Path
from .experiments import ROOT
from .session01 import write_json

TITLES={7:'Range queries and lazy updates',8:'Persistent catalogue snapshots',9:'Suffix arrays and LCP',10:'Suffix automata',11:'Category trees and dynamic forests',12:'Offline query processing'}
def run_session(number,output=None):
    if number not in TITLES: raise ValueError('Module 2 contains sessions 7 through 12')
    module=importlib.import_module(f'marketplace.session{number:02d}')
    return module.run_session(output)
def run_all(output=None,progress=None):
    root=Path(output) if output else ROOT/'results'
    complete=[]
    for number,title in TITLES.items():
        result=run_session(number,root/f'session{number:02d}')
        complete.append({'session':number,'title':title,'status':'passed','run_utc':result['run_utc']})
        if progress: progress(number,title)
    manifest={'module':2,'status':'passed','sessions':complete,'coverage':'Fenwick/lazy segment tree, path-copying persistence, suffix array/LCP reference with DC3 guided trace, suffix automaton, HLD with link-cut guided trace, Mo and sqrt decomposition.'}
    write_json(root/'module02.json',manifest)
    return manifest
