"""L12_T12: Mo's offline range-distinct queries and sqrt decomposition."""
from .advanced_structures import mo_distinct,sqrt_range_sum
from .experiments import save_result

def run_session(output=None):
    events=['P1','P2','P1','P3','P2','P4','P1','P3','P3','P2']
    queries=[(0,4),(2,7),(4,10),(0,10),(5,5)]
    observed,movement=mo_distinct(events,queries)
    expected=[len(set(events[l:r])) for l,r in queries]
    assert observed==expected
    numeric=[5,2,7,1,9,3,4,8,6,2]
    ranges=[(0,10),(2,7),(4,4),(7,10)]
    block=[{'range':[l,r],'expected':sum(numeric[l:r]),'sqrt_sum':sqrt_range_sum(numeric,l,r)} for l,r in ranges]
    assert all(x['expected']==x['sqrt_sum'] for x in block)
    return save_result(12,{'title':'Offline query processing and exact service review','event_product_ids':events,'distinct_queries':[{'range':[l,r],'expected':e,'mo_answer':o} for (l,r),e,o in zip(queries,expected,observed)],'mo_pointer_movement':movement,'naive_scan_elements':sum(r-l for l,r in queries),'sqrt_decomposition_sum_checks':block,'complexity':{'Mo_sort':'O(q log q)','Mo_movement':'O((n+q)*sqrt(n)) typical bound for block ordering','sqrt_decomposition_range_sum':'O(sqrt(n))','naive_each_query':'O(range length)'},'explanation':'Mo’s algorithm is for a known batch of offline queries and reorders intervals to reduce add/remove operations. Square-root decomposition splits an array into blocks and combines whole-block summaries with boundary scans. Online queries may instead need Fenwick or segment trees.'},output)
