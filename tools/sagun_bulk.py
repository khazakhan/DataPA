"""SAGUN bulk test (2027-01-01): SG model trained before the newest 900 results, scored on 6 windows of 150; strong-chart picks on older windows judged on the next."""
import os, sys, pickle, numpy as np, time
os.chdir('/home/khazakhan/DataScinceAnal'); sys.path.insert(0, 'tools'); sys.argv=['x']
import oc44, oc44_study as o, spl_model
src=open('tools/oc24_strong_test.py').read(); exec(src[src.index('def scores'):src.index('X, Y, M = o.load_feats()')])
CACHE=os.path.expanduser('~/.cache/datascinceanal/edroc'); W=150; NW=6
SG=[k for k in open('tools/sagun_test.py').read().split("SG = ('")[1].split("').split()")[0].replace("'\n      '",' ').split() if k!='old-mumbai']
oth=pickle.load(open(f'{CACHE}/sagun_result.pkl','rb'))['oth']
D={k: np.load(f'{CACHE}/{k}.npz') for k in SG}
trX=[];trY=[];trS=[]
for k in SG:
    z=D[k]; pos=z['M'][:,3]-z['M'][:,2]; m=pos>W*NW; trX.append(z['X'][m]); trY.append(z['Y'][m]); trS.append(z['M'][m,1])
for k in oth: z=np.load(f'{CACHE}/{k}.npz'); trX.append(z['X']); trY.append(z['Y']); trS.append(z['M'][:,1])
sg=train(np.concatenate(trX),np.concatenate(trY),np.concatenate(trS)); mg=pickle.load(open('tools/oc44mg_model.pkl','rb')); m24=oc44.load_model()
H={nm:np.zeros((len(SG),NW+1)) for nm in ('SG','ALL3','MG+SG','SH_SG','SH_MGSG')}; N=np.zeros((len(SG),NW+1))
for ci,k in enumerate(SG):
    z=D[k]; X,Y,M=z['X'],z['Y'],z['M']; pos=M[:,3]-M[:,2]; ev=pos<=W*NW; X,Y,M,pos=X[ev],Y[ev],M[ev],pos[ev]; S=M[:,1]
    a,b,c=scores(sg,X,S),scores(mg,X,S),scores(m24,X,S); sc={'SG':a,'ALL3':a+b+c,'MG+SG':a+b}
    key={}
    for i,(_,sd,t,n) in enumerate(M): key.setdefault(t,[None,None])[sd]=i
    for nm,s_ in sc.items():
        top=np.argsort(-s_,1,kind='stable')[:,:4]; inn=(top==Y[:,None]).any(1); t1=top[:,0]==Y
        for t,(i,j) in key.items():
            if i is None or j is None: continue
            w=(pos[i]-1)//W+1; H[nm][ci,w]+=inn[i]&inn[j]
            if nm=='SG': N[ci,w]+=1; H['SH_SG'][ci,w]+=t1[i]&t1[j]
            if nm=='MG+SG': H['SH_MGSG'][ci,w]+=t1[i]&t1[j]
for nm in H: print(nm, 'by window old->new:', ' '.join(f'{100*H[nm][:,w].sum()/N[:,w].sum():.2f}' for w in range(NW,0,-1)), f' all {100*H[nm][:,1:].sum()/N[:,1:].sum():.2f}%')
for nm in ('SG','ALL3'):
  for k_ in (4,6):
    L=[]
    for w in range(NW-1,0,-1):
        past=H[nm][:,w+1:].sum(1)/N[:,w+1:].sum(1); top=np.argsort(-past)[:k_]; L.append((100*H[nm][top,w].sum()/N[top,w].sum(),100*H[nm][:,w].sum()/N[:,w].sum()))
    print(nm,'top',k_,'picked on older windows -> next:',' | '.join(f'{a:.1f} v {b:.1f}' for a,b in L), f' mean {np.mean([a for a,_ in L]):.2f} v {np.mean([b for _,b in L]):.2f}')
r=H['SG'][:,1:].sum(1)/N[:,1:].sum(1); print('per chart SG 900:',' '.join(f'{SG[i]}:{100*r[i]:.1f}' for i in np.argsort(-r)))
r=H['ALL3'][:,1:].sum(1)/N[:,1:].sum(1); print('per chart ALL3 900:',' '.join(f'{SG[i]}:{100*r[i]:.1f}' for i in np.argsort(-r)))
pickle.dump({'H':H,'N':N,'SG':SG},open(f'{CACHE}/sagun_bulk.pkl','wb'))
