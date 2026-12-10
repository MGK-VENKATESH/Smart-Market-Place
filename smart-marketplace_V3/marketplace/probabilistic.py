"""Compact teaching summaries; stable seeded hashes and explicit error assumptions."""
import hashlib, math
from collections import Counter

def h(x, seed=0):
    return int.from_bytes(hashlib.blake2b(str(x).encode(), digest_size=8, key=str(seed).encode()).digest(),'big')

class Bloom:
    def __init__(self,n,p=.01):
        self.m=math.ceil(-n*math.log(p)/math.log(2)**2); self.k=max(1,round(self.m/n*math.log(2))); self.bits=bytearray((self.m+7)//8)
    def positions(self,x): return [h(x,i)%self.m for i in range(self.k)]
    def add(self,x):
        for i in self.positions(x): self.bits[i//8]|=1<<(i%8)
    def __contains__(self,x): return all(self.bits[i//8]&(1<<(i%8)) for i in self.positions(x))

class HLL:
    def __init__(self,p=10,seed=0): self.p=p; self.seed=seed; self.r=bytearray(1<<p)
    def add(self,x):
        v=h(x,self.seed); i=v>>(64-self.p); tail=v&((1<<(64-self.p))-1); self.r[i]=max(self.r[i],65-self.p-tail.bit_length())
    def estimate(self):
        m=len(self.r); z=self.r.count(0); raw=.7213/(1+1.079/m)*m*m/sum(2.**-r for r in self.r)
        return m*math.log(m/z) if z and raw<=2.5*m else raw
    def merge(self,other):
        if (self.p,self.seed)!=(other.p,other.seed): raise ValueError('incompatible sketches')
        self.r=bytearray(map(max,zip(self.r,other.r)))

class CMS:
    def __init__(self,epsilon,delta):
        self.w=math.ceil(math.e/epsilon); self.d=math.ceil(math.log(1/delta)); self.rows=[[0]*self.w for _ in range(self.d)]
    def add(self,x,count=1):
        if count<0: raise ValueError('nonnegative updates only')
        for i,row in enumerate(self.rows): row[h(x,i)%self.w]+=count
    def estimate(self,x): return min(row[h(x,i)%self.w] for i,row in enumerate(self.rows))

class TDigest:
    """Educational merging digest with arcsine scale; buffered centroid compression."""
    def __init__(self,compression=100): self.c=compression; self.centroids=[]; self.buffer=[]
    def add(self,x):
        self.buffer.append((float(x),1))
        if len(self.buffer)>=self.c*4: self.compress()
    def compress(self):
        points=sorted(self.centroids+self.buffer); self.buffer=[]; self.centroids=[]
        if not points:return
        n=sum(w for _,w in points); before=0; mean,w=points[0]
        scale=lambda q:self.c*math.asin(2*q-1)/math.pi
        for x,v in points[1:]:
            if scale((before+w+v)/n)-scale(before/n)<=1: mean=(mean*w+x*v)/(w+v); w+=v
            else: self.centroids.append((mean,w)); before+=w; mean,w=x,v
        self.centroids.append((mean,w))
    def quantile(self,q):
        self.compress(); n=sum(w for _,w in self.centroids); target=q*(n-1)+.5; before=0; prev=None
        for x,w in self.centroids:
            pos=before+w/2
            if target<=pos:
                if prev is None:return x
                a,b=prev; return a+(x-a)*(target-b)/(pos-b)
            prev=(x,pos); before+=w
        return self.centroids[-1][0]

def shingles(text): return set(text.lower().split())
def jaccard(a,b): return len(a&b)/len(a|b) if a|b else 1.
def minhash(s,n=64): return tuple(min((h(x,i) for x in s),default=2**64-1) for i in range(n))
def simhash(s): return sum((1<<i) for i in range(64) if sum(1 if h(x)&(1<<i) else -1 for x in s)>0)
def misra_gries(stream,k):
    c={}
    for x in stream:
        if x in c:c[x]+=1
        elif len(c)<k-1:c[x]=1
        else:c={y:v-1 for y,v in c.items() if v>1}
    return c

def space_saving(stream,k):
    c={}
    for x in stream:
        if x in c:c[x]=(c[x][0]+1,c[x][1])
        elif len(c)<k:c[x]=(1,0)
        else:
            y=min(c,key=lambda y:c[y][0]); v,_=c.pop(y); c[x]=(v+1,v)
    return c
