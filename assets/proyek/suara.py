#!/usr/bin/env python3
"""Suara episode. Jalankan di folder proyek:
  python3 suara.py taksir                              perkiraan durasi dari naskah
  python3 suara.py naskah                              teks siap tempel ke TTS, satu kotak per tokoh
  python3 suara.py buat                                buat semua suara lewat Speko AI, cek, dan ulangi yang salah (nomor adegan opsional: buat 9 13)
  python3 suara.py cek bagas=a.mp3 nanda=b.mp3        cek isi rekaman, potong per kalimat, cari waktu tiap kata (satu file campuran: semua=a.mp3)
  python3 suara.py cek "bagas#9=c.mp3"                ganti satu kalimat saja (nomor adegan 9), yang lain tetap
  python3 suara.py sampel [id warga...]                contoh suara tiap warga -> suara/sampel/
  python3 suara.py periksa                             periksa hasil/video.mp4: teknis, volume, dialog, tata letak, lembar gambar
  python3 suara.py efek                                daftar efek, musik, suasana
  python3 suara.py susun [--draf]                      gabung suara+musik+efek -> audio/campuran.wav dan jadwal.json (--draf: tanpa rekaman)"""
import sys,os,re,json,glob,wave,subprocess,numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/';SR=44100;FPS=30
EP=json.load(open(D+'episode.json'));AD=EP['adegan']
WG=json.load(open(D+'warga.json')) if os.path.exists(D+'warga.json') else {}
def tokoh_lengkap(T):   # ["bagas","bu-yati"] atau {"yati":"bu-yati"} atau {"yati":{"dari":"bu-yati","topi":...}} -> konfigurasi penuh dari warga.json
    o={}
    for n,c in ({x:x for x in T} if isinstance(T,list) else T).items():
        c={'dari':c} if isinstance(c,str) else dict(c);d=c.pop('dari',None)
        if d and d not in WG: sys.exit(f'warga "{d}" tidak ada. Pilihan: {", ".join(WG)}')
        o[n]={**(WG[d]['tampilan'] if d else {}),**({'suara':{**WG[d]['suara'],'warga':d}} if d else {}),**c}
    return o
TK=EP['tokoh']=tokoh_lengkap(EP['tokoh'])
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
    with wave.open(n,'wb') as w: w.setnchannels(a.shape[1] if a.ndim>1 else 1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes())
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
def nilai(a,b): return 2 if a==b else 1.2 if not b.isascii() else .6 if any(a in m and b in m for m in MIRIP) else -1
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
        ix=[q for q,p in enumerate(peta) if p[0]==b];kena=[o[q] for q in ix if o[q] is not None];sk=sum(1 if E[q]==H[o[q]][0] else .85 if not H[o[q]][0].isascii() else .6 for q in ix if o[q] is not None)/max(1,len(ix))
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
        a=baca(f,af='highpass=f=70');e=energi(a);thr=.05*np.percentile(e,95);h,eks=H[k];(None if '#' in k and len(grup)>1 else print(f'\n== {k}: {os.path.basename(f)}, {len(a)/SR:.1f} dtk, {len(b)} kalimat'))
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
ASET=next((p for p in (D+'aset-suara/',D+'../suara/') if os.path.exists(p+'efek.json')),None);SAYA=D+'efek-saya/'
_muat={}
def muat(f):   # berkas suara stereo (n,2)
    if f not in _muat: _muat[f]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar',str(SR),'-ac','2','-f','f32le','-'],check=True,capture_output=True).stdout,np.float32).reshape(-1,2)
    return _muat[f]
def daftar_efek():
    d=json.load(open(ASET+'efek.json')) if ASET else {}
    for f in sorted(glob.glob(SAYA+'*.*')): d[os.path.splitext(os.path.basename(f))[0].lower()]=dict(kelompok='saya',untuk='efek milik kanal',file=[[f,0]])   # efek kanal sendiri menang bila namanya sama
    return d
_giliran={}
def efek(n,DE):   # variasi bergilir supaya bunyi yang sama tidak terdengar berulang
    v=DE[n]['file'];i=_giliran.get(n,0);_giliran[n]=i+1;f,pk=v[i%len(v)];a=muat(f if os.path.isabs(f) else ASET+'efek/'+f)
    if DE[n]['kelompok']=='saya': m=np.sqrt(np.convolve(np.mean(a,1)**2,np.ones(2205)/2205,'same').max()+1e-9);a=a*min(4,.13/m)
    return a,pk
SUASANA={'gang':('burung','jangkrik'),'teras-kos':('burung','jangkrik'),'taman':('burung','jangkrik'),'sekolah':('burung','jangkrik'),'sawah':('burung','jangkrik'),'rooftop':('angin','angin'),'pantai':('angin','angin'),'lapangan':('burung','jangkrik'),'pos-ronda':('jangkrik','jangkrik'),'angkringan':('rame','rame'),'warteg':('rame','rame'),'kafe':('rame','rame'),'pasar':('rame','rame'),'kondangan':('rame','rame'),'minimarket':('rame','rame')}
MALAM_BAWAAN={'angkringan','pos-ronda','kamar-gamer'};LUAR={'gang','jalan-raya','taman','sekolah','pantai','sawah','angkringan','rooftop','lapangan','pasar','pos-ronda'}
def susun(draf):
    pt={} if draf else {int(k):v for k,v in json.load(open(D+'audio/potongan.json')).items()} if os.path.exists(D+'audio/potongan.json') else sys.exit('Belum ada rekaman. Jalankan "cek" dulu, atau "susun --draf".');kur=[i+1 for i in dlg if i not in pt]
    if kur and not draf: sys.exit(f'Rekaman untuk adegan {kur} belum ada.')
    src={f:baca(f,af='highpass=f=70') for f in {v['file'] for v in pt.values()}};t=.25 if AD[0].get('teks') else 0;SG=[];DL=[];SU=[];FX=[];MU=[];AM=[];ms=EP.get('musik','santai');DE=daftar_efek();oto=EP.get('efekOtomatis',True);lat=None;ss=None;TR=[];BK=[];hadir=[]
    if not ASET: sys.exit('Folder aset-suara tidak ada. Jalankan siapkan.sh lagi.')
    MUSIK={os.path.basename(f)[:-4]:f for f in glob.glob(ASET+'musik/*.mp3')+glob.glob(D+'musik-saya/*.*')};MUSIK.update({os.path.splitext(os.path.basename(f))[0].lower():f for f in glob.glob(D+'musik-saya/*.*')})
    for i,e in enumerate(AD):
        ms=e.get('musik',ms);t0=t;tg=e.get('tengah');tr,ket=e.get('transisi'),e.get('keterangan');nl=e.get('latar');idl=nl.get('id') if isinstance(nl,dict) else nl;sblm=hadir
        if nl: hadir=list(e.get('hadir') or hadir or TK)
        hadir=[h for h in hadir if h not in ([e['hilang']] if isinstance(e.get('hilang'),str) else e.get('hilang') or [])];mc=e.get('muncul') or [];hadir+=[h for h in ([mc] if isinstance(mc,str) else mc) if h not in hadir]
        # Pindah tempat atau lompat waktu selalu lewat transisi; potongan keras hanya untuk ganti kamera di tempat yang sama.
        if tr is None and i: tr='gelap' if ket else ('putus' if 'dramatis' in (idl,lat and lat['id']) else 'geser' if set(sblm)&set(hadir) else 'larut') if nl else None
        if tr and tr not in ('geser','larut','gelap','iris','putus'): sys.exit(f'adegan {i+1}: transisi "{tr}" tidak ada. Pilihan: geser, larut, gelap, iris, putus')
        lt=0 if not i or tr in (None,'putus') else e.get('lamaTransisi',1.4 if ket else {'geser':.6,'larut':.5,'gelap':.7,'iris':.8}[tr]);dt=e.get('datang')
        if lt or dt or (nl and i and tr!='putus'):
            t+=lt/2;mulai=t
            if lt: TR.append(dict(t=round(t,3),lama=lt,jenis=tr,ket=ket,arah=-1 if i and AD[i-1].get('pergi')=='kiri' else 1))
            t+=e.get('masuk',max(lt/2+(.1 if e.get('teks') else 0),1.0 if dt else .7 if nl and e.get('teks') else 0))
            if dt: SG.append(dict(i=i,bagian='datang',mulai=round(mulai,3)));vis=max(0,t-.06);FX+=[(mulai,'langkah'+('' if idl in LUAR else '-lantai'),('potong',t-mulai))] if oto else []
            else: vis=mulai
        else: vis=max(0,t-.06) if i else 0
        g=dict(i=i,bagian=0,mulai=round(vis,3))
        if e.get('teks'):
            ws=kata(i)
            if draf: d=taksiran(i);w=np.cumsum([0]+[len(huruf(z))+1 for z in ws]);wk=[round(float(d*z/w[-1]),3) for z in w[:-1]];mul=[round(.5+.45*np.sin(j*1.9+i),2) for j in range(int(d*FPS)+1)]
            else:
                p=pt[i];a=src[p['file']][int(p['awal']*SR):int(p['akhir']*SR)].copy();wk=list(p['kata']);en=energi(a);sp=np.where(en<.05*np.percentile(en,95))[0]
                for r in [q for q in np.split(sp,np.where(np.diff(sp)>1)[0]+1) if len(q)>e.get('jedaDalam',.3)*100][::-1]:   # jeda panjang di dalam kalimat dipendekkan
                    if r[0]<5 or r[-1]>len(en)-5: continue
                    u,v=r[0]/100+.08,r[-1]/100-.08;a=np.r_[a[:int(u*SR)],a[int(v*SR):]];wk=[z-(v-u) if z>=v-.05 else min(z,u) for z in wk]
                n=int(.012*SR);a[:n]*=np.linspace(0,1,n);a[-2*n:]*=np.linspace(1,0,2*n);tp=e.get('tempo') or (round(float(np.clip(len(a)/SR/(taksiran(i)*1.1+.1),1,1.14)),3) if '/speko/' in p['file'] else 1)
                if tp!=1: tulis(D+'audio/t.wav',a);a=baca(D+'audio/t.wav',af=f'atempo={tp}');os.remove(D+'audio/t.wav');wk=[z/tp for z in wk]
                rm=np.sqrt(np.mean(a[:len(a)//882*882].reshape(-1,882)**2,1));a=np.tanh(a*(.2*e.get('keras',1)/np.percentile(rm,85))*1.1)/1.1*.95;d=len(a)/SR;SU.append((t,a))
                rm=np.array([np.sqrt(np.mean(a[int(j*SR/FPS):int((j+1)*SR/FPS)]**2)+1e-9) for j in range(int(d*FPS))]);mul=[round(float(z),2) for z in np.clip(rm/np.percentile(rm,92),0,1)**.8]
            br=baris_caption(ws);DL.append(dict(i=i,tokoh=e['tokoh'],mulai=round(t,3),lama=round(d,3),baris=[[[ws[z].upper(),round(max(0,wk[z]),3)] for z in range(p,q)] for p,q in br],mulut=mul))
            if len(br)>1: g['baris2']=round(t+wk[br[1][0]]-.04,3)
            tt=t+wk[min(len(ws),tg.get('kata',2))-1]-.05 if tg else None
        else: d=e['aksi'];tt=t+tg.get('detik',d/2) if tg else None
        t+=d+(jeda(i) if e.get('teks') else 0);SG.append(g)
        if e.get('beku'):   # gambar berhenti di akhir adegan, dicoret-coret, lalu lanjut
            q=e['beku'] if isinstance(e['beku'],dict) else {'teks':e['beku']};n=q.get('tokoh') or e.get('tokoh')
            if n not in TK: sys.exit(f'adegan {i+1}: beku butuh nama tokoh yang benar')
            lb=q.get('lama',1.7);BK.append(dict(t=round(t,3),lama=lb,teks=q['teks'],tokoh=n));FX.append((t+.12,'catat',('potong',.75)));t+=lb
        akh=t
        if e.get('pergi'): t+=e.get('lamaPergi',.6)
        if tg: g['selesai']=round(tt,3);SG.append(dict(i=i,bagian=1,mulai=round(tt,3)))
        if e.get('pergi'): SG.append(dict(i=i,bagian='pergi',mulai=round(akh,3)))
        for o,b in ((e,vis),(tg or {},tt)):
            for f in o.get('efek',[]):
                f=[f] if isinstance(f,str) else f
                if f[0] not in DE: sys.exit(f'adegan {i+1}: efek "{f[0]}" tidak ada. Lihat daftarnya: python3 suara.py efek')
                FX.append((b+(f[1] if len(f)>1 else 0),f[0],f[2] if len(f)>2 else 1))
        if e.get('latar'): lat=e['latar'] if isinstance(e['latar'],dict) else {'id':e['latar']}
        if e.get('latar') or 'suasana' in e: wk=lat.get('waktu') or ('malam' if lat['id'] in MALAM_BAWAAN else 'siang');q=SUASANA.get(lat['id']);ss=e['suasana'] if 'suasana' in e else q and q[wk=='malam']
        if AM and AM[-1][0]==ss: AM[-1][2]=t
        else: AM.append([ss,vis if AM else 0,t])
        if oto and e.get('pergi'): FX.append((akh,'langkah'+('' if lat['id'] in LUAR else '-lantai'),('potong',t-akh+.3)))
        if oto:   # bunyi yang mengikuti gambar, kecuali sudah ditulis sendiri di adegan itu
            tulis_={(f if isinstance(f,str) else f[0]) for o in (e,tg or {}) for f in o.get('efek',[])};lantai='' if lat['id'] in LUAR else '-lantai'
            for o,b in ((e,vis),(tg or {},tt)):
                for n,k in (o.get('gerak') or {}).items():
                    lari=k.get('cara')=='lari';nmf=('derap' if lari else 'langkah')+lantai
                    if not {'derap','langkah','derap-lantai','langkah-lantai'}&tulis_: FX.append((b,nmf,('potong',k.get('lama') or t-b)))
                if o.get('pintu')==1 and not {'pintu-buka','derit'}&tulis_: FX.append((b,'pintu-buka',1))
                if o.get('pintu')==0 and i and not {'brak'}&tulis_: FX.append((b+.12,'brak',1))
        if ms and ms not in MUSIK: sys.exit(f'adegan {i+1}: musik "{ms}" tidak ada. Pilihan: {", ".join(sorted(MUSIK))}, false')
        nm=False if e.get('hening') else ms
        if MU and MU[-1][0]==nm: MU[-1][2]=t
        else: MU.append([nm,t0 if MU else 0,t])
    total=round(t+(.35 if AD[-1].get('teks') else 0),2)
    for g,h in zip(SG,SG[1:]): g.setdefault('selesai',h['mulai'])
    SG[-1]['selesai']=total;AM[-1][2]=total;NN=int((total+5)*SR);M=np.zeros((NN,2),np.float32);X=np.zeros((NN,2),np.float32);V=np.zeros(NN)
    def pasang(B,t,a,v=1):
        i=int(t*SR)
        if i<0: a=a[-i:];i=0
        n=min(len(a),len(B)-i)
        if n>0: B[i:i+n]+=a[:n]*v
    def putar(f,p,q,v,masuk,keluar):   # memutar lagu/suasana dari detik p sampai q
        a=muat(f);n=int((q-p)*SR)
        if n<SR//10: return
        b=np.take(a,np.arange(n)%len(a),0).copy();x,y=min(n//2,int(masuk*SR)),min(n//2,int(keluar*SR));b[:x]*=np.linspace(0,1,x)[:,None];b[n-y:]*=np.linspace(1,0,y)[:,None];pasang(M,p,b,v)
    for k,(nm,p,q) in enumerate(MU):
        if not nm: continue
        x=k>0 and MU[k-1][0];y=k<len(MU)-1 and MU[k+1][0];p=max(0,p-.35) if x else p;q=q+.35 if y else q   # musik ke musik saling menyilang; musik ke hening tetap putus tegas
        putar(MUSIK[nm],p,q,.17*EP.get('kerasMusik',1),.7 if x else .03,.7 if y else .05 if k<len(MU)-1 else .5)
    for nm,p,q in AM:
        if nm: putar(ASET+f'suasana/{nm}.mp3',max(0,p-.3),q+.3,.15,.6,.6)
    for t1,f,v in FX:
        a,pk=efek(f,DE)
        if isinstance(v,tuple): a=np.concatenate([a]*(1+int(v[1]*SR/len(a))))[:int(v[1]*SR)].copy();n=min(len(a),2000);a[-n:]*=np.linspace(1,0,n)[:,None];v=1
        pasang(X,t1-pk,a,.8*v*EP.get('kerasEfek',1))
    for t1,a in SU: pasang(V,t1,a)
    en=np.convolve(np.abs(V),np.ones(4000)/4000,'same');dk=np.clip(en*8,0,1)[:,None];M=(M*(1-.5*dk)+X*(1-.22*dk)+(V*.95)[:,None])[:int(total*SR)];y=int(.05*SR);M[-y:]*=np.linspace(1,0,y)[:,None]
    os.makedirs(D+'audio',exist_ok=True);tulis(D+'audio/t.wav',M*.6)
    r=subprocess.run(['ffmpeg','-hide_banner','-i',D+'audio/t.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;L=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]);gn=max(-6,min(24,-14.5-L)) if L>-60 else 0
    subprocess.run(['ffmpeg','-v','error','-y','-i',D+'audio/t.wav','-af',f'volume={gn}dB,alimiter=limit=0.84:level=false,aresample={SR}',D+'audio/campuran.wav'],check=True);os.remove(D+'audio/t.wav')
    json.dump(dict(fps=FPS,total=total,draf=draf,segmen=SG,transisi=TR,beku=BK,dialog=DL),open(D+'jadwal.json','w'));print(f'total {total} dtk'+(' (DRAF, tanpa suara)' if draf else ''))
    for q in DL: print(f"{q['mulai']:7.2f}  {q['tokoh']:<10} "+' / '.join(' '.join(w for w,_ in b) for b in q['baris']))
def catatan_naskah():
    o=[];hd=set();n=sum(len(x.get('efek',[])) for e in AD for x in (e,e.get('tengah') or {}));lama=sum(taksiran(i)+jeda(i) for i in dlg)+sum(e.get('aksi',0) for e in AD)
    if n>max(4,lama/30*4): o.append(f'{n} efek suara untuk {lama:.0f} dtk, kebanyakan')
    for i,e in enumerate(AD):
        baru=set(e.get('hadir') or hd or TK) if e.get('latar') else hd;idl=e['latar'].get('id') if isinstance(e.get('latar'),dict) else e.get('latar')
        if i and e.get('latar') and idl!='dramatis' and hd&baru and not e.get('keterangan') and e.get('transisi') not in('larut','gelap','iris') and not (AD[i-1].get('pergi') and e.get('datang')): o.append(f'adegan {i+1}: pindah ke {idl} terasa mendadak. Beri "pergi" di adegan {i} dan "datang" di sini, atau "keterangan"')
        hd=baru|set([e['muncul']] if isinstance(e.get('muncul'),str) else e.get('muncul') or []);hd-=set([e['hilang']] if isinstance(e.get('hilang'),str) else e.get('hilang') or [])
    return o
def periksa(f):
    f=f or D+'hasil/video.mp4'
    if not os.path.exists(f): sys.exit('Belum ada hasil/video.mp4')
    J=json.load(open(D+'jadwal.json'));M=[];ok=[];sh=lambda *a:subprocess.run(a,capture_output=True,text=True)
    p=json.loads(sh('ffprobe','-v','error','-show_streams','-show_format','-of','json',f).stdout);v=next((s for s in p['streams'] if s['codec_type']=='video'),{});a=next((s for s in p['streams'] if s['codec_type']=='audio'),None);du=float(p['format']['duration'])
    if (v.get('width'),v.get('height'))!=(1080,1920): M.append(f"ukuran {v.get('width')}x{v.get('height')}, seharusnya 1080x1920")
    if abs(du-J['total'])>.3: M.append(f"durasi {du:.1f} dtk, jadwal {J['total']:.1f} dtk")
    if EP.get('durasi') and abs(du-EP['durasi'])>EP['durasi']*.15: M.append(f"durasi {du:.0f} dtk, permintaan {EP['durasi']} dtk")
    if J.get('draf'): M.append('video ini dari DRAF tanpa suara')
    if not a: M.append('tidak ada suara')
    ok.append(f"{v.get('width')}x{v.get('height')}, {du:.1f} dtk, {os.path.getsize(f)/1e6:.0f} MB")
    r=sh('ffmpeg','-hide_banner','-i',f,'-vf','scale=270:-1,blackdetect=d=0.15:pix_th=0.04,freezedetect=n=-58dB:d=1.3','-af','ebur128=peak=true,silencedetect=n=-48dB:d=1.6','-f','null','-').stderr
    L=float((re.findall(r'I:\s+(-?[\d.]+) LUFS',r) or [-99])[-1]);pk=float((re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r) or [0])[-1]);ok.append(f'volume {L:.1f} LUFS, puncak {pk:.1f} dB')
    if not -17<=L<=-12.5: M.append(f'volume keseluruhan {L:.1f} LUFS, idealnya sekitar -14,5')
    if pk>-.3: M.append('suara pecah (puncak terlalu tinggi)')
    bk=J.get('beku',[]);aman=lambda t:any(q['t']-.3<=t<=q['t']+q['lama'] for q in bk) or any(abs(t-q['t'])<=q['lama'] for q in J.get('transisi',[]))
    for t in re.findall(r'black_start:([\d.]+)',r):
        if not aman(float(t)): M.append(f'layar hitam di {float(t):.1f} dtk')
    for t in re.findall(r'freeze_start: ([\d.]+)',r):
        if not aman(float(t)): M.append(f'gambar diam/macet mulai {float(t):.1f} dtk')
    for t in re.findall(r'silence_start: ([\d.]+)',r):
        sg=[g['i'] for g in J['segmen'] if g['mulai']<=float(t)+.4];sengaja=sg and (AD[sg[-1]].get('hening') or AD[sg[-1]].get('musik') is False)
        (ok if sengaja else M).append(f'sunyi mulai {float(t):.1f} dtk'+(' (memang diatur hening)' if sengaja else ''))
    R=pengenal()
    if R and a and not J.get('draf'):
        H,eks=cocokkan(dlg,dengar(R,f));jl=[x for x in H if x['cocok']<.6]
        for x in jl: M.append(f"dialog adegan {x['i']+1} kurang jelas di video akhir: \"{AD[x['i']]['teks']}\" terdengar \"{x['terdengar']}\"")
        for x in H:
            q=next(d for d in J['dialog'] if d['i']==x['i'])
            gs=[w-q['mulai']-t for w,(_,t) in zip(x['kata'],[k for b in q['baris'] for k in b]) if w is not None];gs=float(np.median(gs)) if gs else 0   # median semua kata, supaya satu huruf yang salah dengar tidak dihitung meleset
            if x['cocok']>=.6 and abs(gs)>.45: M.append(f"dialog adegan {x['i']+1} meleset {gs:+.1f} dtk dari gambarnya")
        ok.append(f'{len(H)-len(jl)} dari {len(H)} dialog terdengar jelas di atas musik')
    else: ok.append('isi dialog tidak bisa dicek di sini')
    t=sh('node',D+'render.cjs','--tata');T=json.load(open(D+'hasil/tata.json')) if t.returncode==0 else None
    if T:
        k={}
        for m in T['masalah']: k.setdefault(m['s'],[]).append(m)
        M+=[f"{s} (adegan {', '.join(str(x) for x in sorted({m['no'] for m in l}))}; pertama di {l[0]['t']} dtk)" for s,l in k.items()];ok.append(f"{T['shot']} shot diperiksa tata letaknya")
    else: M.append('tata letak tidak bisa diperiksa: '+t.stderr[-200:])
    M+=catatan_naskah();tt=[]
    for g in J['segmen']: tt+=[g['mulai']+(g['selesai']-g['mulai'])*k for k in ((.5,) if g['selesai']-g['mulai']<1.6 else (.25,.75))]
    for q in J.get('transisi',[]): tt+=[q['t']-q['lama']*.3,q['t'],q['t']+q['lama']*.3]
    tt=sorted(min(du-.05,x) for x in tt)+[du-.1];fr=sorted({int(x*FPS) for x in tt});[os.remove(x) for x in glob.glob(D+'hasil/periksa-*.jpg')]
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vf',"select='"+'+'.join(f'eq(n,{x})' for x in fr)+"',scale=250:-1,tile=8x3:padding=5",'-fps_mode','vfr',D+'hasil/periksa-%d.jpg'],check=True)
    print('BERES:');[print('  -',x) for x in ok];print('PERLU DILIHAT:' if M else 'Tidak ada masalah yang terdeteksi otomatis.');[print('  -',x) for x in M];print('Lihat sendiri:',' '.join(sorted(os.path.relpath(x,D) for x in glob.glob(D+'hasil/periksa-*.jpg'))))
def taksir():
    t=sum(taksiran(i)+jeda(i) for i in dlg)+sum(e.get('aksi',0)+(e.get('lamaPergi',.6) if e.get('pergi') else 0)+(1.7 if e.get('beku') else 0)+(1.4 if e.get('keterangan') else 1.4 if e.get('datang') else .9 if e.get('latar') else 0) for e in AD[1:])+AD[0].get('aksi',0)+.6;print(f'perkiraan {t:.0f} dtk'+(f" (target {EP['durasi']} dtk)" if EP.get('durasi') else '')+f', {len(dlg)} kalimat')
    for k in TK:
        l=[i for i in dlg if AD[i]['tokoh']==k]
        if l: print(f'  {k}: {len(l)} kalimat, {sum(len(kata(i)) for i in l)} kata')
    for x in catatan_naskah(): print('  '+x)
    for i in dlg:
        if re.search(r'\d',AD[i]['teks']): print(f'  adegan {i+1}: tulis angka dengan huruf supaya TTS dan pengecek tidak salah: "{AD[i]["teks"]}"')
        if len(kata(i))>12: print(f'  adegan {i+1}: {len(kata(i))} kata, sebaiknya dipecah')
# ---------- Speko AI ----------
SPEKO=os.environ.get('SPEKO_URL','https://api.speko.dev')
import threading
_ciri={};_kunci=threading.Lock()
def ciri(f):   # sidik suara, untuk memastikan warga terdengar seperti orang yang sama di setiap episode
    with _kunci:
        if 'X' not in _ciri:
            try:
                import sherpa_onnx;_ciri['X']=sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=MODEL+'/ciri-suara.onnx',num_threads=2)) if os.path.exists(MODEL+'/ciri-suara.onnx') else None
            except Exception: _ciri['X']=None
        X=_ciri['X']
        if not X: return None
        a=baca(f,16000).astype(np.float32);s=X.create_stream();s.accept_waveform(16000,a);s.input_finished()
        if not X.is_ready(s): return None
        v=np.array(X.compute(s));return v/np.linalg.norm(v)
def patokan(w):   # sampel yang sudah disetujui
    f=(ASET or '')+f'warga/{w}.mp3'
    if w and w not in _ciri: _ciri[w]=ciri(f) if ASET and os.path.exists(f) else None
    return _ciri.get(w)
def mirip(f,w):
    r=patokan(w);v=ciri(f) if r is not None else None
    return None if v is None else float(r@v)
def geser_nada(f,n):   # n = setengah nada; suara anak kecil +3, kakek -1
    if not n: return
    k=2**(n/12);t=f+'.n.wav'
    if subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',f'rubberband=pitch={k}:formant=shifted',t],capture_output=True).returncode: subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',f'aresample=48000,asetrate={int(48000*k)},aresample=48000,atempo={1/k:.4f}',t],check=True)
    os.replace(t,f)
def ke_wav(b,ct,f):
    m=re.search(r'rate=(\d+)',ct);tm=f+'.b';open(tm,'wb').write(b);raw=['-f','s16le','-ar',m.group(1) if m else '24000','-ac','1'] if 'pcm' in ct or 'l16' in ct.lower() else [];subprocess.run(['ffmpeg','-v','error','-y',*raw,'-i',tm,'-f','wav',f],check=True);os.remove(tm)
def sampel(siapa):   # contoh suara tiap warga -> suara/sampel/<id>.mp3
    import time;from concurrent.futures import ThreadPoolExecutor
    R=pengenal();os.makedirs(D+'suara/sampel',exist_ok=True)
    def satu(n):
        w=WG[n];v=w['suara'];baik=(-1,None)
        for c in range(6):
            kode,b,ct,er=speko('/v1/synthesize',dict(text=w['sampel'],intent=dict(language='id'),voice=v['voice'],model=v['model'],instructions=v['gaya']+' Tempo ngobrol wajar, tanpa jeda panjang.',constraints=dict(allowedProviders=dict(tts=[v['penyedia']]))))
            if kode!='200': time.sleep(2);continue
            f=f'{D}suara/sampel/{n}.{c}.wav';ke_wav(b,ct,f);geser_nada(f,v.get('nada'));e=huruf(w['sampel']);h=[(x,0) for x,_ in dengar(R,f) if x.isalpha()] if R else [];sk=min(.97,sum(x is not None for x in sejajar(e,h))/len(e)) if R else 1;m=mirip(f,n);sk+=.6*min(m,.85) if m is not None else 0
            if sk>baik[0]:
                if baik[1]: os.remove(baik[1])
                baik=(sk,f)
            else: os.remove(f)
            if (sk>=.93 if m is None else c>=3): break
        if not baik[1]: return n,None
        subprocess.run(['ffmpeg','-v','error','-y','-i',baik[1],'-af','silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-16:TP=-1.5','-ar','44100','-c:a','libmp3lame','-q:a','3',f'{D}suara/sampel/{n}.mp3'],check=True);m=mirip(baik[1],n);os.remove(baik[1]);return n,'beres' if m is None else f'kemiripan dengan patokan {m:.2f}'
    with ThreadPoolExecutor(4) as p:
        for n,s in p.map(satu,siapa or list(WG)): print(f'{n}: '+(f'{s}, suara/sampel/{n}.mp3' if s else 'GAGAL'))
def speko(jalur,isi=None):
    # Key dari SPEKO_API_KEY, atau disisipkan jaringan cloud. Dikirim lewat stdin curl supaya tidak muncul di daftar proses, dan tidak pernah ditulis ke berkas.
    k=os.environ.get('SPEKO_API_KEY','').strip();cfg=f'url = "{SPEKO}{jalur}"\n'+(f'header = "Authorization: Bearer {k}"\n' if k else '')
    os.makedirs(D+'suara/speko',exist_ok=True);u=f'{D}suara/speko/.{os.getpid()}-{np.random.randint(1e9)}'
    try:
        if isi is not None: open(u+'.q','w').write(json.dumps(isi));cfg+=f'header = "Content-Type: application/json"\ndata-binary = "@{u}.q"\n'
        r=subprocess.run(['curl','-sS','-m','90','-D',u+'.h','-o',u+'.b','-w','%{http_code}','-K','-'],input=cfg.encode(),capture_output=True);kode=r.stdout.decode()[-3:];b=open(u+'.b','rb').read() if os.path.exists(u+'.b') else b'';h=open(u+'.h',errors='ignore').read() if os.path.exists(u+'.h') else ''
        return kode,b,(re.findall(r'(?im)^content-type:\s*(.+?)\s*$',h) or [''])[-1],r.stderr.decode()[-200:]
    finally:
        for x in '.q','.h','.b':
            if os.path.exists(u+x): os.remove(u+x)
RASA=dict(senang='ceria',tertawa='sambil menahan tawa',kaget='kaget sekali, spontan',bingung='bingung, heran',marah='kesal dan membentak',sedih='sedih, suara melemah',malas='malas dan datar',licik='licik, sok meyakinkan',malu='malu-malu',panik='panik, terburu-buru',pingsan='lemas')
def buat(nomor):
    import hashlib,time;from concurrent.futures import ThreadPoolExecutor
    kode,b,_,er=speko('/v1/credits/balance')
    if kode in('401','403') or kode=='000': sys.exit(f'Speko belum bisa dipakai (kode {kode}). {er.strip()} Key belum ada, salah, atau alamat api.speko.dev belum diizinkan jaringan.')
    saldo=json.loads(b).get('balanceUsd') if kode=='200' else None;print('saldo Speko:',saldo,'USD');R=pengenal();eks={};tugas=[]
    for i,e in enumerate(AD):
        x=e.get('ekspresi');eks.update({e['tokoh']:x} if isinstance(x,str) else x or {})
        if not e.get('teks') or (nomor and i+1 not in nomor): continue
        v=TK[e['tokoh']].get('suara',{})
        if not v.get('voice'): sys.exit(f"tokoh {e['tokoh']} belum punya suara.voice")
        if v.get('sumber')=='rekaman': continue   # tokoh yang suaranya dikirim pengguna
        gy=(v.get('gaya','')+' Untuk kalimat ini: '+(e.get('gaya') or RASA.get(eks.get(e['tokoh'],''),'santai'))+'. Tempo ngobrol cepat seperti bercanda dengan teman, kata-kata nyambung tanpa jeda.').strip()
        q=dict(text=e.get('tts',e['teks']),intent=dict(language=EP.get('bahasa','id')),voice=v['voice'],model=v.get('model','gemini-3.8-flash-tts'),instructions=gy,constraints=dict(allowedProviders=dict(tts=[v.get('penyedia','google')])));kc=hashlib.sha1((json.dumps(q,sort_keys=True)+(f"n{v['nada']}" if v.get('nada') else '')).encode()).hexdigest()[:12];tugas.append((i,q,f'{D}suara/speko/{i+1:02d}-{kc}.wav'))
    def satu(t):
        i,q,f=t;v=TK[AD[i]['tokoh']]['suara']
        if os.path.exists(f) and not nomor: return i,f,None,0
        baik=(-9,None);n=0;gal=''
        for _ in range(8):
            kode,b,ct,er=speko('/v1/synthesize',q)
            if kode!='200':
                gal=f'kode {kode} '+(b[:160].decode(errors='ignore') if b[:1]==b'{' else er)
                if kode in('400','401','402','403','422'): break
                time.sleep(2);continue
            n+=1;tm=f[:-4]+f'.{n}.tmp';ke_wav(b,ct,tm+'.wav');geser_nada(tm+'.wav',TK[AD[i]['tokoh']]['suara'].get('nada'))
            if R: h,x=cocokkan([i],dengar(R,tm+'.wav'));sk=h[0]['cocok']-.1*len(x)
            else: sk=1
            z=baca(tm+'.wav');en=energi(z);pj=float(np.sum(en>.06*np.percentile(en,95)))/100   # lama bersuara, tanpa hening
            sk-=min(.5,max(0,pj/(taksiran(i)*1.2+.2)-1)*.6)   # ucapan melar kalah dari yang luwes
            m=mirip(tm+'.wav',v.get('warga'));cukup=m is None or m>=(.5 if pj>=1.1 else .44);nl=sk if m is None else min(sk,.92)+.9*min(m,.66)   # benar ucapannya dan tetap terdengar seperti dirinya
            if nl>baik[0]:
                if baik[1]: os.remove(baik[1])
                baik=(nl,tm+'.wav')
            else: os.remove(tm+'.wav')
            if (sk>=.8 and cukup) or n>=(3 if m is None else 5): break
        if not baik[1]: return i,None,gal,n
        for l in glob.glob(f'{D}suara/speko/{i+1:02d}-*.wav'):
            if l!=baik[1]: os.remove(l)
        os.replace(baik[1],f);return i,f,None,n
    with ThreadPoolExecutor(4) as p: H=list(p.map(satu,tugas))
    gagal=[(i,g) for i,f,g,_ in H if not f]
    for i,g in gagal: print(f'GAGAL adegan {i+1}: {g}')
    print('dibuat',sum(n for *_,n in H),'kali untuk',len(H),'kalimat')
    if any(f for _,f,_,_ in H): cek([f"{AD[i]['tokoh']}#{i+1}={f}" for i,f,_,_ in H if f])
    MM=[(mirip(f,TK[AD[i]['tokoh']]['suara'].get('warga')),i) for i,f,_,_ in H if f];MM=[x for x in MM if x[0] is not None]
    if MM:
        lm=[f"{i+1} ({m:.2f})" for m,i in sorted(MM) if m<.4];print(f'kemiripan suara warga dengan patokannya: rata-rata {np.mean([m for m,_ in MM]):.2f}'+(f"; paling jauh: adegan {', '.join(lm)}" if lm else ', semua konsisten'))
    k,b,*_=speko('/v1/credits/balance')
    if k=='200' and saldo is not None: s2=json.loads(b).get('balanceUsd');print(f'terpakai {saldo-s2:.3f} USD, sisa {s2:.2f} USD')
def suara_speko():
    k,b,_,er=speko('/v1/voices')
    if k!='200': sys.exit(f'gagal, kode {k} {er}')
    for v in json.loads(b)['voices']:
        if v['vendor'] in('google','minimax','azure','openai','xai','alibaba'): print(v['vendor'],v['id'],'-',v['name'])
def daftar():
    d=daftar_efek();k={}
    for n,x in d.items(): k.setdefault(x['kelompok'],[]).append(f"{n} ({x['untuk']})")
    for a,b in k.items(): print(f'{a}: '+', '.join(b))
    print('musik: '+', '.join(sorted(os.path.splitext(os.path.basename(f))[0] for f in glob.glob(ASET+'musik/*.mp3')+glob.glob(D+'musik-saya/*.*'))));print('suasana: '+', '.join(sorted(os.path.basename(f)[:-4] for f in glob.glob(ASET+'suasana/*.mp3'))))
def naskah():
    for k,c in TK.items():
        l=[i for i in dlg if AD[i]['tokoh']==k]
        if not l: continue
        s=c.get('suara',{});print(f"### {k} ({len(l)} kalimat)\nSuara: {s.get('voice','(pilih)')}\nGaya: {s.get('gaya','(isi)')}\n```\n"+'\n\n'.join(AD[i].get('tts',AD[i]['teks']) for i in l)+'\n```\n')
if __name__=='__main__':
    import signal
    if hasattr(signal,'SIGPIPE'): signal.signal(signal.SIGPIPE,signal.SIG_DFL)
    a=sys.argv[1:] or ['']
    if a[0]=='taksir': taksir()
    elif a[0]=='naskah': naskah()
    elif a[0]=='efek': daftar()
    elif a[0]=='buat': buat({int(x) for x in a[1:]})
    elif a[0]=='suara': suara_speko()
    elif a[0]=='sampel': sampel(a[1:])
    elif a[0]=='periksa': periksa(a[1] if len(a)>1 else None)
    elif a[0]=='cek' and len(a)>1: cek(a[1:])
    elif a[0]=='susun': susun('--draf' in a)
    else: print(__doc__)
