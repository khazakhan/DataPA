import sys,json,numpy as np
sys.path.insert(0,'tools'); sys.argv=['x']
import importlib.util as u
sp=u.spec_from_file_location('sm','tools/shubho_mail.py'); m=u.module_from_spec(sp); sp.loader.exec_module(m)
import oc44, oc44mg, panna as PN
MG=oc44mg.load_model(); S24=oc44.load_model()
N=['kuber_morning','kuber_day','kuber_night','indra_morning','indra_day','indra_night','maya_morning','maya_day','maya_night']
R={}
for n in N:
    t=open(f'spl/kim/{n}.txt').read().split(); pos=[i for i,x in enumerate(t) if x!='**']; H=45 if n.startswith('kuber') else 150
    pan={p[2]:p for p in []}; P=json.load(open(f'spl/kim/{n}_panel.json')); seqP=[p for p in P if p[2].isdigit()]   # one panel row per result, same order
    assert len(seqP)==len(pos)
    rows=[]
    for k,i in enumerate(pos[-H:]):
        r=int(t[i]); pr=seqP[len(pos)-H+k]; assert pr[2]==t[i]
        out={}
        for tag,mdl in (('mg',MG),('24',S24)):
            g=m.oc_grid(t[:i],i,mdl); pn=m.pannas(g)
            out[tag]=[r//10 in g['open'], r%10 in g['close'], pr[1] in pn['open'], pr[3] in pn['close']]
        rows.append(out)
    R[n]=rows
    for tag in ('mg','24'):
        a=np.array([x[tag] for x in rows]); j=(a[:,0]&a[:,1])
        print(f'{n:14s} {tag} OC jodi {j.mean()*100:5.1f}%  open {a[:,0].mean()*100:4.1f} close {a[:,1].mean()*100:4.1f}  panna op {a[:,2].mean()*100:4.1f} cp {a[:,3].mean()*100:4.1f}  halves {j[:len(j)//2].mean()*100:4.1f}/{j[len(j)//2:].mean()*100:4.1f}')
json.dump(R,open('/tmp/claude-1000/s/261987418315/scratchpad/kimw/oc_res.json','w'))
for tag in ('mg','24'):
    a=np.array([x[tag] for n in N for x in R[n]]); j=a[:,0]&a[:,1]; nn=len(j)
    print(f'ALL {tag}: OC jodi {j.sum()}/{nn} = {j.mean()*100:.2f}% (chance 16%, z {(j.mean()-.16)/np.sqrt(.16*.84/nn):+.1f}); open {a[:,0].mean()*100:.1f} close {a[:,1].mean()*100:.1f}; panna open {a[:,2].mean()*100:.2f} close {a[:,3].mean()*100:.2f} (chance 5.45)')
