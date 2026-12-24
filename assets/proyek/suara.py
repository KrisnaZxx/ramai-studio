#!/usr/bin/env python3
"""Suara episode. Jalankan di folder proyek:
  python3 suara.py taksir                              perkiraan durasi dari naskah
  python3 suara.py naskah                              teks siap tempel ke TTS, satu kotak per tokoh
  python3 suara.py cek krisna=a.mp3 nanda=b.mp3        cek isi rekaman, potong per kalimat, cari waktu tiap kata (satu file campuran: semua=a.mp3)
  python3 suara.py cek "krisna#9=c.mp3"                ganti satu kalimat saja (nomor adegan 9), yang lain tetap
  python3 suara.py susun [--draf]                      gabung suara+musik+efek -> audio/campuran.wav dan jadwal.json (--draf: tanpa rekaman)"""
import sys,os,re,json,glob,wave,subprocess,itertools,numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/';SR=44100;FPS=30
EP=json.load(open(D+'episode.json'));AD=EP['adegan'];TK=EP['tokoh']
dlg=[i for i,e in enumerate(AD) if e.get('teks')]
for i in dlg:
    if AD[i].get('tokoh') not in TK: sys.exit(f"adegan {i+1}: tokoh \"{AD[i].get('tokoh')}\" tidak ada di daftar tokoh")
for i,e in enumerate(AD):
    if not e.get('teks') and not e.get('aksi'): sys.exit(f'adegan {i+1}: harus punya "teks" (dialog) atau "aksi" (detik tanpa dialog)')
kata=lambda i:AD[i]['teks'].split()
huruf=lambda s:re.sub(r'[^a-z]','',s.lower())
taksiran=lambda i:.12+.052*len(huruf(AD[i]['teks']))+.12*len(re.findall(r'[,.!?](?=\s)',AD[i]['teks']))
jeda=lambda i:AD[i].get('jeda',.12)
def tulis(n,a):
    with wave.open(n,'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes())
def baca(f,sr=SR,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ar',str(sr),'-ac','1','-f','s16le','-'],check=True,capture_output=True).stdout,np.int16)/32768
def energi(a,h=SR//100): e=np.sqrt(np.mean(a[:len(a)//h*h].reshape(-1,h)**2,1)+1e-10);return np.convolve(e,np.ones(3)/3,'same')

# ---------- pengecek ----------
MODEL=os.environ.get('LEMARI_ASR',os.path.expanduser('~/.cache/lemari-asr'))
def pengenal():
    d=glob.glob(MODEL+'/*omnilingual*ctc*/')
    if not d: return None
    try: import sherpa_onnx
    except ImportError: return None
    return sherpa_onnx.OfflineRecognizer.from_omnilingual_asr_ctc(model=d[0]+'model.int8.onnx',tokens=d[0]+'tokens.txt',num_threads=os.cpu_count() or 2)
def dengar(R,f):   # -> [(huruf, detik)], dipecah di jeda karena model terbatas sekitar 40 dtk
    a=baca(f,16000).astype(np.float32);e=np.sqrt(np.convolve(a**2,np.ones(1600)/1600,'same'));p=0;o=[]
    while p<len(a):
        q=len(a)
        if q-p>25*16000: w=e[p+12*16000:p+25*16000];q=p+12*16000+int(np.argmin(w))
        s=R.create_stream();s.accept_waveform(16000,a[p:q]);R.decode_stream(s);o+=[(c,p/16000+t) for k,t in zip(s.result.tokens,s.result.timestamps) for c in (k.lower() if k.strip() else ' ')]+[(' ',q/16000)];p=q
    return o
MIRIP=[set(x) for x in ('eiay','uo','kgcq','bp','dt','szjcx','fvp','lr','mn','uw','iy','hk','ea')]
def nilai(a,b): return 2 if a==b else .6 if any(a in m and b in m for m in MIRIP) else -1
def sejajar(E,H):  # Needleman-Wunsch: huruf naskah -> indeks huruf terdengar
    n,m=len(E),len(H);S=np.zeros((n+1,m+1));S[:,0]=-.7*np.arange(n+1);S[0]=-.7*np.arange(m+1);B=np.zeros((n+1,m+1),np.int8)
    for i in range(1,n+1):
        for j in range(1,m+1):
            c=(S[i-1,j-1]+nilai(E[i-1],H[j-1][0]),S[i-1,j]-.7,S[i,j-1]-.7);k=int(np.argmax(c));S[i,j]=c[k];B[i,j]=k
    o=[None]*n;i,j=n,m
    while i and j:
        k=B[i,j]
        if k==0:
            if nilai(E[i-1],H[j-1][0])>0: o[i-1]=j-1
            i-=1;j-=1
        elif k==1: i-=1
        else: j-=1
    return o
def cocokkan(baris,H0):
    H=[(c,t) for c,t in H0 if c.isalpha()];E=[];peta=[]
    for b,i in enumerate(baris):
        for k,w in enumerate(kata(i)):
            for c in huruf(w): E.append(c);peta.append((b,k))
    o=sejajar(E,H);hasil=[]
    for b,i in enumerate(baris):
        ix=[q for q,p in enumerate(peta) if p[0]==b];kena=[o[q] for q in ix if o[q] is not None];sk=sum(1 if E[q]==H[o[q]][0] else .6 for q in ix if o[q] is not None)/max(1,len(ix))
        mw=[]
        for k in range(len(kata(i))):
            q=[z for z in ix if peta[z][1]==k];v=next(((n,o[z]) for n,z in enumerate(q) if o[z] is not None),None);mw.append(None if v is None else H[v[1]][1]-.03-.05*v[0])
        hasil.append(dict(i=i,cocok=round(sk,2),awal=H[min(kena)][1] if kena else None,akhir=H[max(kena)][1] if kena else None,a=min(kena) if kena else None,z=max(kena) if kena else None,kata=mw))
    pakai={q for q in o if q is not None};ekstra=[];r=[]
    for q in range(len(H)+1):
        if q<len(H) and q not in pakai: r.append(q)
        else:
            if len(r)>=5: ekstra.append((''.join(H[z][0] for z in r),H[r[0]][1]))
            r=[]
    for h in hasil:
        h['terdengar']='' if h['a'] is None else ''.join(c for c,t in H0 if H[h['a']][1]-1e-6<=t<=H[h['z']][1]+1e-6).strip()
    return hasil,ekstra
def cadangan(baris,a):  # tanpa model: kelompokkan potongan bersuara supaya panjangnya sebanding dengan naskah
    e=energi(a);on=np.where(e>.06*np.percentile(e,95))[0];P=[p for p in np.split(on,np.where(np.diff(on)>10)[0]+1) if len(p)>3];n,m=len(P),len(baris)
    if n<m: sys.exit(f'Hanya ada {n} potongan suara untuk {m} kalimat. Jeda terlalu pendek atau ada kalimat hilang; pasang model pengecek (siapkan.sh) atau minta rekaman ulang.')
    g=np.array([len(huruf(AD[i]['teks']))+3 for i in baris],float);g*=sum(map(len,P))/g.sum();C=np.full((m+1,n+1),1e9);C[0,0]=0;B={}
    for k in range(1,m+1):
        for j in range(k,n+1):
            for i in range(k-1,j):
                c=C[k-1,i]+abs(np.log((sum(map(len,P[i:j]))+1)/g[k-1]))*3-(min(1,(P[i][0]-P[i-1][-1])/100) if i else 0)
                if c<C[k,j]: C[k,j]=c;B[k,j]=i
    j=n;o=[]
    for k in range(m,0,-1): i=B[k,j];o.append((P[i][0]/100,P[j-1][-1]/100));j=i
    H=[]
    for i,(p,q) in zip(baris,o[::-1]):
        ws=kata(i);on=(e[int(p*100):int(q*100)+1]>.08*np.percentile(e,95));c=np.cumsum(on)/max(1,on.sum());w=np.cumsum([len(huruf(x))+1 for x in ws]);H.append(dict(i=i,cocok=None,awal=p,akhir=q,terdengar='(tidak dicek)',kata=[p+float(np.searchsorted(c,z))/100 for z in np.r_[0,w[:-1]/w[-1]]]))
    return H,[]
def cek(args):
    F=dict(x.split('=',1) for x in args);R=pengenal();perlu={k for k in (AD[i]['tokoh'] for i in dlg)}
    if 'semua' not in F:
        for k in F:
            k=k.split('#')[0]
            if k not in TK: sys.exit(f'tokoh "{k}" tidak ada. Pilihan: {", ".join(perlu)}')
        if perlu-set(F) and not any('#' in k for k in F): print('BELUM ADA rekaman untuk:',', '.join(perlu-set(F)))
    if not R: print('PERINGATAN: model pengecek tidak ada, isi ucapan TIDAK bisa dicek dan waktu kata hanya perkiraan.')
    grup=[('semua',F['semua'],dlg)] if 'semua' in F else [(k,f,[int(k.split('#')[1])-1] if '#' in k else [i for i in dlg if AD[i]['tokoh']==k]) for k,f in F.items()]
    T={k:(dengar(R,f) if R else None) for k,f,_ in grup};H={k:(cocokkan(b,T[k]) if R else cadangan(b,baca(f))) for k,f,b in grup};rata=lambda h:np.mean([x['cocok'] for x in h])
    if R and len(grup)==2:
        (a,fa,ba),(b,fb,bb)=grup;x,y=cocokkan(ba,T[b]),cocokkan(bb,T[a])
        if rata(x[0])+rata(y[0])>rata(H[a][0])+rata(H[b][0])+.4: print(f'CATATAN: file {a} dan {b} tertukar; sudah ditukar balik otomatis.');grup=[(a,fb,ba),(b,fa,bb)];H={a:x,b:y}
    os.makedirs(D+'audio',exist_ok=True);data={};masalah=0
    for k,f,b in grup:
        a=baca(f,af='highpass=f=70');e=energi(a);thr=.05*np.percentile(e,95);h,eks=H[k];print(f'\n== {k}: {os.path.basename(f)}, {len(a)/SR:.1f} dtk, {len(b)} kalimat')
        for n,x in enumerate(h):
            i=x['i'];c=x['cocok']
            if x['awal'] is None or (c is not None and c<.4): st='HILANG/SALAH';masalah+=1
            elif c is not None and c<.68: st='PERIKSA';masalah+=1
            else: st='ok'
            if x['awal'] is not None:
                bw=max((y['akhir'] for y in h[:n] if y['akhir'] is not None),default=-.02)+.04;at=min((y['awal'] for y in h[n+1:] if y['awal'] is not None),default=len(a)/SR+.05)-.04
                p=int(x['awal']*100);q=min(len(e)-1,int(x['akhir']*100)+3);lo=max(bw,x['awal']-.22);hi=min(at,x['akhir']+.45)
                while p/100>lo and p>0 and e[p-1]>thr: p-=1
                while q/100<hi and q<len(e)-1 and e[q:q+5].max()>thr: q+=1
                p0=max(0,p/100-.03);p1=min(len(a)/SR,q/100+.05);w=x['kata'];w[0]=p/100
                for z in range(1,len(w)):
                    if w[z] is None: nx=next((v for v in w[z+1:] if v is not None),p1);w[z]=(w[z-1]+nx)/2
                    w[z]=max(w[z],w[z-1]+.05)
                data[i]=dict(file=os.path.abspath(f),awal=round(p0,3),akhir=round(p1,3),kata=[round(v-p0,3) for v in w])
                if n==len(h)-1 and len(a)>2000 and np.sqrt(np.mean(a[-900:]**2))>.25*np.percentile(e,95): st+=' + UJUNG TERPOTONG';masalah+=1
            print(f"{i+1:>3}. [{st}] {'' if c is None else str(int(c*100))+'% '}{AD[i]['teks']}"+('' if st=='ok' else f"   << terdengar: \"{x['terdengar']}\""))
        for s,t in eks: print(f'     TAMBAHAN di {t:.1f} dtk, tidak ada di naskah: "{s}"');masalah+=1
    lama=json.load(open(D+'audio/potongan.json')) if os.path.exists(D+'audio/potongan.json') and 'semua' not in F else {};lama={k:v for k,v in lama.items() if int(k) in dlg and AD[int(k)]['tokoh'] not in F};lama.update(data)
    json.dump(lama,open(D+'audio/potongan.json','w'));print('\nKESIMPULAN:','semua kalimat cocok dengan naskah.' if not masalah and R else f'{masalah} hal perlu diperiksa.' if R else 'dipotong tanpa dicek isinya.')

# ---------- susun ----------
def baris_caption(ws):  # pembagian baris paling seimbang: maks 19 huruf / 4 kata, putus di tanda baca
    n=len(ws);C=[0]+[1e9]*n;B=[0]*(n+1)
    for j in range(1,n+1):
        for i in range(max(0,j-4),j):
            s=' '.join(ws[i:j]);c=C[i]+(len(s)-13)**2+(4000 if len(s)>19 and j-i>1 else 0)+30+sum(250 for w in ws[i:j-1] if w[-1] in '.!?')+sum(25 for w in ws[i:j-1] if w[-1]==',')
            if c<C[j]: C[j]=c;B[j]=i
    o=[];j=n
    while j: o.append((B[j],j));j=B[j]
    return o[::-1]
def nada(f,d,h=(1,.45,.2),k=7): x=np.arange(int(d*SR))/SR;return sum(a*np.sin(2*np.pi*f*(j+1)*x) for j,a in enumerate(h))*np.exp(-k*x)*np.minimum(x*300,1)
mid=lambda m:440*2**((m-69)/12);rg=np.random.default_rng(1)
def _x(d): return np.arange(int(d*SR))/SR
def tumpuk(*l):
    o=np.zeros(max(int(t*SR)+len(a) for t,a in l))
    for t,a in l: o[int(t*SR):int(t*SR)+len(a)]+=a
    return o
derau=lambda d,n:np.convolve(rg.normal(size=int(d*SR)),np.ones(n)/n,'same')
EFEK={'wus':lambda:derau(.22,9)*np.sin(np.pi*_x(.22)/.22)**2*.45,'pop':lambda:np.sin(2*np.pi*(560*_x(.2)+900*_x(.2)**2))*np.exp(-28*_x(.2))*.3,
 'ding':lambda:tumpuk((0,nada(1568,.9,(1,.3,.25),5)),(.08,nada(2093,.8,(1,.3),5)))*.13,'koin':lambda:tumpuk((0,nada(1976,.15,k=12)),(.07,nada(2637,.6,k=7)))*.14,
 'dum':lambda:np.sin(2*np.pi*(95*_x(.5)-60*_x(.5)**2))*np.exp(-6*_x(.5))*.8,'tik':lambda:tumpuk(*[(q*.42,np.sin(2*np.pi*1400*_x(.1))*np.exp(-45*_x(.1))) for q in range(3)])*.08,
 'brak':lambda:(derau(.35,25)*3+np.sin(2*np.pi*70*_x(.35)))*np.exp(-16*_x(.35))*.7,'derap':lambda:tumpuk(*[(q*.17,np.sin(2*np.pi*130*_x(.2))*np.exp(-45*_x(.2))) for q in range(5)])*.4,
 'kaget':lambda:tumpuk(*[(0,nada(mid(m),1.1,(1,.6,.4,.3),3)) for m in (48,54,57,63)],(0,derau(.12,5)*.5))*.16,'gagal':lambda:tumpuk(*[(j*.26,nada(mid(m),.4 if j<3 else .9,(1,.6,.45,.3),4 if j<3 else 2.5)) for j,m in enumerate((58,57,56,55))])*.13,
 'notif':lambda:tumpuk((0,nada(1319,.2,k=14)),(.11,nada(1760,.5,k=9)))*.16,'jangkrik':lambda:np.sin(2*np.pi*4300*_x(1.2))*(np.sin(2*np.pi*26*_x(1.2))>0)*(np.sin(2*np.pi*1.7*_x(1.2))>0)*.03,'kunyah':lambda:tumpuk(*[(q*.24,derau(.09,6)*np.hanning(int(.09*SR))) for q in range(4)])*.4}
MUSIK={'santai':(118,[(48,60,64,67),(45,57,60,64),(41,57,60,65),(43,59,62,67)],.045,11),'tegang':(132,[(45,57,58,64),(45,57,58,63),(44,56,59,63),(44,56,57,62)],.045,14),'sedih':(76,[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)],.05,5),'kocak':(140,[(48,60,63,66),(48,60,64,67),(43,59,62,65),(43,59,63,67)],.045,16)}
def susun(draf):
    pt={} if draf else {int(k):v for k,v in json.load(open(D+'audio/potongan.json')).items()} if os.path.exists(D+'audio/potongan.json') else sys.exit('Belum ada rekaman. Jalankan "cek" dulu, atau "susun --draf".');kur=[i+1 for i in dlg if i not in pt]
    if kur and not draf: sys.exit(f'Rekaman untuk adegan {kur} belum ada.')
    src={f:baca(f,af='highpass=f=70') for f in {v['file'] for v in pt.values()}};t=.25 if AD[0].get('teks') else 0;SG=[];DL=[];SU=[];FX=[];MU=[];ms=EP.get('musik','santai')
    for i,e in enumerate(AD):
        ms=e.get('musik',ms);t0=t;vis=max(0,t-.06) if i else 0;tg=e.get('tengah');g=dict(i=i,bagian=0,mulai=round(vis,3))
        if e.get('teks'):
            ws=kata(i)
            if draf: d=taksiran(i);w=np.cumsum([0]+[len(huruf(z))+1 for z in ws]);wk=[round(float(d*z/w[-1]),3) for z in w[:-1]];mul=[round(.5+.45*np.sin(j*1.9+i),2) for j in range(int(d*FPS)+1)]
            else:
                p=pt[i];a=src[p['file']][int(p['awal']*SR):int(p['akhir']*SR)].copy();wk=list(p['kata']);en=energi(a);sp=np.where(en<.05*np.percentile(en,95))[0]
                for r in [q for q in np.split(sp,np.where(np.diff(sp)>1)[0]+1) if len(q)>e.get('jedaDalam',.3)*100][::-1]:   # jeda panjang di dalam kalimat dipendekkan
                    if r[0]<5 or r[-1]>len(en)-5: continue
                    u,v=r[0]/100+.08,r[-1]/100-.08;a=np.r_[a[:int(u*SR)],a[int(v*SR):]];wk=[z-(v-u) if z>=v-.05 else min(z,u) for z in wk]
                n=int(.012*SR);a[:n]*=np.linspace(0,1,n);a[-2*n:]*=np.linspace(1,0,2*n);tp=e.get('tempo',1)
                if tp!=1: tulis(D+'audio/t.wav',a);a=baca(D+'audio/t.wav',af=f'atempo={tp}');os.remove(D+'audio/t.wav');wk=[z/tp for z in wk]
                rm=np.sqrt(np.mean(a[:len(a)//882*882].reshape(-1,882)**2,1));a=np.tanh(a*(.2*e.get('keras',1)/np.percentile(rm,85))*1.1)/1.1*.95;d=len(a)/SR;SU.append((t,a))
                rm=np.array([np.sqrt(np.mean(a[int(j*SR/FPS):int((j+1)*SR/FPS)]**2)+1e-9) for j in range(int(d*FPS))]);mul=[round(float(z),2) for z in np.clip(rm/np.percentile(rm,92),0,1)**.8]
            br=baris_caption(ws);DL.append(dict(i=i,tokoh=e['tokoh'],mulai=round(t,3),lama=round(d,3),baris=[[[ws[z].upper(),round(max(0,wk[z]),3)] for z in range(p,q)] for p,q in br],mulut=mul))
            if len(br)>1: g['baris2']=round(t+wk[br[1][0]]-.04,3)
            tt=t+wk[min(len(ws),tg.get('kata',2))-1]-.05 if tg else None
        else: d=e['aksi'];tt=t+tg.get('detik',d/2) if tg else None
        t+=d+(jeda(i) if e.get('teks') else 0);SG.append(g)
        if tg: g['selesai']=round(tt,3);SG.append(dict(i=i,bagian=1,mulai=round(tt,3)))
        for o,b in ((e,vis),(tg or {},tt)):
            for f in o.get('efek',[]):
                f=[f] if isinstance(f,str) else f
                if f[0] not in EFEK: sys.exit(f'adegan {i+1}: efek "{f[0]}" tidak ada. Pilihan: {", ".join(EFEK)}')
                FX.append((b+(f[1] if len(f)>1 else 0),f[0]))
        if ms and ms not in MUSIK: sys.exit(f'adegan {i+1}: musik "{ms}" tidak ada. Pilihan: {", ".join(MUSIK)}, false')
        nm=False if e.get('hening') else ms
        if MU and MU[-1][0]==nm: MU[-1][2]=t
        else: MU.append([nm,t0 if MU else 0,t])
    total=round(t+(.35 if AD[-1].get('teks') else 0),2)
    for g,h in zip(SG,SG[1:]): g.setdefault('selesai',h['mulai'])
    SG[-1]['selesai']=total;M=np.zeros(int((total+2)*SR));V=np.zeros_like(M)
    def pasang(B,t,a,v=1):
        i=max(0,int(t*SR));n=min(len(a),len(B)-i);B[i:i+n]+=a[:n]*v
    for nm,p,q in MU:
        if not nm: continue
        bpm,ak,v,k=MUSIK[nm];b=30/bpm;z=0
        while p+z*b<q:
            c=ak[(z//8)%4]
            if z%4==0: pasang(M,p+z*b,nada(mid(c[0]),.45),v*1.5)
            pasang(M,p+z*b,nada(mid(c[1+[0,2,1,2][z%4]]+12),.35,k=k),v if z%2 else v*.7);z+=1
    for t1,f in FX: pasang(M,t1,EFEK[f]())
    for t1,a in SU: pasang(V,t1,a)
    en=np.convolve(np.abs(V),np.ones(4000)/4000,'same');M=(M*(1-.45*np.clip(en*8,0,1))+V*.95)[:int(total*SR)];os.makedirs(D+'audio',exist_ok=True);tulis(D+'audio/t.wav',M*.6)
    r=subprocess.run(['ffmpeg','-hide_banner','-i',D+'audio/t.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;L=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]);gn=max(-6,min(24,-14.5-L)) if L>-60 else 0
    subprocess.run(['ffmpeg','-v','error','-y','-i',D+'audio/t.wav','-af',f'volume={gn}dB,alimiter=limit=0.84:level=false,aresample={SR}',D+'audio/campuran.wav'],check=True);os.remove(D+'audio/t.wav')
    json.dump(dict(fps=FPS,total=total,draf=draf,segmen=SG,dialog=DL),open(D+'jadwal.json','w'));print(f'total {total} dtk'+(' (DRAF, tanpa suara)' if draf else ''))
    for q in DL: print(f"{q['mulai']:7.2f}  {q['tokoh']:<10} "+' / '.join(' '.join(w for w,_ in b) for b in q['baris']))
def taksir():
    t=sum(taksiran(i)+jeda(i) for i in dlg)+sum(e.get('aksi',0) for e in AD)+.6;print(f'perkiraan {t:.0f} dtk'+(f" (target {EP['durasi']} dtk)" if EP.get('durasi') else '')+f', {len(dlg)} kalimat')
    for k in TK:
        l=[i for i in dlg if AD[i]['tokoh']==k]
        if l: print(f'  {k}: {len(l)} kalimat, {sum(len(kata(i)) for i in l)} kata')
    for i in dlg:
        if re.search(r'\d',AD[i]['teks']): print(f'  adegan {i+1}: tulis angka dengan huruf supaya TTS dan pengecek tidak salah: "{AD[i]["teks"]}"')
        if len(kata(i))>12: print(f'  adegan {i+1}: {len(kata(i))} kata, sebaiknya dipecah')
def naskah():
    for k,c in TK.items():
        l=[i for i in dlg if AD[i]['tokoh']==k]
        if not l: continue
        s=c.get('suara',{});print(f"### {k} ({len(l)} kalimat)\nSuara: {s.get('voice','(pilih)')}\nGaya: {s.get('gaya','(isi)')}\n```\n"+'\n\n'.join(AD[i].get('tts',AD[i]['teks']) for i in l)+'\n```\n')
if __name__=='__main__':
    a=sys.argv[1:] or ['']
    if a[0]=='taksir': taksir()
    elif a[0]=='naskah': naskah()
    elif a[0]=='cek' and len(a)>1: cek(a[1:])
    elif a[0]=='susun': susun('--draf' in a)
    else: print(__doc__)
