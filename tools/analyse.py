#!/usr/bin/env python3
"""
Post-processing of the Icepak data-hall run.

    python3 tools/analyse.py

Reads data/case_setup.txt (the Icepak object export: fans, racks, grilles, openings),
data/rci_rti_zones.csv (per-face temperatures and flows exported from the result) and
data/residuals.res, and writes to plots/:
    rack_intake_map.png     plan of the hall, every rack coloured by its intake temperature
    rack_histograms.png     distribution of intake temperature and rack temperature rise
    intake_along_rows.png   intake temperature along each of the 12 rows
    fanwall_return.png      return temperature at the 16 running fan-wall bays
    residuals.png           solver convergence
and data/rack_results.csv (intake, exhaust and rise per rack, with position).
"""
import pandas as pd, numpy as np, re, os
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=os.path.join(ROOT,'data'); OUT=os.path.join(ROOT,'plots')
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
# ---- geometry from Case_Setup
L=[l.rstrip('\r\n') for l in open(f'{S}/case_setup.txt',encoding='latin1',newline='')]
def section(title):
    i=L.index('# '+title); hdr=L[i+2].split(','); rows=[]
    for l in L[i+3:]:
        if l.startswith('#') or not l.strip(): break
        rows.append(l.split(','))
    return pd.DataFrame(rows,columns=hdr)
op=section('Openings Rectangular'); bl=section('Blocks Prism'); fa=section('Fans Rectangular'); fo=section('Fans Rectangular Object')
for d in (op,bl,fa):
    for c in ['xs','ys','zs','xe','ye','ze']: d[c]=d[c].astype(float)
# ---- zones
z=pd.read_csv(f'{S}/rci_rti_zones.csv')
r=z[z.Group=='rack'].copy()
r['rack']=r.Zone.str.replace(r' minz( 1)?$','',regex=True).str.replace('opening_','')
T='T mass-weighted [C]'
intake=r[r.Role=='rack intake'].set_index('rack')[T]; exhaust=r[r.Role=='rack exhaust'].set_index('rack')[T]
d=pd.DataFrame({'Tin':intake,'Tout':exhaust}); d['dT']=d.Tout-d.Tin
opi=op.assign(rack=op.name.str.replace('opening_','')).set_index('rack')
d=d.join(opi[['xs','xe','zs']]); d['x']=(d['xs']+d['xe'])/2
d['row']=d.index.str.extract(r'Set_(\d+)_',expand=False).astype(int).values
d.drop(columns=['xs','xe']).round(3).to_csv(os.path.join(S,'rack_results.csv'))
print(d.describe().round(2))
# rack block footprints
rb=bl[bl.name.str.startswith('RackRow')].copy(); rb['rack']=rb.name
d2=d.join(rb.set_index('rack')[['zs','ze']].rename(columns={'zs':'bz0','ze':'bz1'}))
# ---- 1 rack intake map
fig,ax=plt.subplots(figsize=(9,8.6))
cmap=plt.get_cmap('coolwarm'); norm=plt.Normalize(18,27)
for _,q in d2.iterrows():
    ax.add_patch(Rectangle((q['xs'],q.bz0),q['xe']-q['xs'],q.bz1-q.bz0,fc=cmap(norm(q.Tin)),ec='0.3',lw=0.3))
for _,f in bl[bl.name.str.startswith('FW_')].iterrows():
    active=('inlet_'+f['name']) in set(fa.name)
    ax.add_patch(Rectangle((f['xs'],f['zs']),f['xe']-f['xs'],f['ze']-f['zs'],fc='#9ecae1' if active else '0.85',ec='k',lw=0.6,hatch=None if active else '//'))
ax.set_xlim(0,34); ax.set_aspect('equal')
ax.set_xlabel('x [m]'); ax.set_ylabel('z [m]')
ax.set_title('Rack intake temperature (mass-weighted, per rack)')
sm=plt.cm.ScalarMappable(norm=norm,cmap=cmap); fig.colorbar(sm,ax=ax,shrink=0.7,label='intake temperature [°C]  (ASHRAE recommended 18–27 °C)')
ax.text(3.75,-1.6,'fan wall (left)',ha='center',fontsize=9); ax.text(30.25,-1.6,'fan wall (right)',ha='center',fontsize=9); ax.set_ylim(-2.2,36)
ax.text(17,34.2,'blue: cooling unit running   hatched: corner unit switched off',ha='center',fontsize=8,color='0.3')
fig.tight_layout(); fig.savefig(f'{OUT}/rack_intake_map.png',dpi=160); plt.close(fig)
# ---- 2 histograms
fig,ax=plt.subplots(1,2,figsize=(12,4.2))
ax[0].axvspan(18,27,color='#2ca02c',alpha=0.10,label='ASHRAE recommended (18–27 °C)')
ax[0].hist(d.Tin,bins=np.arange(18,24.01,0.25),color='#1f77b4',ec='w')
ax[0].set(xlabel='rack intake temperature [°C]',ylabel='number of racks',title=f'Intake: min {d.Tin.min():.1f}, mean {d.Tin.mean():.1f}, max {d.Tin.max():.1f} °C')
ax[0].set_xlim(17.5,28); ax[0].legend(fontsize=9,loc='upper right')
ax[1].hist(d.dT,bins=25,color='#d62728',ec='w'); ax[1].axvline(d.dT.mean(),c='k',ls='--',lw=1)
ax[1].set(xlabel='rack ΔT = exhaust − intake [K]',ylabel='number of racks',title=f'Rack temperature rise: mean {d.dT.mean():.1f} K')
fig.tight_layout(); fig.savefig(f'{OUT}/rack_histograms.png',dpi=160); plt.close(fig)
# ---- 3 intake temperature along the row (x), per row
fig,ax=plt.subplots(figsize=(11,4.2))
cm=plt.get_cmap('viridis')
for k,(row,g) in enumerate(sorted(d.groupby('row'),key=lambda t:t[1].zs.mean())):
    g=g.sort_values('x'); ax.plot(g.x,g.Tin,'-',lw=1.2,color=cm(k/11),label=f'row at z = {g.zs.mean():.1f} m')
ax.axhline(27,c='r',ls='--',lw=1); ax.text(26.3,27.15,'27 °C, ASHRAE recommended limit',color='r',fontsize=9,ha='right')
ax.set(xlabel='position along the row, x [m]',ylabel='intake temperature [°C]',ylim=(18,28),title='Rack intake temperature along each row')
ax.legend(ncol=4,fontsize=8,loc='upper left',bbox_to_anchor=(0,0.92)); fig.tight_layout(); fig.savefig(f'{OUT}/intake_along_rows.png',dpi=160); plt.close(fig)
# ---- 4 fan wall return temperature
cz=z[(z.Group=='cooling')&(z.Role=='return')].copy()
cz['side']=np.where(cz.Zone.str.contains('Left'),'left wall','right wall')
cz['bay']=cz.Zone.str.extract(r'_(\d+)_01').astype(int)
fz=fa.set_index('name')
cz['zc']=[(fz.loc[n.split(' ')[0],'zs']+fz.loc[n.split(' ')[0],'ze'])/2 for n in cz.Zone]
fig,ax=plt.subplots(figsize=(7.5,4))
for s,m in (('left wall','o'),('right wall','s')):
    g=cz[cz.side==s].sort_values('zc'); ax.plot(g.zc,g[T],m+'-',label=s)
ax.set(xlabel='fan-wall bay position, z [m]',ylabel='return air temperature [°C]',title='Return temperature at each fan-wall unit (supply 18.3 °C)')
ax.legend(); ax.grid(alpha=0.3); fig.tight_layout(); fig.savefig(f'{OUT}/fanwall_return.png',dpi=160); plt.close(fig)
# ---- 5 residuals
res=[]
for l in open(f'{S}/residuals.res'):
    it=int(l.split()[0]); vals=dict(re.findall(r'\{([\w-]+) ([\d.eE+-]+)\}',l)); res.append((it,vals))
fig,ax=plt.subplots(figsize=(7.5,4))
for k in ['continuity','x-velocity','y-velocity','z-velocity','energy','k','epsilon']:
    ax.semilogy([i for i,_ in res],[float(v[k]) for _,v in res],label=k,lw=1.2)
ax.set(xlabel='iteration',ylabel='scaled residual',title='Convergence (300 iterations, standard k-ε)'); ax.legend(ncol=2,fontsize=8); ax.grid(alpha=0.3,which='both')
fig.tight_layout(); fig.savefig(f'{OUT}/residuals.png',dpi=160); plt.close(fig)
print('final residuals',res[-1])
print('return temps', cz[T].min(), cz[T].max(), cz[T].mean())
print('per-row mean intake', d.groupby('row').Tin.agg(['mean','max']).round(2).sort_values('max').tail(4))
print('hottest racks', d.sort_values('Tin').tail(5)[['Tin','x','zs']])
print('dT range', d.dT.min(), d.dT.max())
