"""L07_T07: Fenwick and lazy segment tree exact range analytics."""
from .advanced_structures import FenwickTree, LazySegmentTree
from .experiments import ROOT, save_result

def run_session(output=None):
    values=[12,7,5,9,4,11,6,8]
    fen=FenwickTree(values); seg=LazySegmentTree(values); oracle=values[:]
    checks=[]
    for l,r in [(0,8),(2,5),(4,4),(7,8)]:
        expected=sum(oracle[l:r]); checks.append({'range':[l,r],'expected':expected,'fenwick':fen.range_sum(l,r),'segment':seg.range_sum(l,r)})
    seg.range_add(1,6,3)
    for i in range(1,6): oracle[i]+=3; fen.add(i,3)
    update={'range_add':[1,6,3],'expected_total':sum(oracle),'fenwick_total':fen.range_sum(0,8),'segment_total':seg.range_sum(0,8)}
    assert all(x['expected']==x['fenwick']==x['segment'] for x in checks) and update['expected_total']==update['fenwick_total']==update['segment_total']
    return save_result(7,{'title':'Range queries and lazy updates','input_daily_sales':values,'range_checks':checks,'update_check':update,'complexity':{'Fenwick point_update':'O(log n)','Fenwick range_sum':'O(log n)','lazy segment range_add/range_sum':'O(log n)','naive range_sum':'O(n)'},'explanation':'Fenwick is compact for point updates and prefix/range sums. Lazy segment trees support range updates while deferring propagation; empty and boundary ranges are half-open.'},output)
