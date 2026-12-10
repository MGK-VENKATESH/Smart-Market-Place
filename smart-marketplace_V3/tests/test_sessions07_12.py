import unittest
from marketplace.advanced_structures import (FenwickTree, LazySegmentTree, PersistentSumTree,
    suffix_array, lcp_array, SuffixAutomaton, HeavyLightDecomposition, mo_distinct, sqrt_range_sum)

class Sessions07To12Tests(unittest.TestCase):
    def test_fenwick_and_lazy_segment_tree(self):
        a=[3,1,4,1,5,9]
        fw=FenwickTree(a); st=LazySegmentTree(a)
        self.assertEqual(fw.range_sum(1,5),sum(a[1:5]))
        self.assertEqual(st.range_sum(0,6),sum(a))
        st.range_add(2,5,7)
        for i in range(2,5): a[i]+=7; fw.add(i,7)
        self.assertEqual(st.range_sum(0,6),sum(a))
        self.assertEqual(fw.range_sum(1,5),sum(a[1:5]))
        self.assertEqual(st.range_sum(3,3),0)
    def test_persistent_versions(self):
        p=PersistentSumTree([2,4,6,8]); v1=p.update(0,1,0); v2=p.update(v1,3,10)
        self.assertEqual(p.range_sum(0,0,4),20)
        self.assertEqual(p.range_sum(v1,0,4),16)
        self.assertEqual(p.range_sum(v2,0,4),18)
    def test_suffix_array_and_lcp(self):
        text='banana'; sa=suffix_array(text)
        self.assertEqual([text[i:] for i in sa],sorted(text[i:] for i in range(len(text))))
        self.assertEqual(lcp_array(text,sa),[1,3,0,0,2])
    def test_suffix_automaton(self):
        sam=SuffixAutomaton('banana')
        self.assertTrue(sam.contains('ana')); self.assertTrue(sam.contains('nana'))
        self.assertFalse(sam.contains('apple'))
    def test_hld_paths_and_update(self):
        h=HeavyLightDecomposition(5,[(0,1),(1,2),(1,3),(3,4)],[1,2,3,4,5])
        self.assertEqual(h.path_sum(2,4),14)
        h.update(3,10); self.assertEqual(h.path_sum(2,4),20)
    def test_mo_and_sqrt(self):
        a=[1,2,1,3,2,4]
        q=[(0,3),(1,5),(0,6)]
        answers,_=mo_distinct(a,q)
        self.assertEqual(answers,[2,3,4])
        self.assertEqual(sqrt_range_sum(a,1,5),sum(a[1:5]))

if __name__=='__main__': unittest.main()
