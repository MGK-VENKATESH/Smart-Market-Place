"""Exact data structures used by Algorithm Engineering sessions 7-12."""
from bisect import bisect_left
from collections import defaultdict
import math

class FenwickTree:
    def __init__(self, values):
        self.n=len(values); self.bit=[0]*(self.n+1)
        for i,v in enumerate(values): self.add(i,v)
    def add(self,index,delta):
        i=index+1
        while i<=self.n: self.bit[i]+=delta; i+=i&-i
    def prefix_sum(self,end):
        """Sum values in [0,end)."""
        total=0; i=end
        while i>0: total+=self.bit[i]; i-=i&-i
        return total
    def range_sum(self,left,right):
        if not 0<=left<=right<=self.n: raise IndexError('invalid half-open range')
        return self.prefix_sum(right)-self.prefix_sum(left)

class LazySegmentTree:
    """Range-add / range-sum segment tree using lazy propagation."""
    def __init__(self, values):
        self.n=len(values); size=max(1,4*self.n); self.tree=[0]*size; self.lazy=[0]*size
        if self.n: self._build(1,0,self.n,values)
    def _build(self,node,l,r,a):
        if r-l==1: self.tree[node]=a[l]; return
        m=(l+r)//2; self._build(node*2,l,m,a); self._build(node*2+1,m,r,a); self.tree[node]=self.tree[node*2]+self.tree[node*2+1]
    def _apply(self,node,l,r,delta): self.tree[node]+=delta*(r-l); self.lazy[node]+=delta
    def _push(self,node,l,r):
        if self.lazy[node] and r-l>1:
            m=(l+r)//2; self._apply(node*2,l,m,self.lazy[node]); self._apply(node*2+1,m,r,self.lazy[node]); self.lazy[node]=0
    def range_add(self,left,right,delta):
        if not 0<=left<=right<=self.n: raise IndexError('invalid half-open range')
        if left<right: self._add(1,0,self.n,left,right,delta)
    def _add(self,node,l,r,ql,qr,d):
        if ql<=l and r<=qr: self._apply(node,l,r,d); return
        self._push(node,l,r); m=(l+r)//2
        if ql<m: self._add(node*2,l,m,ql,qr,d)
        if qr>m: self._add(node*2+1,m,r,ql,qr,d)
        self.tree[node]=self.tree[node*2]+self.tree[node*2+1]
    def range_sum(self,left,right):
        if not 0<=left<=right<=self.n: raise IndexError('invalid half-open range')
        return self._sum(1,0,self.n,left,right) if left<right else 0
    def _sum(self,node,l,r,ql,qr):
        if ql<=l and r<=qr: return self.tree[node]
        self._push(node,l,r); m=(l+r)//2; total=0
        if ql<m: total+=self._sum(node*2,l,m,ql,qr)
        if qr>m: total+=self._sum(node*2+1,m,r,ql,qr)
        return total

class PersistentSumTree:
    """Path-copying persistent point-update/range-sum tree."""
    class Node:
        __slots__=('total','left','right')
        def __init__(self,total,left=None,right=None): self.total=total; self.left=left; self.right=right
    def __init__(self,values):
        self.n=len(values); self.roots=[self._build(values,0,self.n)] if self.n else [None]
    def _build(self,a,l,r):
        if r-l==1: return self.Node(a[l])
        m=(l+r)//2; x=self._build(a,l,m); y=self._build(a,m,r); return self.Node(x.total+y.total,x,y)
    def update(self,version,index,value):
        if not 0<=index<self.n: raise IndexError(index)
        self.roots.append(self._update(self.roots[version],0,self.n,index,value)); return len(self.roots)-1
    def _update(self,node,l,r,i,value):
        if r-l==1: return self.Node(value)
        m=(l+r)//2; a,b=node.left,node.right
        if i<m: a=self._update(a,l,m,i,value)
        else: b=self._update(b,m,r,i,value)
        return self.Node(a.total+b.total,a,b)
    def range_sum(self,version,left,right):
        if not 0<=left<=right<=self.n: raise IndexError('invalid half-open range')
        return self._query(self.roots[version],0,self.n,left,right) if left<right else 0
    def _query(self,node,l,r,ql,qr):
        if ql<=l and r<=qr: return node.total
        m=(l+r)//2; out=0
        if ql<m: out+=self._query(node.left,l,m,ql,qr)
        if qr>m: out+=self._query(node.right,m,r,ql,qr)
        return out

def suffix_array(text):
    """Exact prefix-doubling suffix array (DC3 is discussed as an alternative)."""
    return sorted(range(len(text)), key=lambda i:text[i:])

def lcp_array(text,sa):
    n=len(text); rank=[0]*n
    for r,i in enumerate(sa): rank[i]=r
    lcp=[0]*max(0,n-1); h=0
    for i in range(n):
        r=rank[i]
        if r==n-1: h=0; continue
        j=sa[r+1]
        while i+h<n and j+h<n and text[i+h]==text[j+h]: h+=1
        lcp[r]=h
        if h: h-=1
    return lcp

class SuffixAutomaton:
    def __init__(self,text=''):
        self.next=[{}]; self.link=[-1]; self.length=[0]; self.last=0
        for ch in text: self.extend(ch)
    def extend(self,ch):
        cur=len(self.next); self.next.append({}); self.length.append(self.length[self.last]+1); self.link.append(0)
        p=self.last
        while p!=-1 and ch not in self.next[p]: self.next[p][ch]=cur; p=self.link[p]
        if p==-1: self.link[cur]=0
        else:
            q=self.next[p][ch]
            if self.length[p]+1==self.length[q]: self.link[cur]=q
            else:
                clone=len(self.next); self.next.append(self.next[q].copy()); self.length.append(self.length[p]+1); self.link.append(self.link[q])
                while p!=-1 and self.next[p].get(ch)==q: self.next[p][ch]=clone; p=self.link[p]
                self.link[q]=self.link[cur]=clone
        self.last=cur
    def contains(self,pattern):
        state=0
        for ch in pattern:
            if ch not in self.next[state]: return False
            state=self.next[state][ch]
        return True

class HeavyLightDecomposition:
    """Static-tree path-sum queries, with point value updates."""
    def __init__(self,n,edges,values):
        self.n=n; self.g=[[] for _ in range(n)]
        for u,v in edges: self.g[u].append(v); self.g[v].append(u)
        self.parent=[-1]*n; self.depth=[0]*n; self.size=[1]*n; self.heavy=[-1]*n
        order=[0]; self.parent[0]=0
        for u in order:
            for v in self.g[u]:
                if v!=self.parent[u]: self.parent[v]=u; self.depth[v]=self.depth[u]+1; order.append(v)
        for u in reversed(order):
            best=0
            for v in self.g[u]:
                if v!=self.parent[u]:
                    self.size[u]+=self.size[v]
                    if self.size[v]>best: best=self.size[v]; self.heavy[u]=v
        self.head=[0]*n; self.pos=[0]*n; cursor=0
        def decompose(u,h):
            nonlocal cursor
            self.head[u]=h; self.pos[u]=cursor; cursor+=1
            if self.heavy[u]!=-1: decompose(self.heavy[u],h)
            for v in self.g[u]:
                if v!=self.parent[u] and v!=self.heavy[u]: decompose(v,v)
        decompose(0,0)
        base=[0]*n
        for u,val in enumerate(values): base[self.pos[u]]=val
        self.seg=FenwickTree(base); self.values=list(values)
    def path_sum(self,u,v):
        ans=0
        while self.head[u]!=self.head[v]:
            if self.depth[self.head[u]]<self.depth[self.head[v]]: u,v=v,u
            h=self.head[u]; ans+=self.seg.range_sum(self.pos[h],self.pos[u]+1); u=self.parent[h]
        if self.depth[u]>self.depth[v]: u,v=v,u
        return ans+self.seg.range_sum(self.pos[u],self.pos[v]+1)
    def update(self,u,value):
        delta=value-self.values[u]; self.values[u]=value; self.seg.add(self.pos[u],delta)

def sqrt_range_sum(values,left,right):
    n=len(values); block=max(1,int(math.sqrt(n))); total=0; i=left
    while i<right and i%block: total+=values[i]; i+=1
    while i+block<=right: total+=sum(values[i:i+block]); i+=block
    while i<right: total+=values[i]; i+=1
    return total

def mo_distinct(values,queries):
    """Mo's offline range-distinct algorithm; queries use [left,right)."""
    n=len(values); block=max(1,int(math.sqrt(n))); order=sorted(enumerate(queries),key=lambda x:(x[1][0]//block,x[1][1] if (x[1][0]//block)%2==0 else -x[1][1]))
    freq=defaultdict(int); cur_l=cur_r=distinct=movement=0; answer=[0]*len(queries)
    for idx,(l,r) in order:
        while cur_l>l: cur_l-=1; freq[values[cur_l]]+=1; distinct+=freq[values[cur_l]]==1; movement+=1
        while cur_r<r: freq[values[cur_r]]+=1; distinct+=freq[values[cur_r]]==1; cur_r+=1; movement+=1
        while cur_l<l: freq[values[cur_l]]-=1; distinct-=freq[values[cur_l]]==0; cur_l+=1; movement+=1
        while cur_r>r: cur_r-=1; freq[values[cur_r]]-=1; distinct-=freq[values[cur_r]]==0; movement+=1
        answer[idx]=distinct
    return answer,movement
