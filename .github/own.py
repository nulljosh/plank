import glob,os,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
P=os.path.abspath(sys.argv[1]); S=tempfile.mkdtemp()
def one(p):
    r=[]
    for i,e in enumerate(({}, {"PLANK_OWN":"1"})):
        exe=f"{S}/{p.replace('/','_')}{i}"
        env={**os.environ,**e}
        b=subprocess.run([P,"build",p,"-o",exe],capture_output=True,text=True,env=env)
        if b.returncode: r.append(("build",b.stderr[-300:])); continue
        for g in ({}, {"PLANK_GC":"4000"}):
            try: x=subprocess.run([exe],capture_output=True,text=True,env={**env,**g},stdin=subprocess.DEVNULL,timeout=60); r.append((x.returncode,x.stdout,x.stderr))
            except subprocess.TimeoutExpired: r.append(("timeout",))
    if len(r)==2: return p,"" if r[0]==r[1] else str(r)
    if len(r)!=4: return p,str(r)
    return p,"" if r[0]==r[2] and r[1]==r[3] else f"{str(r[0])[-250:]}\n   OWN {str(r[2])[-250:]}\n   GC {str(r[1])[-150:]}\n   OWNGC {str(r[3])[-150:]}"
fs=[f for g in ("examples/*.pk","tests/*.pk","tests/native/*.pk") for f in sorted(glob.glob(g))]
with ThreadPoolExecutor(3) as ex: res=list(ex.map(one,fs))
bad=[x for x in res if x[1]]; print(len(fs),"programs",len(bad),"differ")
for b in bad: print("--",*b)
sys.exit(1 if bad else 0)
