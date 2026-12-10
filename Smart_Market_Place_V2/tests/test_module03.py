import unittest
from marketplace.module03 import BloomFilter, HyperLogLog, CountMinSketch, TDigest, near_duplicate_pairs, misra_gries

class ModuleThreeTests(unittest.TestCase):
    def test_bloom_insertions_never_false_negative(self):
        f=BloomFilter(100,.01)
        for i in range(100): f.add(str(i))
        self.assertTrue(all(str(i) in f for i in range(100)))
        self.assertGreater(f.memory_bytes,0)
    def test_hll_repeat_and_distinct(self):
        h=HyperLogLog(10)
        for i in range(1000): h.add(str(i%500))
        self.assertLess(abs(h.estimate()-500)/500,.15)
    def test_cms_one_sided(self):
        c=CountMinSketch(.05,.01)
        for x in ['a']*40+['b']*10: c.add(x)
        self.assertGreaterEqual(c.estimate('a'),40)
        self.assertGreaterEqual(c.estimate('b'),10)
    def test_digest_quantile(self):
        d=TDigest(50)
        for i in range(1000): d.add(i)
        self.assertAlmostEqual(d.quantile(.5),499.5,delta=40)
    def test_near_duplicate_and_heavy_hitter(self):
        pairs=near_duplicate_pairs(['lightweight laptop programming battery','lightweight laptop programming battery life'],.3)
        self.assertTrue(pairs)
        self.assertIn('a',misra_gries(['a']*20+['b']*2,k=3))

if __name__=='__main__': unittest.main()
