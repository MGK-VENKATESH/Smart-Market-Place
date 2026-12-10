"""L09_T09: suffix arrays and LCP for exact description substring lookup."""
from .advanced_structures import suffix_array,lcp_array
from .experiments import save_result
from .catalogue import load_catalogue
from .session01 import PROJECT_ROOT

def run_session(output=None):
    text='portable-laptop'
    sa=suffix_array(text); lcp=lcp_array(text,sa)
    queries=['laptop','table','portable','top-l']
    found={q:any(text[i:i+len(q)]==q for i in sa) for q in queries}
    assert found=={'laptop':True,'table':True,'portable':True,'top-l':False}
    return save_result(9,{'title':'Suffix arrays and longest common prefixes','fixture_text':text,'suffix_array_positions':sa,'sorted_suffixes':[text[i:] for i in sa],'lcp_adjacent':lcp,'substring_queries':found,'construction_note':'Executable reference uses exact suffix sorting (O(n^2 log n) comparison work in this simple Python implementation). DC3/skew construction is covered as a guided construction trace, not claimed as the implementation used for this run.','dc3_guided_trace':['append unique sentinel and pad symbols','sort sample suffixes at positions 1 mod 3 and 2 mod 3','assign ranks to sampled triples','sort non-sampled suffixes at positions 0 mod 3','merge the two sorted groups using rank comparisons'],'complexity':{'suffix array reference':'O(n^2 log n) worst-case character-comparison bound for this simple key-sort implementation','LCP Kasai':'O(n)','substring lookup via binary search':'O(m log n) character comparisons in the straightforward form'},'explanation':'Suffix arrays order suffix starting positions; LCP records the shared prefix length of adjacent suffixes. For multiple product descriptions, add unique separators or maintain per-document indexes to prevent cross-document matches.'},output)
