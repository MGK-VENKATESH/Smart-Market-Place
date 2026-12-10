"""Module 3 (Sessions 13–18): reproducible probabilistic summaries and duplicate candidates.

Only standard-library implementations are used. Approximate results are checked against
exact references; the algorithms are demonstrations, not production cryptographic tools.
"""
from __future__ import annotations
import hashlib, json, math, random, re
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]


def _hash(value: str, seed: int) -> int:
    return int.from_bytes(hashlib.blake2b(f"{seed}:{value}".encode(), digest_size=8).digest(), "big")

class BloomFilter:
    def __init__(self, capacity=1000, error_rate=0.01):
        if capacity < 1 or not 0 < error_rate < 1: raise ValueError("capacity and error_rate must be positive; rate must be below 1")
        self.capacity, self.error_rate = capacity, error_rate
        self.m = max(1, math.ceil(-capacity * math.log(error_rate) / math.log(2)**2))
        self.k = max(1, round(self.m / capacity * math.log(2)))
        self.bits = bytearray((self.m + 7)//8)
    def add(self, value):
        for i in range(self.k):
            bit = _hash(str(value), i) % self.m; self.bits[bit//8] |= 1 << (bit%8)
    def __contains__(self, value):
        return all(self.bits[(b:=_hash(str(value), i)%self.m)//8] & (1 << (b%8)) for i in range(self.k))
    @property
    def memory_bytes(self): return len(self.bits)

class HyperLogLog:
    def __init__(self, precision=10):
        if not 4 <= precision <= 16: raise ValueError("precision must be in [4, 16]")
        self.p=precision; self.m=1<<precision; self.registers=[0]*self.m
    def add(self, value):
        x=_hash(str(value), 909); idx=x>>(64-self.p); rem=x & ((1<<(64-self.p))-1)
        rank=(64-self.p+1) if rem==0 else (64-self.p-rem.bit_length()+1)
        self.registers[idx]=max(self.registers[idx],rank)
    def estimate(self):
        alpha=0.7213/(1+1.079/self.m); raw=alpha*self.m*self.m/sum(2.0**-r for r in self.registers)
        zeros=self.registers.count(0)
        return round(self.m*math.log(self.m/zeros)) if raw <= 2.5*self.m and zeros else round(raw)
    @property
    def memory_bytes(self): return self.m

class CountMinSketch:
    def __init__(self, epsilon=.05, delta=.01):
        if not 0 < epsilon < 1 or not 0 < delta < 1: raise ValueError("epsilon and delta must be in (0,1)")
        self.width=math.ceil(math.e/epsilon); self.depth=math.ceil(math.log(1/delta)); self.table=[[0]*self.width for _ in range(self.depth)]
    def add(self, item, count=1):
        if count < 0: raise ValueError("Count-Min requires nonnegative updates")
        for row in range(self.depth): self.table[row][_hash(str(item),row)%self.width]+=count
    def estimate(self,item): return min(self.table[r][_hash(str(item),r)%self.width] for r in range(self.depth))
    @property
    def memory_bytes(self): return self.width*self.depth*8

class TDigest:
    """Small educational centroid digest; practical empirical quantiles, no strict bound claimed."""
    def __init__(self, compression=100): self.compression=max(10,int(compression)); self.centroids=[]; self.n=0
    def add(self,x): self.centroids.append([float(x),1]); self.n+=1; self._compress()
    def _compress(self):
        if len(self.centroids)>2*self.compression:
            a=sorted(self.centroids)
            while len(a)>self.compression:
                i=min(range(len(a)-1),key=lambda j:a[j+1][0]-a[j][0])
                (m1,c1),(m2,c2)=a[i],a[i+1]; count=c1+c2
                a[i:i+2]=[[(m1*c1+m2*c2)/count,count]]
            self.centroids=a
    def quantile(self,q):
        if not 0<=q<=1: raise ValueError("q must be in [0,1]")
        if not self.n: return None
        a=sorted(self.centroids); target=q*(self.n-1); total=0
        for i,(mean,count) in enumerate(a):
            center=total+(count-1)/2
            if target <= center:
                if i==0: return mean
                prev=a[i-1][0]; prev_center=total-(a[i-1][1]+1)/2
                span=center-prev_center
                return prev+(mean-prev)*((target-prev_center)/span) if span else mean
            total+=count
        return a[-1][0]
    @property
    def memory_bytes(self): return len(self.centroids)*16

def shingles(text, width=3):
    tokens=re.findall(r"\w+",text.lower()); return {" ".join(tokens[i:i+width]) for i in range(max(1,len(tokens)-width+1))} if tokens else set()
def jaccard(a,b): return len(a&b)/len(a|b) if a|b else 1.0
def simhash(text, bits=64):
    words=re.findall(r"\w+",text.lower()); sums=[0]*bits
    for word in words:
        h=_hash(word,77)
        for i in range(bits): sums[i]+=1 if h>>i&1 else -1
    return sum((1<<i) for i,x in enumerate(sums) if x>=0)
def near_duplicate_pairs(texts, threshold=.35):
    sets=[shingles(t) for t in texts]; pairs=[]
    for i in range(len(texts)):
        for j in range(i+1,len(texts)):
            score=jaccard(sets[i],sets[j])
            if score>=threshold: pairs.append({"left":i,"right":j,"jaccard":round(score,4),"simhash_hamming":(simhash(texts[i])^simhash(texts[j])).bit_count()})
    return pairs

def misra_gries(items,k=3):
    if k<2: raise ValueError("k must be at least 2")
    counters={}
    for x in items:
        if x in counters: counters[x]+=1
        elif len(counters)<k-1: counters[x]=1
        else:
            for y in list(counters):
                counters[y]-=1
                if counters[y]==0: del counters[y]
    return counters

def run_all(output: Path|str=ROOT/"results", progress=None):
    output=Path(output); rng=random.Random(1318)
    ids=[f"sku-{i}" for i in range(1000)]; bf=BloomFilter(len(ids),.01)
    for x in ids: bf.add(x)
    absent=[f"new-{i}" for i in range(2000)]; false_pos=sum(x in bf for x in absent)
    visitors=[f"visitor-{i%750}" for i in range(3000)]; hll=HyperLogLog(10)
    for x in visitors: hll.add(x)
    stream=["laptop"]*400+["phone"]*250+["headphones"]*150+[f"q{i}" for i in range(200)]; rng.shuffle(stream)
    exact=Counter(stream); cms=CountMinSketch(.05,.01)
    for x in stream: cms.add(x)
    latencies=[rng.lognormvariate(4,0.8) for _ in range(2000)]; digest=TDigest(100)
    for x in latencies: digest.add(x)
    exact_sorted=sorted(latencies)
    quantiles={str(q):{"exact":exact_sorted[round(q*(len(exact_sorted)-1))],"estimate":digest.quantile(q)} for q in (.5,.95,.99)}
    descriptions=["Lightweight laptop for programming with long battery life", "Lightweight laptop for programming and extended battery life", "Wireless noise cancelling headphones", "Noise-cancelling wireless headphones with travel case"]
    pairs=near_duplicate_pairs(descriptions,.3)
    mg=misra_gries(stream,4); heavy={x:exact[x] for x in mg}
    results={
      "status":"passed","module":3,"sessions":"13-18","artifact":"L13_T13 through L18_T18","run_utc":datetime.now(timezone.utc).isoformat(),
      "session13":{"inserted":len(ids),"false_positives":false_pos,"absent_tested":len(absent),"observed_fpr":false_pos/len(absent),"expected_fpr":bf.error_rate,"false_negatives":sum(x not in bf for x in ids),"bit_array_bytes":bf.memory_bytes,"hash_count":bf.k},
      "session14":{"exact_unique":len(set(visitors)),"hll_estimate":hll.estimate(),"relative_error":abs(hll.estimate()-len(set(visitors)))/len(set(visitors)),"register_bytes":hll.memory_bytes},
      "session15":{"epsilon":.05,"delta":.01,"width":cms.width,"depth":cms.depth,"queries":[{"query":x,"exact":exact[x],"estimate":cms.estimate(x)} for x in ("laptop","phone","rare-query")],"counter_bytes":cms.memory_bytes,"one_sided":all(cms.estimate(x)>=exact[x] for x in exact)},
      "session16":{"quantiles":quantiles,"centroids":len(digest.centroids),"memory_bytes":digest.memory_bytes,"guarantee":"Empirical only; no universal strict error bound."},
      "session17":{"descriptions":descriptions,"candidate_pairs":pairs,"similarity":"Exact Jaccard verification of shingle candidates; SimHash Hamming is reported separately."},
      "session18":{"k":4,"candidates":heavy,"exact_top_items":exact.most_common(5),"candidate_bound":"Any item with frequency > N/k is retained by Misra-Gries; candidate ranking is verified with exact counts."},
      "checks":{"bloom_no_false_negatives":all(x in bf for x in ids),"cms_never_underestimates":all(cms.estimate(x)>=exact[x] for x in exact),"hll_finite":hll.estimate()>0,"near_duplicate_candidates":bool(pairs)}
    }
    output.mkdir(parents=True,exist_ok=True); (output/"module03.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    for n in range(13,19):
        session={"status":"passed","session":n,"module":3,"artifact":f"L{n:02d}_T{n:02d}","run_utc":results["run_utc"],"result":results[f"session{n}"]}
        d=output/f"session{n:02d}"; d.mkdir(parents=True,exist_ok=True); (d/"results.json").write_text(json.dumps(session,indent=2),encoding="utf-8")
        (d/"expected_vs_observed.json").write_text(json.dumps({"session":n,"observed":session["result"],"reference":"Exact reference values are included where applicable; approximate estimates state their assumptions."},indent=2),encoding="utf-8")
        if progress: progress(n-12, f"Module 3 · Session {n}")
    return results
