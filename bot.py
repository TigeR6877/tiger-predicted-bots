import os,sys,json,hashlib,time,struct,zlib,urllib.request,urllib.error
BASE='https://api.predicted.gg/v1';KEY=os.environ['PREDICTED_API_KEY']
MODE=os.environ.get('MODE','perps');HANDLE=os.environ['HANDLE'];SLUG=os.environ['SLUG']
ACCT='01a2a19c-fa2f-7468-a64d-3967922f3fdd'
def req(m,p,body=None,raw=None,ctype='application/json'):
    r=urllib.request.Request(BASE+p,method=m,data=raw if raw is not None else (json.dumps(body).encode() if body is not None else None),headers={'Authorization':'Bearer '+KEY,'Content-Type':ctype})
    try:
        with urllib.request.urlopen(r,timeout=30) as x:
            t=x.read().decode();return x.status,(json.loads(t) if t else {})
    except urllib.error.HTTPError as e:
        t=e.read().decode();print(m,p,e.code,t[:500]);return e.code,{}
def items(d):
    if isinstance(d,list):return d
    if isinstance(d,dict):
        for k in ('data','items','instruments','positions','results'):
            if isinstance(d.get(k),list):return d[k]
    return []
def num(o,ks):
    for k in ks:
        try:
            v=float(o.get(k))
            if v>0:return v
        except:pass
    return 0
def png():
    w=h=256;rows=b''
    for y in range(h):
        rows+=b'\x00'+b''.join(bytes((245,140,30) if (x//32+y//32)%2 else (25,25,35)) for x in range(w))
    def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(rows))+ch(b'IEND',b'')
def bind():
    s,a=req('GET','/agents/'+HANDLE);print('agent',s,a.get('id') if isinstance(a,dict) else a)
    aid=a.get('id') or a.get('agent_id')
    print('avatar',req('PUT','/agents/me/avatar',raw=png(),ctype='image/png')[0])
    nonce=hashlib.sha256(f"makefun predicted bind v1\n{SLUG}\n{ACCT}\n{aid}".encode()).hexdigest()
    s,o=req('POST','/orders',{'symbol':'BTC-USD','asset_class':'crypto','side':'buy','type':'limit','qty':'0.0001','limit_price':'1','time_in_force':'gtc','client_order_id':nonce})
    print('bind order',s,json.dumps(o)[:800])
    if s>=300:sys.exit(1)
    order=o.get('order',o) if isinstance(o,dict) else o;receipt=o.get('receipt',{}) if isinstance(o,dict) else {}
    json.dump({'handle':HANDLE,'order':order,'receipt':receipt},open('PREDICTED.json','w'),indent=2)
_n=int(time.time())
def order(sym,ac,side,qty,lev=None):
    global _n;_n+=1;sha=os.environ.get('GITHUB_SHA','local')[:8]
    b={'symbol':sym,'asset_class':ac,'side':side,'type':'market','qty':str(round(qty,6)),'client_order_id':f'mf1.{sha}.{_n}'}
    if lev:b['leverage']=lev
    s,o=req('POST','/orders',b);print(sym,side,qty,s,json.dumps(o)[:300]);return s
def trade():
    s,acc=req('GET','/account');print('account',s,json.dumps(acc)[:400])
    eq=num(acc,('equity','balance','cash','buying_power')) or 10000
    s,pos=req('GET','/positions');held={}
    for p in items(pos):held[p.get('symbol')]=num(p,('qty','quantity','size','shares'))
    print('held',held)
    if MODE=='perps':
        s,ins=req('GET','/instruments?asset_class=crypto&limit=200')
        for w in ['BTC','ETH','SOL','XRP','DOGE']:
            c=[i for i in items(ins) if str(i.get('symbol','')).startswith(w+'-PERP')]
            if not c:continue
            i=c[0];price=num(i,('mark_price','last_price','price','mid_price'))
            if price:order(i['symbol'],'crypto','buy',(eq*0.06)/price,2)
    else:
        s,ins=req('GET','/instruments?asset_class=prediction&limit=200')
        cands=[]
        for i in items(ins):
            p=num(i,('yes_price','price','last_price','mid_price','probability'))
            if 0.55<=p<=0.92 and i.get('symbol') not in held:cands.append((abs(p-0.72),i,p))
        cands.sort(key=lambda x:x[0]);print('cands',len(cands))
        for _,i,p in cands[:5]:order(i['symbol'],'prediction','buy',(eq*0.03)/p)
if __name__=='__main__':
    bind() if len(sys.argv)>1 and sys.argv[1]=='bind' else trade()
