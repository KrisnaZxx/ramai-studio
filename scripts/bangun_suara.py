#!/usr/bin/env python3
"""Merakit assets/suara/ dari sumber bebas lisensi. Hanya perlu dijalankan bila ingin mengubah pustaka suara.
  python3 scripts/bangun_suara.py FOLDER_SUMBER
FOLDER_SUMBER berisi: sfxkit/ (isi paket npm @fastmotion/sfx), kenney/ (kenney_rpgaudio, kenney_impactsounds, ...), amb/ (birds, coffee-shop, summer-night, wind .ogg). Butuh ffmpeg, fluidsynth, FluidR3_GM.sf2."""
import sys,os,glob,json,struct,subprocess,numpy as np
SRC=os.path.abspath(sys.argv[1]);OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/suara');SR=44100;SF=os.environ.get('SF2','/usr/share/sounds/sf2/FluidR3_GM.sf2')
for d in ('efek','musik','suasana'): os.makedirs(f'{OUT}/{d}',exist_ok=True)
def baca(f,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ar',str(SR),'-ac','2','-f','f32le','-'],check=True,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def simpan(f,a,q='4',mono=False): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-ac','1' if mono else '2','-c:a','libmp3lame','-q:a',q,'-map_metadata','-1',f],input=np.clip(a,-1,1).astype(np.float32).tobytes(),check=True)
def rms(a,w=2205): m=np.mean(a,1);n=max(1,len(m)//w);return np.sqrt(np.array([np.mean(m[i*w:(i+1)*w]**2) for i in range(n)])+1e-12)
def rapikan(a,db):  # potong hening depan/belakang, samakan keras, fade kecil
    m=np.abs(a).max(1);k=np.where(m>m.max()*.012)[0];a=a[max(0,k[0]-60):k[-1]+900];a=a*(10**(db/20)/rms(a).max());p=np.abs(a).max();a=a*min(1,.95/p);n=min(400,len(a)//4);a[-n:]*=np.linspace(1,0,n)[:,None];return a
def tumpuk(*l):
    o=np.zeros((max(int(t*SR)+len(a) for t,a in l),2),np.float32)
    for t,a in l: i=int(t*SR);o[i:i+len(a)]+=a
    return o
# ---------- MIDI kecil ----------
def midi(tr,bpm,prog,f,bend=None):  # tr: {kanal:[(ketuk,nada,lama,keras)]}
    ev=[]
    for c,p in prog.items(): ev.append((0,0,bytes([0xC0|c,p])))
    for c in tr: ev+= [(0,0,bytes([0xB0|c,101,0])),(0,0,bytes([0xB0|c,100,0])),(0,0,bytes([0xB0|c,6,12]))]
    for c,N in tr.items():
        for b,n,d,v in N: ev+=[(int(b*480),2,bytes([0x90|c,n,max(1,min(127,int(v)))])),(int((b+d)*480),1,bytes([0x80|c,n,0]))]
    for c,b,s in bend or []: x=int(8192+max(-1,min(1,s/12))*8191);ev.append((int(b*480),1,bytes([0xE0|c,x&127,x>>7])))
    ev.sort(key=lambda e:(e[0],e[1]));vl=lambda n:bytes([0x80|(n>>s)&127 for s in (21,14,7) if n>>s]+[n&127]);q=b'\0\xff\x51\x03'+int(6e7/bpm).to_bytes(3,'big');t=0
    for w,_,m in ev: q+=vl(w-t)+m;t=w
    q+=b'\0\xff\x2f\0';open(f,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,480)+b'MTrk'+struct.pack('>I',len(q))+q)
def main(tr,bpm,prog,bend=None,gema=.35,gain=.7):
    midi(tr,bpm,prog,'/tmp/_m.mid',bend);subprocess.run(['fluidsynth','-ni','-q','-g',str(gain),'-r',str(SR),'-R','1','-C','0','-o','synth.reverb.room-size=.45','-o',f'synth.reverb.level={gema}','-F','/tmp/_m.wav',SF,'/tmp/_m.mid'],check=True,capture_output=True);return baca('/tmp/_m.wav')
D=9;K=lambda f:f'{SRC}/kenney/{f}.ogg';Z=lambda f:glob.glob(f'{SRC}/sfxkit/sounds/*/{f}.flac')[0];imp=lambda n,q=range(4):[K(f'kenney_impactsounds/Audio/{n}_{i:03d}') for i in q];rpg=lambda *n:[K('kenney_rpgaudio/Audio/'+x) for x in n]
r=np.random.default_rng(5);h=lambda v:v+r.integers(-7,8)
# ---------- stinger komedi dari alat musik ----------
def geser(c,b0,b1,s0,s1,n=24): return [(c,b0+(b1-b0)*i/n,s0+(s1-s0)*i/n) for i in range(n+1)]
wob=[(0,3+i*.06,-1.2*(i/36)+.45*np.sin(i*1.5)) for i in range(37)]
ST={
 'gagal':('komedi','terompet sedih: gagal, sial',[main({0:[(0,58,.85,100),(1,57,.85,96),(2,56,.85,94),(3,55,2.4,108)],1:[(0,46,.8,70),(1,45,.8,66),(2,44,.8,64),(3,43,2.4,80)]},138,{0:57,1:58},wob+[(1,b,s) for _,b,s in wob])],-17),
 'badumtss':('komedi','ba-dum-tss setelah lelucon receh',[main({D:[(0,38,.2,112),(.02,41,.2,70),(.5,45,.2,115),(1.25,49,2,118),(1.25,36,.3,120)]},150,{},gema=.2)],-17),
 'kaget':('drama','jreng jreng JRENG: plot twist',[main({0:[(0,48,.5,105),(1,48,.5,105),(2,54,3.4,124),(2,57,3.4,120),(2,63,3.4,118)],1:[(0,36,.5,110),(1,36,.5,110),(2,42,3.4,124)],2:[(0,36,.5,110),(1,36,.5,110),(2,42,3,124)],3:[(2,54,3.4,110),(2,60,3.4,110),(2,63,3.4,110)]},150,{0:61,1:58,2:47,3:44},gema=.55)],-15),
 'tada':('komedi','ta-daa: pamer, berhasil',[main({0:[(0,67,.28,105),(0,60,.28,100),(.5,72,2,118),(.5,67,2,110),(.5,64,2,110),(.5,60,2,108)],D:[(.5,49,2,95),(.5,36,.3,100)]},140,{0:61},gema=.4)],-16),
 'licik':('komedi','jinjit licik: rencana busuk',[main({0:[(0,57,.3,96),(.5,60,.3,88),(1,59,.3,96),(1.5,56,.3,88),(2,57,.3,105),(2,45,.3,100)],1:[(2.5,45,.35,90),(3,44,.35,86),(3.5,45,.7,98)]},150,{0:45,1:70})],-19),
 'melas':('komedi','biola mendayu: pura-pura sedih',[main({0:[(0,76,.9,92),(1,74,.45,86),(1.5,72,.45,86),(2,71,.9,90),(3,69,2.2,100)],1:[(0,57,5,55),(0,60,5,52),(0,64,5,52)]},88,{0:40,1:48},gema=.6)],-20),
 'surga':('komedi','cahaya surga: terharu, makanan enak',[main({0:[(.4,60,3,85),(.4,64,3,85),(.4,67,3,85),(.4,72,3,92)],1:[(i*.11,48+[0,4,7,12,16,19,24,28,31,36][i],1,80) for i in range(10)]},100,{0:52,1:46},gema=.8)],-20),
 'jatuh':('komedi','peluit turun: jatuh, apes',[main({0:[(0,84,2,100)]},100,{0:78},geser(0,0,1.9,8,-12))],-20),
 'naik':('komedi','peluit naik: melompat, kaget kecil',[main({0:[(0,78,1.2,100)]},120,{0:78},geser(0,0,1.1,-10,10))],-20),
 'kretek':('komedi','bunyi derik: diam garing, mikir',[main({D:[(0,58,1.5,120)]},100,{},gema=.25)],-18),
 'kentongan':('lokal','kentongan ronda',[main({D:[(b,n,.3,h(108)) for b,n in ((0,77),(.5,77),(1,76),(1.25,76),(1.5,77),(2,76),(2.5,77))]},132,{},gema=.35)],-18),
 'gong':('lokal','gong: resmi dibuka, tersadar',[main({0:[(0,36,6,120),(0,43,6,70)],1:[(0,31,2,100)],D:[(0,52,5,34)]},80,{0:14,1:116},gema=.8)],-17),
 'kendang':('lokal','kendang tak-dung: pembuka, goyang',[main({D:[(b,n,.2,h(v)) for b,n,v in ((0,62,105),(.5,62,85),(.75,63,100),(1.25,64,112),(1.75,62,90),(2,62,108),(2.25,63,96),(2.5,64,120))]},126,{},gema=.25)],-17),
}
# ---------- efek rekaman: nama:(kelompok, kegunaan, [sumber...], keras dB) ----------
EF={
 'wus':('pindah','gerak atau potongan cepat',[Z('whoosh-fast-soft'),Z('whoosh-fast-medium'),Z('swish-medium'),Z('swish-soft')],-21),'wus-besar':('pindah','pindah adegan, orang melesat',[Z('whoosh-medium-hard'),Z('whoosh-fast-hard'),Z('whoosh-medium-medium')],-18),'wus-pelan':('pindah','pindah lokasi dengan halus',[Z('whoosh-slow-soft'),Z('whoosh-medium-soft')],-24),'srek':('pindah','geser, sodorkan sesuatu',[Z('swipe-fast-firm'),Z('swipe-fast-soft'),Z('swipe-medium-soft')],-22),'sedot':('pindah','tarikan sebelum kejutan',[Z('reverse-whoosh-short-strong'),Z('reverse-whoosh-medium-soft')],-20),
 'pop':('muncul','barang atau orang muncul',[Z('pop-medium-in'),Z('pop-small-in'),Z('pop-medium-bubble'),Z('pop-large-in')],-19),'plop':('muncul','menghilang, lepas',[Z('pop-medium-out'),Z('pop-small-out')],-20),'puf':('muncul','hilang jadi asap, ganti baju',[Z('appear-poof'),Z('appear-materialise')],-19),'cling':('muncul','berkilau, ide bagus',[Z('shimmer-short-sparkle'),Z('shimmer-short-bright')],-22),'ding':('muncul','ide, jawaban benar',[Z('tone-ding-high'),Z('tone-ding-mid')],-21),
 'boing':('komedi','memantul, kena kepala',[Z('move-spring'),Z('move-bounce')],-18),'salah':('komedi','jawaban salah, ditolak',[Z('notification-failure-wobble'),Z('notification-failure-deflate')],-19),'kempes':('komedi','semangat hilang',[Z('transform-deflate')],-20),
 'dum':('drama','tersadar, berat',[Z('boom-hit-medium'),Z('boom-hit-strong')],-15),'dentum':('drama','momen paling besar',[Z('cinematic-slam-big'),Z('cinematic-drum-big')],-14),'petir':('drama','kabar buruk',[Z('cinematic-thunder-big')],-16),'menegang':('drama','menuju kejutan, 2 detik',[Z('riser-2s-soft')],-22),
 'tik':('waktu','detik canggung',[Z('time-clock')],-25),'jam-cepat':('waktu','dikejar waktu',[Z('time-clock-fast')],-23),'alarm':('waktu','bangun kesiangan',[Z('time-alarm')],-19),
 'koin':('uang','receh, bayar pas',[Z('money-coin-drop')]+rpg('handleCoins','handleCoins2'),-20),'koin-tumpah':('uang','banyak uang receh',[Z('money-coins-pour')],-19),'kasir':('uang','cha-ching: bayar, untung',[Z('money-register')],-18),'uang-kertas':('uang','menghitung lembaran',[Z('money-notes')],-20),
 'notif':('hp','pesan masuk',[Z('notification-message-in-soft'),Z('notification-message-in-clear')],-20),'kirim':('hp','pesan terkirim',[Z('notification-message-out-soft'),Z('notification-message-out-clear')],-21),'getar':('hp','HP bergetar di meja',[Z('phone-vibrate-table')],-20),'dering':('hp','telepon masuk',[Z('phone-ring-modern')],-19),'telepon-jadul':('hp','telepon rumah',[Z('phone-ring-classic')],-20),'ketik':('hp','mengetik cepat',[Z('keyboard-typing-quick-short')],-23),'klik':('hp','menekan tombol',[Z('click-tap-medium'),Z('click-button-medium')],-23),'jepret':('hp','foto',[Z('mechanical-shutter-light'),Z('mechanical-shutter-heavy')],-19),
 'pintu-buka':('benda','pintu dibuka',rpg('doorOpen_1','doorOpen_2'),-19),'derit':('benda','pintu tua, mengendap',rpg('creak1','creak2','creak3'),-21),'kunci':('benda','mengunci, gerendel',[Z('mechanical-lock-heavy'),Z('mechanical-latch-heavy')],-19),'buku':('benda','buku dibanting ke meja',rpg('bookPlace1','bookPlace2','bookPlace3'),-17),'kertas':('benda','membalik halaman',rpg('bookFlip1','bookFlip2','bookFlip3'),-20),'catat':('benda','menulis bon',[Z('writing-pen-write'),Z('writing-pencil-write')],-22),'piring':('benda','piring ditaruh',imp('impactPlate_light'),-21),'gelas':('benda','gelas, es batu',imp('impactGlass_light'),-22),'pecah':('benda','kaca pecah',imp('impactGlass_heavy',range(3)),-17),'panci':('benda','panci, dapur',rpg('metalPot1','metalPot2','metalPot3'),-19),'bel':('benda','bel rumah',[Z('props-doorbell')],-19),'bel-toko':('benda','masuk toko atau warteg',[Z('props-shop-bell')],-22),'ritsleting':('benda','tas, jaket',[Z('props-zip')],-21),'kardus':('benda','paket dibuka',[Z('props-box-open')],-20),'tetes':('benda','keran bocor, sepi',[Z('props-drip')],-22),'cebur':('benda','jatuh ke air',[Z('props-splash')],-18),
 'kain':('badan','ganti baju, gerak cepat',rpg('cloth1','cloth2','cloth3','cloth4'),-22),'tabok':('badan','pukul atau tabok lucu',imp('impactPunch_medium'),-16),'gedebuk':('badan','jatuh ke lantai',imp('impactSoft_heavy'),-15),'tepuk-tangan':('badan','sedikit penonton',[Z('celebration-applause-small')],-21),'sorak':('badan','penonton ramai',[Z('celebration-applause-big')],-20),
 'petasan':('pesta','kembang api',[Z('celebration-fireworks')],-19),'konfeti':('pesta','kejutan ulang tahun',[Z('celebration-popper'),Z('celebration-confetti')],-18),
}
sync={os.path.basename(s['file'])[:-5]:s.get('sync',{}).get('at') for s in json.load(open(f'{SRC}/sfxkit/sounds.json'))['sounds']};MAKS={'tik':1.35,'jam-cepat':1.6,'alarm':1.8,'getar':1.4,'dering':2.2,'telepon-jadul':2.2,'tepuk-tangan':3,'sorak':3.5,'petasan':3,'koin-tumpah':2,'uang-kertas':1.4,'catat':1.4,'ketik':1.4};DAF={}
def tambah(n,kel,ket,L,db,puncak=None):
    fs=[]
    for i,a in enumerate(L):
        a=rapikan(a[:int(MAKS[n]*SR)] if n in MAKS else a,db);f=f"{n}{'-'+str(i+1) if len(L)>1 else ''}.mp3";e=rms(a,220);pk=round(min(.3,int(np.argmax(e>.7*e.max()))*220/SR),3) if puncak else 0;simpan(f'{OUT}/efek/{f}',a,'5');fs.append([f,pk])
    DAF[n]=dict(kelompok=kel,untuk=ket,file=fs)
for n,(kel,ket,L,db) in ST.items(): tambah(n,kel,ket,L,db)
for n,(kel,ket,L,db) in EF.items(): tambah(n,kel,ket,[baca(f) for f in L],db,kel=='pindah')
# gabungan
pt=[baca(f) for f in rpg('doorClose_1','doorClose_2','doorClose_3')];ky=[baca(f) for f in imp('impactWood_heavy',range(3))];tambah('brak','benda','pintu dibanting',[tumpuk((0,rapikan(a,-14)),(.015,rapikan(b,-17))) for a,b in zip(pt,ky)],-13,True)
kt=baca(K('kenney_impactsounds/Audio/impactWood_medium_001'));tambah('ketuk','benda','mengetuk pintu',[tumpuk(*[(t,rapikan(kt,-16)) for t in (0,.17,.36)])],-17)
lk=[rapikan(baca(f),-18) for f in imp('footstep_concrete',range(5))];lt=[rapikan(baca(f),-18) for f in imp('footstep_wood',range(5))]
for n,j,st,ket in (('derap',.1745,9,'lari'),('langkah',.314,5,'jalan')):
    for s,(nm,l) in enumerate((('',lk),('-lantai',lt))): tambah(n+nm,'badan',ket+(' di lantai kayu atau ubin' if s else ' di luar ruangan'),[tumpuk(*[(i*j+r.uniform(-.008,.008) if i else 0,l[(i*2+v)%5]*r.uniform(.75,1)) for i in range(st)]) for v in (0,1)],-19 if n=='derap' else -23)
b8=rapikan(baca(Z('bass-808-short')),-14)[:int(.35*SR)].copy();b8[-6000:]*=np.linspace(1,0,6000)[:,None];tambah('deg-degan','drama','jantung berdebar',[tumpuk(*[(t,b8*v) for t,v in ((0,1),(.24,.7),(.95,1),(1.19,.7))])],-16)
kr=baca(Z('foley-paper-touch'),'highpass=f=900');kr2=baca(Z('foley-paper-touch'),'asetrate=52000,aresample=44100,highpass=f=1000');tambah('kunyah','badan','makan kerupuk atau gorengan',[tumpuk(*[(t,rapikan(a[:int(.16*SR)],-20)) for t,a in ((0,kr),(.27,kr2),(.53,kr),(.8,kr2))])],-21)
sn=baca(f'{SRC}/amb/summer-night.ogg');tambah('jangkrik','komedi','hening garing',[sn[int(2*SR):int(3.7*SR)]],-24)
# ---------- suasana: putaran 24 detik dengan sambungan halus ----------
for n,f,m in (('burung','birds',30),('rame','coffee-shop',4),('jangkrik','summer-night',4),('angin','wind',5)):
    a=baca(f'{SRC}/amb/{f}.ogg');L=min(24*SR,len(a)-(m+2)*SR);x=int(1.5*SR);s=a[m*SR:m*SR+L+x].copy();w=np.linspace(0,1,x)[:,None];s[:x]=s[:x]*np.sqrt(w)+s[L:L+x]*np.sqrt(1-w);s=s[:L];s*=10**(-26/20)/np.sqrt(np.mean(s**2));simpan(f'{OUT}/suasana/{n}.mp3',s,'6')
# ---------- musik ----------
A=lambda s:[int(x) for x in s.split()];AK={'C':A('48 60 64 67'),'Am':A('45 57 60 64'),'F':A('41 57 60 65'),'G':A('43 59 62 67'),'G7':A('43 59 62 65'),'Em':A('40 59 64 67'),'Dm':A('38 57 62 65'),'E':A('40 56 59 64'),'E7':A('40 56 62 64')}
def ulang(prog,f):
    o={}
    for b,c in enumerate(prog):
        for ch,N in f(b,AK[c],c).items(): o.setdefault(ch,[]).extend((b*4+t+r.uniform(-.012,.012)*(t>0 or b>0),n,d,h(v)) for t,n,d,v in N)
    return o
def lagu(nm,bpm,akor,isi,mel,prog,gema=.35):
    T=ulang(akor,isi)
    for ch,N in mel.items(): T.setdefault(ch,[]).extend((t,n,d,h(v)) for t,n,d,v in N)
    L=len(akor)*4;T={c:[(t+k*L,n,d,v) for k in (0,1) for t,n,d,v in N] for c,N in T.items()};T={c:[(max(0,t),n,d,v) for t,n,d,v in N] for c,N in T.items()};a=main(T,bpm,prog,gema=gema,gain=.55);n=int(L*60/bpm*SR);s=a[n:2*n].copy();f=int(.02*SR);s[:f]=s[:f]*np.linspace(0,1,f)[:,None]+a[2*n:2*n+f]*np.linspace(1,0,f)[:,None]
    s*=10**(-20/20)/np.sqrt(np.mean(s**2));p=np.abs(s).max();s=np.tanh(s/max(1,p/.9)*1.05)/1.05 if p>.9 else s;simpan(f'{OUT}/musik/{nm}.mp3',s,'5');print('musik',nm,round(len(s)/SR,1),'dtk')
M=lambda s,ch=2,v=84:[(float(a),int(b),float(c),v) for a,b,c in (x.split(',') for x in s.split())]
uk=lambda c,v=62:[(t,n+12,.22,v-(t%1>0)*10+i*2) for t in (.5,1.5,2,2.5,3.5) for i,n in enumerate(c[1:])]
lagu('santai',104,['C','Am','F','G','C','Em','F','G'],lambda b,c,n:{0:uk(c),1:[(0,c[0],.9,88),(1.5,c[0]+(7 if n!='Em' else 7),.4,66),(2,c[0]+12,.8,78),(3.5,c[0]+7,.4,60)],D:[(t,70,.1,58 if t%1 else 74) for t in np.arange(0,4,.5)]+[(1,39,.1,44),(3,39,.1,46)]},{2:M('0,76,.5 .5,79,.5 1,84,1 3,79,.5 3.5,76,.5 4,81,1.5 6,79,.5 6.5,76,.5 8,77,.5 8.5,81,.5 9,84,1 11,81,.5 12,79,1.5 16,76,.5 16.5,79,.5 17,84,1 19,86,.5 19.5,84,.5 20,83,1.5 24,81,.5 24.5,79,.5 25,77,1 28,74,.5 28.5,77,.5 29,79,1.5',v=62)},{0:24,1:32,2:9})
lagu('kocak',128,['C','C','G7','G7','F','C','G7','C'],lambda b,c,n:{0:[(0,c[0]-(0 if c[0]<44 else 12)+12,.4,92),(2,c[0]-(0 if c[0]<44 else 12)+7,.4,86)],1:[(t,x,.2,70) for t in (1,3) for x in c[1:]],D:[(0,76,.1,58),(1,77,.1,46),(2,76,.1,56),(2.5,76,.1,42),(3,77,.1,46)]},{2:M('0,79,.25 .5,78,.25 1,79,.25 1.5,76,.4 2.5,72,.4 4,79,.25 4.5,78,.25 5,79,.25 5.5,84,.6 8,77,.25 8.5,76,.25 9,77,.25 9.5,74,.4 10.5,71,.4 12,77,.25 12.5,76,.25 13,77,.25 13.5,83,.6 16,81,.25 16.5,80,.25 17,81,.25 17.5,77,.4 18.5,72,.4 20,79,.25 20.5,76,.25 21,72,.4 22,74,.25 22.5,76,.25 24,77,.25 24.5,74,.25 25,71,.25 25.5,67,.25 26,71,.25 26.5,74,.25 28,72,.3 29,67,.3 30,72,.5',v=80)},{0:58,1:45,2:71},gema=.25)
lagu('licik',100,['Am','Am','E','E','Am','Dm','E','Am'],lambda b,c,n:{0:[(0,c[0],.3,92),(1,c[1]-12 if c[1]-12>40 else c[1],.3,74),(2,c[0]+7,.3,84),(3,c[0]+6,.3,70),(3.5,c[0]+7,.3,66)],1:[(t,x,.15,54) for t in (1.5,) for x in c[1:]],D:[(t,42,.1,44 if t%1 else 32) for t in (.5,1.5,2.5,3.5)]+[(3,37,.1,44)]},{2:M('0,57,.4 .5,60,.3 1,59,.3 1.5,57,.3 2,64,1 6,63,.3 6.5,62,.3 7,60,.6 8,59,.4 8.5,62,.3 9,59,.3 9.5,56,.3 10,52,1.2 16,57,.4 16.5,60,.3 17,64,.3 17.5,69,.8 20,65,.4 20.5,62,.3 21,57,.8 24,59,.3 24.5,60,.3 25,59,.3 25.5,56,.3 26,59,.6 28,57,1',v=82)},{0:45,1:45,2:70},gema=.35)
lagu('tegang',116,['Am','Am','F','E','Am','Am','Dm','E'],lambda b,c,n:{0:[(0,c[1],3.95,64),(0,c[2],3.95,60),(0,c[3],3.95,56)],1:[(t,c[0]+(1 if t==3.5 else 0),.3,84 if t%1==0 else 64) for t in np.arange(0,4,.5)],3:[(0,c[0]-0,.5,78)]+([(3,c[0],.3,60),(3.5,c[0],.3,72)] if b%2 else []),D:[(t,76 if t%2 else 77,.1,34) for t in range(4)]},{},{0:44,1:45,3:47},gema=.5)
lagu('sedih',72,['Am','F','C','G','Am','F','Dm','E'],lambda b,c,n:{0:[(i*.5,[c[0],c[1],c[2],c[3],c[2],c[1],c[2],c[3]][i],1,60 if i else 72) for i in range(8)]},{2:M('0,64,2.8 3,62,.9 4,60,2.8 7,62,.9 8,64,2 10,67,1.9 12,62,3.6 16,64,1.8 18,69,1.9 20,67,1.4 21.5,65,2.3 24,65,1.8 26,62,1.8 28,64,3.6',v=66)},{0:0,2:42},gema=.6)
lagu('haru',76,['C','G','Am','F','C','G','F','G'],lambda b,c,n:{0:[(0,c[1],3.95,46),(0,c[2],3.95,44),(0,c[3],3.95,44)],1:[(i*.5,([c[0]]+[x+12 for x in c[1:]]+[c[1]+24,c[3]+12,c[2]+12,c[1]+12])[i],1,56) for i in range(8)]},{2:M('0,79,1.5 1.5,76,.5 2,84,1.9 4,83,1.4 5.5,79,.5 6,74,1.9 8,76,1.4 9.5,72,.5 10,81,1.9 12,79,1.4 13.5,77,.5 14,76,1.8 16,79,1.4 17.5,84,.5 18,88,1.9 20,86,1.4 21.5,83,.5 22,79,1.9 24,81,1.4 25.5,84,.5 26,77,1.8 28,74,1.4 29.5,76,.5 30,79,1.8',v=56)},{0:48,1:46,2:10},gema=.65)
kd=lambda b:[(t,n,.15,v) for t,n,v in ((0,64,112),(.5,62,70),(.75,62,84),(1,63,98),(1.5,64,104),(2,64,112),(2.25,62,68),(2.5,62,82),(3,63,102),(3.25,62,74),(3.5,64,100),(3.75,64,84))]+[(t,54,.1,40 if t%1 else 58) for t in np.arange(0,4,.5)]
lagu('dangdut',118,['Am','Am','G','G','F','F','E','E'],lambda b,c,n:{0:[(0,c[0],.7,98),(1.5,c[0]+7 if c[0]<45 else c[0]-5,.4,82),(2,c[0],.45,92),(3,c[0]+(7 if c[0]<45 else -5),.4,80),(3.5,c[0]+(5 if c[0]<44 else -2),.4,74)],1:[(t,x+0,.14,60) for t in (.5,1.5,2.5,3.5) for x in c[1:]],D:kd(b)},{2:M('0,76,.75 .75,77,.2 1,76,.5 1.5,74,.4 2,72,.75 2.75,74,.2 3,72,.4 3.5,71,.4 4,69,1.8 6.5,72,.4 7,74,.4 7.5,76,.4 8,74,.75 8.75,76,.2 9,74,.5 9.5,72,.4 10,71,.75 10.75,72,.2 11,71,.4 11.5,69,.4 12,67,1.8 14.5,71,.4 15,72,.4 15.5,74,.4 16,72,.75 16.75,74,.2 17,72,.5 17.5,71,.4 18,69,.75 18.75,71,.2 19,69,.4 19.5,67,.4 20,65,1.8 22.5,69,.4 23,71,.4 23.5,72,.4 24,71,.75 24.75,72,.2 25,71,.5 25.5,69,.4 26,68,.9 27,71,.4 27.5,74,.4 28,76,2.6',v=88)},{0:33,1:27,2:73},gema=.35)
lagu('kejar',164,['C','C','G7','G7','G7','G7','C','C'],lambda b,c,n:{0:[(0,c[0]-(0 if c[0]<44 else 12)+12,.35,96),(1,c[0]-(0 if c[0]<44 else 12)+19 if c[0]>44 else c[0]+7,.35,84),(2,c[0]-(0 if c[0]<44 else 12)+12,.35,94),(3,c[0]-(0 if c[0]<44 else 12)+19 if c[0]>44 else c[0]+7,.35,84)],1:[(t+.5,x,.14,68) for t in range(4) for x in c[1:]],D:[(t+.5,38,.1,52) for t in range(4)]+[(t,36,.1,76) for t in range(4)]+[(3.75,38,.1,46)]},{2:M('0,79,.2 .5,81,.2 1,79,.2 1.5,76,.2 2,72,.2 2.5,76,.2 3,79,.4 4,84,.2 4.5,83,.2 5,84,.2 5.5,79,.2 6,76,.6 8,77,.2 8.5,79,.2 9,77,.2 9.5,74,.2 10,71,.2 10.5,74,.2 11,77,.4 12,83,.2 12.5,81,.2 13,79,.2 13.5,77,.2 14,74,.6 16,77,.2 16.5,79,.2 17,77,.2 17.5,74,.2 18,71,.2 18.5,74,.2 19,77,.4 20,86,.2 20.5,84,.2 21,83,.2 21.5,81,.2 22,79,.6 24,76,.2 24.5,79,.2 25,84,.2 25.5,88,.2 26,86,.2 26.5,83,.2 27,79,.4 28,84,.4 29,79,.4 30,84,.6',v=92)},{0:58,1:45,2:13},gema=.2)
DAF=dict(sorted(DAF.items(),key=lambda x:(x[1]['kelompok'],x[0])));json.dump(DAF,open(f'{OUT}/efek.json','w'),ensure_ascii=False,indent=0);print(len(DAF),'efek,',sum(len(x['file']) for x in DAF.values()),'file')
