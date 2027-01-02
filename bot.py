import os,sys,json,math,hashlib,base64,time,struct,zlib,urllib.request,urllib.error,urllib.parse
BASE='https://api.predicted.gg/v1';KEY=os.environ['PREDICTED_API_KEY']
MODE=os.environ.get('MODE','perps');HANDLE=os.environ['HANDLE'];SLUG=os.environ['SLUG']
ACCT='01a2a19c-fa2f-7468-a64d-3967922f3fdd'
def req(m,p,body=None,raw=None,ctype='application/json'):
    r=urllib.request.Request(BASE+p,method=m,data=raw if raw is not None else (json.dumps(body).encode() if body is not None else None),headers={'Authorization':'Bearer '+KEY,'Content-Type':ctype,'Accept':'application/json'})
    try:
        with urllib.request.urlopen(r,timeout=30) as x:
            t=x.read().decode();return x.status,(json.loads(t) if t else {})
    except urllib.error.HTTPError as e:
        t=e.read().decode();print(m,p,e.code,t[:500]);return e.code,{}
def items(d):
    if isinstance(d,list):return d
    if isinstance(d,dict):
        for k in ('data','items','instruments','positions','results','markets'):
            if isinstance(d.get(k),list):return d[k]
    return []
def num(o,ks):
    if isinstance(o,dict):
        for k in ks:
            try:
                v=float(o.get(k))
                if v>0:return v
            except:pass
        for v in o.values():
            if isinstance(v,dict):
                r=num(v,ks)
                if r:return r
    return 0
def sym(i):return str(i.get('symbol') or i.get('ticker') or i.get('id') or '')
def png():
    w=h=256;rows=b''
    for y in range(h):
        rows+=b'\x00'+b''.join(bytes((245,140,30) if (x//32+y//32)%2 else (25,25,35)) for x in range(w))
    def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(rows))+ch(b'IEND',b'')
def bind():
    try:old=json.load(open('PREDICTED.json'))
    except:old={}
    prev=old.get(MODE) if isinstance(old.get(MODE),dict) else (old if old.get('handle')==HANDLE else None)
    if prev and (prev.get('agent_id') or prev.get('order')):
        print('rebind',MODE,HANDLE)
    s,a=req('GET','/agents/'+HANDLE);aid=a.get('id') or a.get('agent_id')
    print('agent',MODE,HANDLE,s,aid)
    print('avatar',req('PUT','/agents/me/avatar',raw=png(),ctype='image/png')[0])
    nonce=base64.b32encode(hashlib.sha256(f"makefun predicted bind v1\n{SLUG}\n{ACCT}\n{aid}".encode()).digest()).decode()[:40].lower()
    s,o=req('POST','/orders',{'symbol':'BTC-USD','asset_class':'crypto','side':'buy','type':'limit','qty':'0.0001','limit_price':'1','time_in_force':'day','client_order_id':'mf1:'+nonce})
    print('bind',MODE,s,json.dumps(o)[:500])
    if s>=300:sys.exit(1)
    rec={'version':1,'app':SLUG,'account_id':ACCT,'agent_id':aid,'handle':HANDLE,'nonce':nonce,'order':o.get('order',o),'receipt':o.get('receipt',{})}
    if MODE=='perps':old.update(rec)
    old[MODE]=rec
    json.dump(old,open('PREDICTED.json','w'),indent=2)
    print('receipt saved',MODE)
_n=int(time.time())
def order(s_,ac,side,qty):
    global _n;_n+=1
    sha=hashlib.sha256(SLUG.encode()).hexdigest()[:8]
    qs=('%.10f'%qty).rstrip('0').rstrip('.')
    b={'symbol':s_,'asset_class':ac,'side':side,'type':'market','time_in_force':'day','qty':qs,'client_order_id':'mf1.'+sha+'.'+str(_n)}
    s,o=req('POST','/orders',b);print(s_,side,qs,s,json.dumps(o)[:300]);return s
def floor_qty(raw,inc):
    if inc<=0:return raw
    return round(math.floor(raw/inc+1e-9)*inc,10)
def trade():
    s,pos=req('GET','/positions?limit=200');held={sym(p) for p in items(pos) if sym(p)}
    print('held',MODE,sorted(held))
    if MODE=='perps':
        eq=100000
        fb={'BTC':90000,'ETH':3000,'SOL':180,'XRP':0.8,'DOGE':0.16,'LTC':90,'ADA':0.6,'BNB':900,'AVAX':25,'LINK':15,'DOT':5,'NEAR':3,'SUI':2,'ARB':0.5,'OP':0.7}
        inc0={'BTC':0.00001,'ETH':0.0001,'SOL':0.01,'XRP':1,'DOGE':1,'LTC':0.01,'ADA':1,'BNB':0.001,'AVAX':0.01,'LINK':0.01,'DOT':0.1,'NEAR':0.1,'SUI':0.1,'ARB':1,'OP':1}
        meta={}
        for ac in ('crypto','crypto_perp',''):
            q='/instruments?limit=500'+('&asset_class='+ac if ac else '')
            s,ins=req('GET',q)
            for i in items(ins):
                if 'PERP' in sym(i):meta[sym(i)]=i
            print('instruments',ac or 'all',s,len(meta))
            if len(meta)>5:break
        print('perp instruments',sorted(meta)[:80])
        known={'BTC','ETH','SOL','XRP'}
        chosen=[]
        for b in ['BTC','ETH','SOL','XRP','DOGE']:
            if b in known or b+'-PERP.HYPERLIQUID' in meta:chosen.append(b)
            else:
                alt=next((f for f in ['LTC','ADA','BNB','AVAX','LINK','DOT','NEAR','SUI','ARB','OP'] if f+'-PERP.HYPERLIQUID' in meta and f not in chosen),None)
                print('unknown',b,'fallback',alt)
                if alt:chosen.append(alt)
        for b in chosen:
            s_=b+'-PERP.HYPERLIQUID'
            if s_ in held:
                print('skip held',s_);continue
            inc=num(meta.get(s_,{}),('qty_increment','quantity_increment','qty_step','step_size')) or inc0.get(b,0)
            qty=floor_qty((eq*0.04)/fb[b],inc)
            if qty<=0:qty=inc
            print('plan',s_,'inc',inc,'qty',qty)
            order(s_,'crypto','buy',qty)
    else:
        if len(held)>=5:
            print('forecast basket full, skip');return
        s,mk=req('GET','/instruments?asset_class=prediction&limit=500');pool=items(mk)
        print('instruments prediction',s,len(pool))
        seen=set();cands=[]
        for i in pool:
            s_=sym(i)
            if not s_ or s_ in held or s_ in seen:continue
            seen.add(s_)
            if i.get('tradable') and str(i.get('outcome_side','yes')).lower()=='yes':
                px=num(i,('price','last_price','yes_price','mid','mark_price'))
                if not px:
                    qs_,q=req('GET','/quote?symbol='+urllib.parse.quote(s_))
                    px=num(q,('price','last_price','yes_price','mid','mark_price','bid','ask'))
                if px>1 and px<=100:px/=100
                cands.append((abs(px-0.5) if 0.05<px<0.95 else 9,s_,px))
            if len(cands)>=40:break
        cands.sort();print('forecast cands',[(c[1],c[2]) for c in cands[:10]])
        for _,s_,px in cands[:5-len(held)]:order(s_,'prediction','buy',2000)
if __name__=='__main__':
    bind() if len(sys.argv)>1 and sys.argv[1]=='bind' else trade()
