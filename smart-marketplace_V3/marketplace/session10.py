"""L10_T10: suffix automaton substring membership and clone traces."""
from .advanced_structures import SuffixAutomaton
from .experiments import save_result

def run_session(output=None):
    text='ababa'; sam=SuffixAutomaton(text)
    queries=['aba','bab','ba','abc','abba','']
    results={q:sam.contains(q) for q in queries}
    assert results=={'aba':True,'bab':True,'ba':True,'abc':False,'abba':False,'':True}
    return save_result(10,{'title':'Suffix automata for description text','fixture_text':text,'state_count':len(sam.next),'transition_count':sum(map(len,sam.next)),'substring_queries':results,'clone_concept_trace':[{'step':'extend characters','detail':'Create a current state with maximum represented length.'},{'step':'follow suffix links','detail':'Add missing transitions to the new state.'},{'step':'clone when needed','detail':'Split an existing state when its length is not one more than the predecessor.'},{'step':'redirect transitions','detail':'Redirect suffix-link-chain transitions that previously pointed to the split state.'}],'complexity':{'construction':'O(n) states/transitions for a fixed alphabet with suitable transition maps; Python dict operations are expected O(1)','membership':'O(m) expected transition lookups','states':'At most 2n-1 for n>=2'},'explanation':'A suffix automaton represents all substrings of one text through states, transitions and suffix links. Clone states preserve the required end-position equivalence. Use one automaton per product description or explicitly map separators to product IDs.'},output)
