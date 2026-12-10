"""Module 3 experiments on catalogue and seeded anonymous event replay."""
import math, random, sys, itertools, importlib
from collections import Counter
from pathlib import Path
from .probabilistic import *
from .catalogue import load_catalogue, expand_catalogue
from .events import Event
from .experiments import ROOT, save_result
from .session01 import write_json
TITLES={13:'Bloom filters for catalogue membership',14:'HyperLogLog for unique visitors',15:'Count Min Sketch for query frequency',16:'Latency percentiles with t digest',17:'Duplicate listings and locality sensitive hashing',18:'Heavy hitters and approximation review'}

def fixture(): return expand_catalogue(load_catalogue(ROOT/'data/products_20.json'),1000)
def replay(seed=5206):
    r=random.Random(seed); ids=[p.id for p in fixture()]; queries=['laptop','phone','headphones','keyboard']+[f'query-{i}' for i in range(100)]
    for i in range(5000):
        yield Event(i,f'anon-{r.randrange(1800)}','search',query=r.choice(queries[:4]) if r.random()<.8 else r.choice(queries)) if i%2 else Event(i,f'anon-{r.randrange(1800)}','view',r.choice(ids[:5]) if r.random()<.8 else r.choice(ids))

def experiment(n,output=None):
    rows=[]; extra={}; products=fixture(); events=list(replay()); explanation=''
    if n==13:
        ids={p.id for p in products}; absent=[f'absent-{i}' for i in range(5000)]; assert not ids.intersection(absent)
        for p in [.1,.01,.001]:
            b=Bloom(len(ids),p)
            for x in ids:b.add(x)
            fn=sum(x not in b for x in ids); fp=sum(x in b for x in absent); assert fn==0
            rows.append(dict(target=p,bits=b.m,hashes=b.k,false_negatives=fn,false_positives=fp,observed_rate=fp/len(absent),expected_rate=(1-math.exp(-b.k*len(ids)/b.m))**b.k,bytes=len(b.bits),exact_checks=fp))
        extra['guided_traces']=['Scalable: fill filter A with 2 IDs; allocate B for next ID; query A OR B. Allocate decreasing error budgets.','Counting: A maps to [0,1], B to [1,2]; counters [1,2,1]; delete A -> [0,1,1], B remains. Clearing ordinary bit 1 would lose B.','Cuckoo: fingerprint A has buckets 0/1; B has 0/2. With bucket 0 occupied by A, relocate A to 1, insert B at 0; delete known B from 0.']
        explanation='No false negatives for insert-only Bloom filters; positives require exact ID lookup. Rates assume approximately independent uniform hashes.'
    elif n==14:
        users=[e.user_id for e in events]; exact=len(set(users))
        for seed in range(3):
            for p in [6,8,10,12]:
                a,b=HLL(p,seed),HLL(p,seed)
                for x in users[:2500]:a.add(x)
                for x in users[2500:]:b.add(x)
                a.merge(b); full=HLL(p,seed)
                for x in users:full.add(x)
                assert a.r==full.r; tiny=HLL(p,seed); assert tiny.estimate()==0; tiny.add('one'); assert 1<=tiny.estimate()<1.1
                est=a.estimate(); rows.append(dict(seed=seed,registers=len(a.r),exact=exact,estimate=round(est,2),relative_error=abs(est-exact)/exact,expected_rse=1.04/math.sqrt(len(a.r)),bytes=len(a.r),exact_set_shallow_bytes=sys.getsizeof(set(users))))
        explanation='Register-wise max merges compatible sketches; linear counting handles small cardinality. RSE is statistical, not a strict bound.'
    elif n==15:
        queries=[e.query for e in events if e.kind=='search']; exact=Counter(queries)
        for eps,delta in [(.2,.1),(.05,.05),(.01,.01)]:
            c=CMS(eps,delta)
            for x in queries:c.add(x)
            for x in sorted(exact):
                est=c.estimate(x); assert est>=exact[x]; rows.append(dict(epsilon=eps,delta=delta,width=c.w,depth=c.d,query=x,exact=exact[x],estimate=est,error=est-exact[x],bound=eps*len(queries),counter_slots=c.w*c.d))
        assert any(r['error']>0 and r['exact']<20 for r in rows)
        explanation='For nonnegative updates, estimate >= exact; under independent uniform hashes, additive error <= epsilon*N with probability >= 1-delta per query.'
    elif n==16:
        rng=random.Random(5206); values=[rng.lognormvariate(3.5,.9) for _ in range(5000)]; ordered=sorted(values)
        for c in [25,50,100,200]:
            d=TDigest(c)
            for x in values:d.add(x)
            for q in [.5,.95,.99]:
                pos=q*(len(values)-1); i=int(pos); exact=ordered[i]+(pos-i)*(ordered[i+1]-ordered[i]); est=d.quantile(q); rows.append(dict(compression=c,quantile=q,exact_ms=exact,estimate_ms=est,value_error_ms=abs(est-exact),rank_error=abs(sum(x<=est for x in values)/len(values)-q),centroids=len(d.centroids),payload_bytes=16*len(d.centroids),exact_payload_bytes=8*len(values)))
            assert d.quantile(.5)<=d.quantile(.95)<=d.quantile(.99)
        d=TDigest(); [d.add(x) for x in [1,2,3,4,5]]; assert d.quantile(.5)==3
        explanation='Simulated latency; exact reference uses linear interpolation at q*(n-1). Centroid payload excludes Python overhead; tail accuracy is empirical.'
    elif n==17:
        texts=[p.description for p in products[:20]]; texts += [texts[0],texts[0]+' premium',texts[1]+' new',texts[2]+' updated']; sets=list(map(shingles,texts)); sig=list(map(minhash,sets)); sim=list(map(simhash,sets)); pairs=list(itertools.combinations(range(len(texts)),2))
        for threshold in [.6,.8]:
            truth={ (i,j) for i,j in pairs if jaccard(sets[i],sets[j])>=threshold }
            for method in ['MinHash LSH 16x4','SimHash Hamming <= 8','SimHash Hamming <= 16']:
                candidates={(i,j) for i,j in pairs if (any(sig[i][k:k+4]==sig[j][k:k+4] for k in range(0,64,4)) if method.startswith('Min') else bin(sim[i]^sim[j]).count('1')<=int(method.split()[-1]))}; verified=candidates&truth
                rows.append(dict(method=method,jaccard_threshold=threshold,true_pairs=len(truth),candidates=len(candidates),verified=len(verified),precision=len(verified)/max(1,len(candidates)),recall=len(verified)/max(1,len(truth))))
                assert (0,20) in verified
        extra['review_pairs']=[dict(left=i,right=j,jaccard=jaccard(sets[i],sets[j]),minhash_estimate=sum(a==b for a,b in zip(sig[i],sig[j]))/64,hamming=bin(sim[i]^sim[j]).count('1')) for i,j in pairs if jaccard(sets[i],sets[j])>=.6]; extra['fixture_descriptions']=texts
        explanation='Unigram shingles; exact Jaccard verifies candidates. Hamming distance is not Jaccard. Labels are similarity-based, not human judgments; no listings are automatically merged.'
    elif n==18:
        stream=[e.product_id for e in events if e.kind=='view']; exact=Counter(stream)
        for k in [5,10,20]:
            mg=misra_gries(stream,k); ss=space_saving(stream,k); assert all(x in mg for x,v in exact.items() if v>len(stream)/k); assert all(0<=exact[x]-v<=len(stream)/k for x,v in mg.items()); assert all(v-err<=exact[x]<=v for x,(v,err) in ss.items())
            for method,c in [('Misra-Gries',{x:(v,None) for x,v in mg.items()}),('Space-Saving',ss)]:
                for x,(v,err) in sorted(c.items(),key=lambda a:-a[1][0]): rows.append(dict(method=method,k=k,product=x,exact=exact[x],estimate=v,error=v-exact[x],replacement_error=err,counter_slots=len(c)))
        extra['exact_top10']=exact.most_common(10); extra['guarantees']={'Bloom':'probabilistic false positives','HLL':'statistical RSE','CMS':'probabilistic additive error','t-digest':'empirical','MinHash/LSH':'probabilistic candidates','heavy hitters':'deterministic bounds'}
        explanation='Misra–Gries retains all items above N/k with k-1 counters; Space-Saving uses k counters and tracks replacement error. Candidate ordering can differ from exact top-k.'
    return save_result(n,dict(title=TITLES[n],rows=rows,explanation=explanation,fixture={'catalogue_size':len(products),'event_count':len(events),'seed':5206},**extra),output)

def run_session(number,output=None): return importlib.import_module(f'marketplace.session{number}').run_session(output)
def run_all(output=None,progress=None):
    root=Path(output) if output else ROOT/'results'; complete=[]
    for n,title in TITLES.items():
        r=run_session(n,root/f'session{n}'); complete.append(dict(session=n,title=title,status=r['status'],run_utc=r['run_utc']))
        if progress:progress(n,title)
    manifest=dict(module=3,status='passed',sessions=complete); write_json(root/'module03.json',manifest); return manifest
