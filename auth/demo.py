import csv,time,statistics
from pathlib import Path
from auth.model import Registry,Gateway,device,sign

def main():
    r=Registry(); g=Gateway(r); k,p=device(); other,unknown=device(); r.append('grant',p)
    def attempt(k,p):
        n=g.challenge(p); return g.verify(p,n,sign(k,n))
    n=g.challenge(p); s=sign(k,n); first=g.verify(p,n,s)
    cases=[('Autorisé',True,first),('Inconnu',False,attempt(other,unknown)),('Signature incorrecte',False,attempt(other,p)),('Rejeu',False,g.verify(p,n,s))]
    timings=[]
    for _ in range(200):
        t=time.perf_counter_ns(); assert attempt(k,p); timings.append((time.perf_counter_ns()-t)/1e6)
    r.append('revoke',p); cases.append(('Révoqué',False,attempt(k,p)))
    out=Path(__file__).resolve().parents[1]/'results'; out.mkdir(exist_ok=True)
    with (out/'auth_cases.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['scenario','expected','observed','pass']); w.writerows((a,b,c,b==c) for a,b,c in cases)
    with (out/'latency_ms.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['iteration','latency_ms']); w.writerows(enumerate(timings,1))
    print(f'{sum(b==c for _,b,c in cases)}/{len(cases)} scénarios conformes; médiane {statistics.median(timings):.3f} ms (local, hors réseau).')
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(7,3)); ax.hist(timings,bins=20); ax.set(xlabel='Latence locale (ms)',ylabel='Nombre de mesures',title='Prototype : 200 authentifications locales'); fig.tight_layout(); fig.savefig(out/'latency.png',dpi=160); plt.close(fig)
if __name__=='__main__': main()
