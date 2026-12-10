import json,struct,sys,io
import numpy as np
from PIL import Image, ImageFilter
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
def lum(a): return a[...,0]*.299+a[...,1]*.587+a[...,2]*.114
def tint(a,mask,color,ref=None,keep=.75,floor=.0):
    L=lum(a); ref=ref or float(np.median(L[mask])) or 1
    f=np.clip(L/ref,0.25,1.7); f=1+(f-1)*keep
    out=np.clip(hexc(color)[None,None,:]*f[...,None],0,255)
    a[mask]=out[mask]
def grid(a):
    h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]; return x/w,y/h
def orange(a): return (a[...,0]>a[...,2]+60)&(a[...,1]>a[...,2]+25)
def rec_tee_jeans(a,top,jeans,split=.42,sleeve_x=None,logo=None,extra=None,keep=.8):
    x,y=grid(a); og=orange(a)
    T=(y<split)
    if extra: T|=(x>extra[0])&(y>extra[1])
    if sleeve_x: T|=(x>sleeve_x)
    J=~T
    # reference luminance from non-orange top pixels
    tint(a,T&~og,top,keep=keep); 
    if logo: a[T&og]=hexc(logo)
    else: a[T&og]=hexc(top)
    if jeans: tint(a,J,jeans,keep=.9)
def rec_suit05(a,jacket,inner,jeans):
    x,y=grid(a); J=(x<.6)&(y>.55)
    red=(a[...,0]>a[...,1]+35)&(a[...,0]>a[...,2]+25)&~J
    m=Image.fromarray((red*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(21)); S=np.array(m)>0
    S&=~J
    L=lum(a)
    tint(a,J,jeans,keep=.9)
    olive=~J&~S
    tint(a,olive,jacket,ref=95,keep=.8)
    a[S]=hexc(inner)*(.92+.08*np.random.RandomState(1).rand(*a.shape[:2]))[S][:,None]
def rec_hair(a,color):
    L=lum(a[...,:3]); m=np.ones(L.shape,bool); ref=float(np.percentile(L[a[...,3]>128],70))
    f=np.clip(L/ref,.45,1.25); a[...,:3]=np.clip(hexc(color)[None,None,:]*f[...,None],0,255)
RECIPES={
 'jay':  {'outfit':lambda a:rec_tee_jeans(a,'#2f4f96','#232a3c',split=.395,sleeve_x=.72,logo='#4a69ab')},
 'lian': {'outfit':lambda a:rec_tee_jeans(a,'#1f2433','#1c1d22',split=.395,logo='#2b3145')},
 'ryan': {'outfit':lambda a:rec_tee_jeans(a,'#f2f1ec','#1b1c20',logo='#f2f1ec')},
 'kyle': {'outfit':lambda a:rec_suit05(a,'#1d1e22','#4f5638','#222328')},
 'alvin':{'outfit':lambda a:rec_suit05(a,'#34383d','#22347a','#1f2126')},
 'harry':{'outfit':lambda a:rec_suit05(a,'#1d2740','#f0efea','#40434b')},
 'nina': {'outfit':lambda a:rec_tee_jeans(a,'#f4efe4','#a9bbd0',split=.7,sleeve_x=.7,logo='#f4efe4',keep=.3),'hair':lambda a:rec_hair(a,'#e6b9a8')},
}
SIZES=[('skin_rough',512),('skin_',1024),('outfit_','o'),('hair_',512),('eyes_',256),('eyebrows_',256),('eyelashes_',256),('look_',512),('gen_',256)]
def process(src,dst,name):
    b=open(src,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bin_=b[20+n+8:]
    bv=j['bufferViews']; view=lambda i: bin_[bv[i].get('byteOffset',0):bv[i].get('byteOffset',0)+bv[i]['byteLength']]
    rec=RECIPES.get(name,{})
    if name=='anim':
        names=[n_['name'] for n_ in j['nodes']]
        for a_ in j['animations']:
            a_['channels']=[c for c in a_['channels'] if names[c['target']['node']] not in('Phone','WeaponR') and c['target']['path']!='scale' and (c['target']['path']=='rotation' or names[c['target']['node']]=='Hips')]
            used=sorted({c['sampler'] for c in a_['channels']}); mp={u:k for k,u in enumerate(used)}; a_['samplers']=[a_['samplers'][u] for u in used]
            for c in a_['channels']: c['sampler']=mp[c['sampler']]
        j['meshes']=[]; j.pop('skins',None); j.pop('materials',None); j.pop('textures',None); j.pop('images',None); j.pop('samplers',None)
        for n_ in j['nodes']: n_.pop('mesh',None); n_.pop('skin',None)
        j['materials']=[]
    # drop teeth/tongue primitives
    drop={i for i,m in enumerate(j['materials']) if m['name'] in('Teeth','Tongue','Mouth')}
    for m in j['meshes']: m['primitives']=[p for p in m['primitives'] if p['material'] not in drop]
    j.pop('animations',None) if name!='anim' else None
    # used textures -> images
    usedTex=set()
    used_m={p['material'] for m in j['meshes'] for p in m['primitives']}
    for i in used_m:
        def walk(o):
            if isinstance(o,dict):
                for k,v in o.items():
                    if isinstance(v,dict) and 'index' in v and k.endswith('Texture'): usedTex.add(v['index'])
                    else: walk(v)
        walk(j['materials'][i])
    usedImg={j['textures'][t]['source'] for t in usedTex}
    newimg={}
    for i,im in enumerate(j.get('images',[])):
        if i not in usedImg: newimg[i]=None; continue
        nm=im.get('name','');data=view(im['bufferView']);P=Image.open(io.BytesIO(data));isn='_normal' in nm or nm.endswith('_n.png')
        size=next((s for k,s in SIZES if nm.startswith(k)),512)
        if size=='o': size=512 if isn else 1024
        alpha=P.mode in('RGBA','LA','P') and ('transparency' in P.info or P.mode!='P') and not isn
        P=P.convert('RGBA' if alpha else 'RGB')
        if P.width>size: P=P.resize((size,size),Image.LANCZOS)
        a=np.array(P).astype(float)
        if nm.startswith('outfit_') and not isn and 'outfit' in rec: rec['outfit'](a)
        if nm.startswith('hair_') and 'hair' in rec: rec['hair'](a)
        P=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); o=io.BytesIO()
        if alpha and P.getextrema()[3][0]<250:
            P.save(o,'PNG',optimize=True); mt='image/png'
        else: P.convert('RGB').save(o,'JPEG',quality=86); mt='image/jpeg'
        newimg[i]=(o.getvalue(),mt)
    # collect accessors in use
    acc=set()
    for m in j['meshes']:
        for p in m['primitives']:
            acc.update(p['attributes'].values()); acc.add(p['indices'])
    for s in j.get('skins',[]): acc.add(s['inverseBindMatrices'])
    for a_ in j.get('animations',[]):
        for s in a_['samplers']: acc.update([s['input'],s['output']])
    wset={p['attributes'].get('WEIGHTS_0') for m in j['meshes'] for p in m['primitives']}; jset={p['attributes'].get('JOINTS_0') for m in j['meshes'] for p in m['primitives']}
    out=bytearray(); nbv=[]; amap={}
    def add(data,extra):
        while len(out)%4: out.append(0)
        d={'buffer':0,'byteOffset':len(out),'byteLength':len(data)}; d.update(extra); out.extend(data); nbv.append(d); return len(nbv)-1
    bvmap={}; nacc=[]
    for i,a_ in enumerate(j['accessors']):
        if i not in acc: continue
        o=bv[a_['bufferView']]
        if i in wset or i in jset:
            off=o.get('byteOffset',0)+a_.get('byteOffset',0)
            if i in wset and a_['componentType']==5126:
                arr=np.frombuffer(bin_,dtype='<f4',count=a_['count']*4,offset=off).reshape(-1,4); arr=arr/np.maximum(arr.sum(1,keepdims=True),1e-9)
                q=np.round(arr*255).astype(np.int32); q[np.arange(len(q)),q.argmax(1)]+=255-q.sum(1)
                a2=dict(a_); a2.update(componentType=5121,normalized=True); a2.pop('byteOffset',None); a2.pop('min',None); a2.pop('max',None); a2['bufferView']=add(q.astype(np.uint8).tobytes(),{'target':34962}); amap[i]=len(nacc); nacc.append(a2); continue
            if i in jset and a_['componentType']==5123:
                arr=np.frombuffer(bin_,dtype='<u2',count=a_['count']*4,offset=off)
                if arr.max()<256:
                    a2=dict(a_); a2['componentType']=5121; a2.pop('byteOffset',None); a2.pop('min',None); a2.pop('max',None); a2['bufferView']=add(arr.astype(np.uint8).tobytes(),{'target':34962}); amap[i]=len(nacc); nacc.append(a2); continue
        if a_['componentType']==5125 and a_['type']=='SCALAR':
            off=o.get('byteOffset',0)+a_.get('byteOffset',0); arr=np.frombuffer(bin_,dtype='<u4',count=a_['count'],offset=off)
            if arr.max()<65536:
                a2=dict(a_); a2['componentType']=5123; a2.pop('byteOffset',None); a2['bufferView']=add(arr.astype('<u2').tobytes(),{'target':34963}); amap[i]=len(nacc); nacc.append(a2); continue
        if a_['bufferView'] not in bvmap: bvmap[a_['bufferView']]=add(view(a_['bufferView']),{k:o[k] for k in('byteStride','target') if k in o})
        a2=dict(a_); a2['bufferView']=bvmap[a_['bufferView']]; amap[i]=len(nacc); nacc.append(a2)
    for m in j['meshes']:
        for p in m['primitives']:
            p['attributes']={k:amap[v] for k,v in p['attributes'].items()}; p['indices']=amap[p['indices']]
    for s in j.get('skins',[]): s['inverseBindMatrices']=amap[s['inverseBindMatrices']]
    for a_ in j.get('animations',[]):
        for s in a_['samplers']: s['input']=amap[s['input']]; s['output']=amap[s['output']]
    for i,im in enumerate(j.get('images',[])):
        if newimg[i] is None: im.clear(); im.update({'uri':'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='}); continue
        im['bufferView']=add(newimg[i][0],{}); im['mimeType']=newimg[i][1]
    j['accessors']=nacc; j['bufferViews']=nbv
    while len(out)%4: out.append(0)
    j['buffers']=[{'byteLength':len(out)}]
    js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*((4-len(js)%4)%4)
    total=12+8+len(js)+8+len(out)
    open(dst,'wb').write(b'glTF'+struct.pack('<II',2,total)+struct.pack('<I',len(js))+b'JSON'+js+struct.pack('<I',len(out))+b'BIN\0'+bytes(out))
    print(name,round(total/1e6,2),'MB')
if __name__=='__main__':
    if len(sys.argv)<4: sys.exit('用法：python3 postprocess_glb.py <輸入.glb> <輸出.glb> <名稱>')
    process(sys.argv[1],sys.argv[2],sys.argv[3])
