"""Independent implementation, not a repository checkout. Matches marked sites, not killed cells."""
import csv,gzip,hashlib,json,math,platform,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np, scipy
from scipy.ndimage import gaussian_filter,convolve
from scipy.special import ndtr
from scipy.stats import binomtest,beta
from numba import njit
ROOT=Path(__file__).resolve().parents[1]; T=3000; L=60; MUS=(.005,.01,.02)
def rng(key): return np.random.default_rng(np.random.SeedSequence(list(key)))
def digest(a): return hashlib.sha256(a.tobytes()).hexdigest()
@njit(cache=True)
def life(g):
 n,m=g.shape; out=np.zeros_like(g)
 for i in range(n):
  for j in range(m):
   a=(i-1)%n;b=(i+1)%n;c=(j-1)%m;d=(j+1)%m
   k=g[a,c]+g[a,j]+g[a,d]+g[i,c]+g[i,d]+g[b,c]+g[b,j]+g[b,d]
   out[i,j]=(k==3 or (k==2 and g[i,j]==1))
 return out
KERNEL=np.ones((3,3),np.uint8); KERNEL[1,1]=0
def reference(g):
 n=convolve(g,KERNEL,mode='wrap');return ((n==3)|((n==2)&(g==1))).astype(np.uint8)
def norm_for(n):
 a=np.zeros((n,n));a[0,0]=1;return np.sqrt(np.sum(gaussian_filter(a,2.,mode='wrap')**2))
def gaussian(r,shape,mu,norm): return ndtr(gaussian_filter(r.standard_normal(shape),2.,mode='wrap')/norm)<mu
def fixed(r,shape,k):
 a=np.zeros(math.prod(shape),bool);a[r.choice(a.size,k,replace=False)]=True;return a.reshape(shape)
def init(rep): return (rng((1,L,350,rep,0)).random((L,L))<.35).astype(np.uint8)
def pair(job):
 mu,rep=job; ik=(1,L,350,rep,0);ck=(1,L,350,1,round(mu*1e6),200,rep,0,1);fk=(20261223,L,350,round(mu*1e6),200,rep,1)
 gr,fr=rng(ck),rng(fk);g0=init(rep);gs=[g0.copy(),g0.copy()];norm=norm_for(L);tau=[None,None];alive=[0,0];killed=[0,0];traces=[];total=0
 for t in range(1,T+1):
  cm=gaussian(gr,g0.shape,mu,norm);k=int(cm.sum());fm=fixed(fr,g0.shape,k);k2=int(fm.sum());assert k2==k;total+=k;step=[]
  for j,mask in enumerate((cm,fm)):
   pre=life(gs[j]) if tau[j] is None else gs[j];ap=int(pre.sum());dead=int(np.count_nonzero(pre&mask));pre[mask]=0;post=int(pre.sum());assert ap-dead==post;alive[j]+=ap;killed[j]+=dead
   if post==0 and tau[j] is None: tau[j]=t
   gs[j]=pre;step.extend((ap,dead,post))
  traces.append((mu,rep,t,k,k2,*step))
 rows=[dict(mu=mu,rep=rep,model=model,L=L,p0=.35,sigma=2,T=T,ic_seed_key='-'.join(map(str,ik)),gaussian_seed_key='-'.join(map(str,ck)),fixed_seed_key='-'.join(map(str,fk)),initial_sha256=digest(g0),extinct=int(tau[j] is not None),time=tau[j] if tau[j] is not None else T,tau=tau[j] if tau[j] is not None else '',censored=int(tau[j] is None),alive_pre_sum=alive[j],killed_sum=killed[j],marked_sum=total,completed=1) for j,model in enumerate(('clustered','fixed_k'))]
 return rows,traces

def recurrence(rep,step,limit=5000):
 g=init(rep);seen={g.tobytes():0};initial=digest(g)
 for t in range(1,limit+1):
  g=step(g);b=g.tobytes()
  if b in seen:return dict(rep=rep,ic_seed_key=f'1-60-350-{rep}-0',initial_sha256=initial,transient=seen[b],period=t-seen[b],repeat_detected_at=t,state_sha256=digest(g),extinct=int(not g.any()))
  seen[b]=t
 return dict(rep=rep,ic_seed_key=f'1-60-350-{rep}-0',initial_sha256=initial,transient='',period='',repeat_detected_at='',state_sha256='',extinct=int(not g.any()))
def write_csv(path,rows):
 with open(path,'x',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def ci(k,n,alpha=.05):return (0. if k==0 else beta.ppf(alpha/2,k,n-k+1),1. if k==n else beta.ppf(1-alpha/2,k+1,n-k))
def stats(rows):
 out=[]
 for mu in MUS:
  c=sorted([r for r in rows if r['mu']==mu and r['model']=='clustered'],key=lambda r:r['rep']);f=sorted([r for r in rows if r['mu']==mu and r['model']=='fixed_k'],key=lambda r:r['rep']);assert len(c)==len(f)==40
  a=np.array([r['extinct'] for r in c]);b=np.array([r['extinct'] for r in f]);plus=int(sum((a==1)&(b==0)));minus=int(sum((a==0)&(b==1)));n=len(a);pl,pu=ci(plus,n,.025);ml,mu_=ci(minus,n,.025)
  tc=np.array([r['time'] for r in c]);tf=np.array([r['time'] for r in f]);diff=tf-tc;br=rng((20261223,round(mu*1e6),2));boot=diff[br.integers(0,n,(20000,n))].mean(axis=1)
  out.append(dict(mu=mu,n=n,clustered_events=int(a.sum()),fixed_events=int(b.sum()),clustered_censored=int(n-a.sum()),fixed_censored=int(n-b.sum()),clustered_risk_ci=list(map(float,ci(int(a.sum()),n))),fixed_risk_ci=list(map(float,ci(int(b.sum()),n))),discordant_clustered_only=plus,discordant_fixed_only=minus,risk_difference=float((a-b).mean()),risk_difference_ci=[float(max(-1,pl-mu_)),float(min(1,pu-ml))],mcnemar_p=float(binomtest(plus,plus+minus,.5).pvalue) if plus+minus else 1.,clustered_rmst=float(tc.mean()),fixed_rmst=float(tf.mean()),rmst_difference_fixed_minus_clustered=float(diff.mean()),rmst_bootstrap_ci=list(map(float,np.quantile(boot,[.025,.975])))))
 running=0
 for i,j in enumerate(sorted(range(len(out)),key=lambda j:out[j]['mcnemar_p'])):
  running=max(running,min(1.,(len(out)-i)*out[j]['mcnemar_p']));out[j]['holm_p']=running
 return out

def block():
 out=[]
 for size in (32,60):
  n=30000;r=rng((20261223,size,5000,3));norm=norm_for(size);qs=np.empty(n)
  for i in range(n):
   m=gaussian(r,(size,size),.005,norm).mean();qs[i]=m*m*(6-8*m+3*m*m)
  q=float(qs.mean());se=float(qs.std(ddof=1)/np.sqrt(n));lo=q-1.96*se;hi=q+1.96*se;med=lambda p:math.ceil(math.log(.5)/math.log1p(-p))+1
  out.append(dict(L=size,n_fields=n,seed_key=f'20261223-{size}-5000-3',q=q,q_mc_ci=[lo,hi],extinction_step_median=med(q),median_mc_ci=[med(hi),med(lo)]))
 return out

def main():
 dest=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results';dest.mkdir(parents=True,exist_ok=True)
 if any(dest.iterdir()):raise FileExistsError('Use a new empty output directory')
 life(init(0));assert np.array_equal(life(init(0)),reference(init(0)))
 rec=[]
 for rep in range(40):
  a=recurrence(rep,life);b=recurrence(rep,reference);assert a==b;rec.append(a)
 write_csv(dest/'mu0_recurrence.csv',rec);print('mu0',rec[14],flush=True)
 with ProcessPoolExecutor(max_workers=4) as pool:
  rows=[]
  with gzip.open(dest/'fixed_k_step_counts.csv.gz','xt',newline='') as f:
   w=csv.writer(f);w.writerow(['mu','rep','step','gaussian_K','fixed_K','gaussian_alive_pre','gaussian_killed','gaussian_alive_post','fixed_alive_pre','fixed_killed','fixed_alive_post'])
   for i,(rr,trace) in enumerate(pool.map(pair,[(mu,rep) for mu in MUS for rep in range(40)]),1):
    rows.extend(rr);w.writerows(trace)
    if i%10==0:print('pairs',i,flush=True)
  write_csv(dest/'fixed_k_runs.csv',rows)
 (dest/'fixed_k_statistics.json').write_text(json.dumps(stats(rows),indent=2)+'\n');print('stats complete',flush=True)
 (dest/'block_q.json').write_text(json.dumps(block(),indent=2)+'\n');print('block complete',flush=True)
 (dest/'environment.json').write_text(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,bit_generator='PCG64'),indent=2)+'\n')
if __name__=='__main__':main()
