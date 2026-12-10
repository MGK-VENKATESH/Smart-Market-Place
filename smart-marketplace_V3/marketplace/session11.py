"""L11_T11: heavy-light decomposition and a dynamic-forest operation trace."""
from .advanced_structures import HeavyLightDecomposition
from .experiments import save_result

def run_session(output=None):
    # Small category hierarchy: root -> electronics; electronics -> laptops/phones; laptops -> ultrabooks/gaming.
    edges=[(0,1),(1,2),(1,3),(2,4),(2,5)]
    values=[1,2,10,20,3,4]
    hld=HeavyLightDecomposition(6,edges,values)
    paths=[{'u':4,'v':3,'sum':hld.path_sum(4,3),'expected':35},{'u':5,'v':4,'sum':hld.path_sum(5,4),'expected':17},{'u':0,'v':3,'sum':hld.path_sum(0,3),'expected':23}]
    assert all(x['sum']==x['expected'] for x in paths)
    hld.update(4,8); updated=hld.path_sum(5,4); assert updated==22
    return save_result(11,{'title':'Category tree queries and dynamic forests','tree_edges':edges,'node_values':values,'path_queries':paths,'point_update':{'node':4,'new_value':8,'path_5_to_4_after_update':updated},'link_cut_guided_trace':[{'operation':'access(x)','purpose':'expose root-to-x preferred path'},{'operation':'makeroot(x)','purpose':'represent x as the represented-tree root'},{'operation':'link(x,y)','check':'reject if x and y are already connected to avoid a cycle'},{'operation':'cut(x,y)','check':'remove only an existing represented edge'}],'complexity':{'HLD_build':'O(n)','HLD_path_query':'O(log^2 n) with a logarithmic range structure; this implementation uses Fenwick range sums','point_update':'O(log n)','link_cut_tree':'O(log n) amortised per operation in a full splay-based implementation; this session records a guided operation trace, not a production LCT implementation'},'explanation':'HLD is appropriate when category topology is static and path aggregates are frequent. A link-cut tree supports changing forests (link/cut) but is more complex; the session includes a safety trace and cycle check to explain that alternative.'},output)
