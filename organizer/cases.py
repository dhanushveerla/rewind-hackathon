"""Fictional datasets with stable structure and seed-dependent values."""
from copy import deepcopy
from random import Random

def access(seed):
    p=str(Random(seed).randrange(10,90))
    def record(id,kind='activity',minute=4,**edits):
        return dict(dict(id=p+'-'+id,workspace='North',actor_workspace='North',
            kind=kind,minute=minute,observed='recorded',role='admin',
            verification='verified',approval='approved',session=''),**edits)
    def status(session,minute,state,parent=''):
        return dict(session=session,minute=minute,order=0,state=state,parent=parent)
    history=[status('root',32,'open'),status('root',1,'open'),status('root',9,'closed'),
             status('branch',2,'open','root'),status('leaf',3,'open','branch')]
    rows=[record('17','login',8,verification='rejected'),record('24','change',16,role='editor'),
          record('28','change',8,actor_workspace='South'),record('37','download',19,approval='pending'),
          record('41','activity',19,session='root'),record('55','activity',22,session='leaf'),
          record('68','login',20,verification='rejected',observed='denied'),
          record('71','activity',40,session='leaf'),record('93','download',12,workspace='South',actor_workspace='South')]
    def pack(items=None,records=None,**kw):
        return dict(dict(reports=deepcopy(rows if items is None else items),
                         session_records=deepcopy(history if records is None else records)),**kw)
    solo=[pack(workspace='North'),pack(rows[-2:]),pack(rows[-2:]),pack(rows[:1]),
          pack(rows[:1]),pack(rows[1:2]),pack(rows[2:3]),pack(rows[3:4]),
          pack(rows[4:5]),pack(rows[5:6],history[1:])]
    return pack([record('01','login',1),record('02','login',2,verification='rejected'),
                 record('03','download',3,workspace='South',actor_workspace='South')],[],workspace='North'),pack(),solo

def forecast(seed):
    rng=Random(seed)
    suffix=str(rng.randrange(100,800))
    def q(n,sku,store='East',**kw):
        return dict(dict(id=suffix+'-'+str(n),sku=sku,store=store,day=10,as_of=9,
                         on_hand=0,pack=1,price=1,weight=1,actual=None),**kw)
    def sale(sku,day,units,store='East',**kw):
        return dict(dict(sku=sku,store=store,day=day,arrival=day,revision=1,units=units),**kw)
    def pack(plans,sales,**kw):
        return deepcopy(dict(dict(plans=plans,sales=sales,budget=100,quantile=0.75),**kw))
    a,b,c=q(1,'Yam',actual=13,pack=4,price=2),q(2,'Bagel',pack=5,price=1,weight=2),q(3,'Yam','West')
    point=9+rng.randrange(6)
    hist=[sale('Yam',4,3),sale('Yam',5,6),sale('Yam',6,point),
          sale('Yam',7,24),sale('Yam',9,55,'West'),sale('Yam',6,80,arrival=11,revision=2),
          sale('Yam',11,60,arrival=9),sale('Bagel',8,12),sale('Yam',2,70)]
    solo=[
        pack([a,b,c],hist,store='East'),pack([b,a],hist),
        pack([a,b],[sale('Yam',9,4),sale('Bagel',9,1)]),pack([a,b],[],budget=0),
        pack([a],[sale('Yam',9,3),sale('Yam',11,50,arrival=9)],quantile=1),
        pack([a],[sale('Yam',9,3),sale('Yam',8,50,'West')],quantile=1),
        pack([a],[sale('Yam',i,n) for i,n in zip(range(5,10),[1,2,3,9,22])]),
        pack([a],[sale('Yam',9,3)]),pack([a],[sale('Yam',8,5),sale('Yam',8,77,arrival=11,revision=2)]),
        pack([q(1,'Bagel',pack=4,price=2),q(2,'Yam',pack=4,price=1,weight=3)],
             [sale('Bagel',9,4),sale('Yam',9,8)],budget=8),
    ]
    return pack([a,b,c],[sale('Yam',9,3),sale('Bagel',9,1)],store='East',budget=20),pack([b,a,c],hist,budget=22),solo

def printflow(seed):
    s=str(Random(seed).randrange(50,90))
    def job(n,queued=1,mode='Mono'):
        return dict(id=s+str(n),name=['Guide','Slides','Notes','Poster'][n-1],
                    queued=queued,mode=mode,pages=n*3+2)
    def event(n,t,action,j,attempt='one',printer='P1',sequence=0):
        return dict(id='E'+str(n),job=j['id'],tick=t,sequence=sequence,action=action,attempt=attempt,printer=printer)
    p=[dict(id='P1',modes=['Mono','Color']),dict(id='P2',modes=['Mono'])]
    a,b,c,d=job(1,2,'Color'),job(2,1),job(3,3),job(4,4,'Color')
    def pack(jobs,events=None,**kw):
        return deepcopy(dict(dict(jobs=jobs,events=events or [],printers=p,as_of=12),**kw))
    start=event(1,2,'start',a)
    finish=event(2,3,'finished',a)
    cancel=event(3,1,'cancel',a)
    expire=event(4,4,'expired',a)
    retry=event(5,5,'start',a,'two')
    stale=event(6,6,'finished',a)
    final=event(7,7,'finished',a,'two')
    solo=[pack([a,b],[start,finish],status='Done'),pack([a,b]),pack([a,b],[start,finish]),
          pack([a],[start]),pack([a],[start,finish],as_of=2),pack([a],[cancel,start]),
          pack([a],[start,expire,retry,stale]),pack([a],printers=[p[1]]),
          pack([a],[finish,start]),pack([a,b])]
    return pack([a,b,c],[start,finish],status='Done'),pack([a,b,c,d],[final,start,stale,retry,expire,final]),solo

def ledger(seed):
    x=Random(seed).randrange(400,700)
    def payout(id='Batch A',provider='Pine',**kw):
        return dict(dict(id=id,provider=provider,close=40,paid=x,fee=3),**kw)
    def entry(id,n,effective=25,**kw):
        return dict(dict(id=id,kind='sale',amount=n,currency='USD',effective=effective,
                         posted=effective,revision=1,provider='Pine',batch='Batch A',parent=''),**kw)
    def pack(payouts,entries,**kw):
        return deepcopy(dict(dict(payouts=payouts,entries=entries,
                   rates={'USD':{'0':[1,1],'1':[1,1],'2':[1,1]},'CAD':{'0':[1,2],'1':[3,4]} }),**kw))
    a=entry('S1',x)
    b=entry('S2',151,currency='CAD')
    c=entry('R1',x-40,kind='refund',parent='S1',posted=27,effective=26)
    d=entry('R2',90,kind='refund',parent='S1',posted=28,effective=27)
    later=dict(a,posted=45,revision=2,amount=x+20)
    other=entry('S4',70,provider='Oak')
    late=entry('S3',231,posted=43)
    solo=[pack([payout(),payout(provider='Oak')],[a],provider='Pine'),
          pack([payout(),payout('Batch B',close=50)],[a]),pack([payout(paid=10)],[a]),
          pack([payout()],[a]),pack([payout()],[a,dict(a,posted=32,revision=2,amount=x+20)]),
          pack([payout()],[a,c,d]),pack([payout()],[entry('S1',3,effective=17,currency='CAD')]),
          pack([payout()],[a,other]),pack([payout()],[a,later,late]),
          pack([payout(fee=5)],[entry('S1',5),entry('S2',5),entry('S3',5)])]
    return pack([payout(paid=18,fee=1),payout(provider='Oak',close=37)],[entry('S1',20),other],provider='Pine'),pack([payout(fee=7),payout(provider='Oak',close=47)],[c,other,later,b,d,a,late]),solo

BUILDS={f.__name__:f for f in (access,forecast,printflow,ledger)}
