"""Six-team LAN API checks. Loopback only; restores the disposable fixture."""
import json,urllib.request,urllib.error,http.cookiejar,sqlite3,glob
base='http://127.0.0.1:5173'
client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def request(path,payload=None):
    req=urllib.request.Request(base+path,None if payload is None else json.dumps(payload).encode(),{'Content-Type':'application/json','Origin':base})
    try:
        r=client.open(req);return r.status,json.load(r)
    except urllib.error.HTTPError as e:return e.code,json.load(e)
def get():return request('/api/tournament')[1]['data']
def post(p):return request('/api/tournament',{**p,'revision':get()['revision']})
def save(p):
    status,out=post(p);assert status==200,out;return out['data']
assert request('/api/admin/session',{'password':'local-test-password'})[0]==200
original=get()
try:
    reset=save({'type':'lan-reset'});assert len(reset['lanMatches'])==11 and reset['playoffs']=={}
    assert post({'type':'seeds','seeds':[t['id'] for t in reset['teams']]})[0]==400
    assert post({'type':'seeds','seeds':['ct','mm','mf','pg','ssl','hg']})[0]==400
    seeds=['ct','mm','mf','pg','ssl','mp'];save({'type':'seeds','seeds':seeds})
    assert post({'type':'playoff','id':'g2','scoreA':4,'scoreB':0})[0]==400
    for id,target in [('w1',2),('w2',2),('w3',3),('w4',3),('l1',2),('l2',2),('w5',3),('l3',2),('l4',2)]:
        for a,b in [(target-1,0),(target,target),(target+1,0),(target,.5)]:assert post({'type':'playoff','id':id,'scoreA':a,'scoreB':b})[0]==400
        save({'type':'playoff','id':id,'scoreA':target,'scoreB':0})
    assert post({'type':'playoff','id':'g1','scoreA':4,'scoreB':0})[0]==400
    first=save({'type':'playoff','id':'g1','scoreA':0,'scoreB':3})['playoffs']['g1']
    assert post({'type':'playoff','id':'g2','scoreA':4,'scoreB':0})[0]==400
    result=save({'type':'playoff','id':'g2','scoreA':3,'scoreB':2});assert result['playoffs']['g2']['participants']==first['participants']
    result=save({'type':'playoff','id':'g1','scoreA':3,'scoreB':0});assert result['playoffs']['g2']['scoreA'] is None
    assert post({'type':'playoff','id':'g2','scoreA':4,'scoreB':0})[0]==400
    result=save({'type':'playoff','id':'w1','scoreA':0,'scoreB':2});assert result['playoffs']['w3']['scoreA'] is None and result['playoffs']['g1']['scoreA'] is None
    a=dict(id='local-extra',label='Local consolation',division='losers',round=1,group='Round 1',a={'team':'ct'},b={'team':'mm'},bestOf=3)
    assert post({'type':'lan-match','match':{**a,'a':{'team':'lw'}}})[0]==400
    save({'type':'lan-match','match':a});save({'type':'playoff','id':a['id'],'scoreA':2,'scoreB':1});save({'type':'lan-delete','id':a['id']})
    final=next(m for m in get()['lanMatches'] if m['id']=='w5');assert post({'type':'lan-match','match':{**final,'bestOf':7}})[0]==400
    reset=save({'type':'lan-reset'});assert len(reset['lanMatches'])==11 and reset['lockedSeeds']==[] and reset['playoffs']=={}
    for key in ['matches','videos','players','teams','withdrawals']:assert reset[key]==original[key]
    public=json.load(urllib.request.urlopen(base+'/api/tournament'));assert public['admin'] is False and public['data']['lanFormat']=='six-team-double'
    print('PASS: six-team seeds, withdrawn-team rejection, strict formats, automatic lower/championship routing, conditional reset, invalidation, public reads and preserved history.')
finally:
    for path in glob.glob('.wrangler/state/v3/d1/miniflare-D1DatabaseObject/*.sqlite'):
        db=sqlite3.connect(path)
        if db.execute("SELECT name FROM sqlite_master WHERE name='tournament'").fetchone():
            revision=db.execute('SELECT revision FROM tournament WHERE id=1').fetchone()[0]+1;original['revision']=revision
            db.execute('UPDATE tournament SET state=?,revision=? WHERE id=1',(json.dumps(original),revision));db.commit();db.close();break
        db.close()
