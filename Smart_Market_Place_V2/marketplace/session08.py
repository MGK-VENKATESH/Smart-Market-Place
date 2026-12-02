"""L08_T08: path-copying persistent catalogue snapshots."""
from .advanced_structures import PersistentSumTree
from .experiments import ROOT, save_result

def run_session(output=None):
    stock=[8,3,12,5,7,2,9,4]; tree=PersistentSumTree(stock)
    v1=tree.update(0,1,0); v2=tree.update(v1,4,15)
    rows=[]
    for version in (0,v1,v2): rows.append({'version':version,'total_stock':tree.range_sum(version,0,len(stock)),'first_four':tree.range_sum(version,0,4)})
    assert rows==[{'version':0,'total_stock':50,'first_four':28},{'version':1,'total_stock':47,'first_four':25},{'version':2,'total_stock':55,'first_four':25}]
    return save_result(8,{'title':'Persistent catalogue snapshots','initial_stock':stock,'versions':rows,'updates':[{'from':0,'to':v1,'index':1,'new_value':0},{'from':v1,'to':v2,'index':4,'new_value':15}],'correctness':{'old_version_unchanged':tree.range_sum(0,0,8)==50,'latest_version_total':55},'complexity':{'build':'O(n)','point_update':'O(log n) new nodes','range_sum':'O(log n) for canonical segment decomposition','space_per_update':'O(log n) nodes; unchanged subtrees are shared'},'explanation':'Path copying creates a new root and copies only nodes along the updated path. V0 and V1 remain queryable after later updates. This is a persistent immutable snapshot, unlike overwriting a single mutable tree.'},output)
