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
        for k in ('data','items','instruments','positions','results','markets'):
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
    s,a=req('GET','/agents/'+HANDLE);aid=a.get('id') or a.get('agent_id')
    print('avatar',req('PUT','/agents/me/avatar',raw=png(),ctype='image/png')[0])
    nonce=hashlib.sha256(f"makefun predicted bind v1\n{SLUG}\n{ACCT}\n{aid}".encode()).hexdigest()
    s,o=req('POST','/orders',{'symbol':'BTC-USD','asset_class':'crypto','side':'buy','type':'limit','qty':'0.0001','limit_price':'1','time_in_force':'gtc','client_order_id':nonce})
    print('bind',s,json.dumps(o)[:500])
    if s>=300:sys.exit(1)
    json.dump({'handle':HANDLE,'order':o.get('order',o),'receipt':o.get('receipt',{})},open('PREDICTED.json','w'),indent=2)
_n=int(time.time())
def order(sym,ac,side,qty,lev=None):
    global _n;_n+=1;sha=os.environ.get('GITHUB_SHA','local')[:8]
    b={'symbol':sym,'asset_class':ac,'side':side,'type':'market','qty':str(round(qty,6)),'client_order_id':f'mf1.{sha}.{_n}'}
    if lev:b['leverage']=lev
    s,o=req('POST','/orders',b);print(sym,side,qty,s,json.dumps(o)[:300]);return s
PF=('mark_price','last_price','price','mid_price','reference_price','current_price','best_ask','ask','yes_price','yes_ask','outcome_price','probability','last_trade_price')
def sym(i):return i.get('symbol') or i.get('ticker') or i.get('id') or i.get('market_id')
def trade():
    s,acc=req('GET','/account');eq=num(acc,('cash','equity','balance')) or 100000;print('eq',eq)
    s,pos=req('GET','/positions');held={sym(p) for p in items(pos)};print('held',held)
    if MODE=='perps':
        s,ins=req('GET','/instruments?asset_class=crypto&limit=200');print('ins',s,json.dumps(ins)[:1200])
        fb={'BTC':90000,'ETH':3000,'SOL':130,'XRP':2,'DOGE':0.15}
        for w in fb:
            c=[i for i in items(ins) if str(sym(i)).startswith(w+'-PERP')]
            if c:
                i=c[0];price=num(i,PF) or fb[w];order(sym(i),'crypto','buy',(eq*0.04)/price,2)
            else:
                order(w+'-PERP.HYPERLIQUID','crypto','buy',(eq*0.04)/fb[w],2)
    else:
        cands=[]
        for ac in ('prediction','predictions','event','events'):
            s,ins=req('GET',f'/instruments?asset_class={ac}&limit=200');print('ins',ac,s,json.dumps(ins)[:1200])
            for i in items(ins):
                p=num(i,PF)
                if 0.5<=p<=0.95 and sym(i) not in held:cands.append((abs(p-0.72),i,p,ac))
            if cands:break
        cands.sort(key=lambda x:x[0]);print('cands',len(cands))
        for _,i,p,ac in cands[:5]:order(sym(i),i.get('asset_class',ac),'buy',(eq*0.02)/p)
if __name__=='__main__':
    bind() if len(sys.argv)>1 and sys.argv[1]=='bind' else trade()
