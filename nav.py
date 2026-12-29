import re, subprocess, time, sys
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True)
def dump(name):
    sh("adb shell uiautomator dump /sdcard/u.xml")
    sh("adb pull /sdcard/u.xml "+name)
    try: return open(name,encoding="utf-8").read()
    except Exception: return ""
def nodes(x): return re.findall(r"<node[^>]*>",x)
def bounds(n):
    b=re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',n)
    return tuple(map(int,b.groups())) if b else None
def tap(n):
    b=bounds(n)
    if not b: return None
    x1,y1,x2,y2=b; cx,cy=(x1+x2)//2,(y1+y2)//2
    sh("adb shell input tap %d %d"%(cx,cy)); print("TAP",cx,cy,flush=True); return (cx,cy)
def texts(x): return [re.search(r'text="([^"]*)"',n).group(1) for n in nodes(x) if re.search(r'text="[^"]+"',n)]
def find(x,w):
    for n in nodes(x):
        m=re.search(r'text="([^"]*)"',n)
        if m and w in m.group(1): return n
    return None
def findid(x,suf):
    for n in nodes(x):
        m=re.search(r'resource-id="([^"]*)"',n)
        if m and m.group(1).endswith(suf): return n
    return None
def big(x,miny=250,minh=120,minw=150):
    best=None
    for n in nodes(x):
        if 'clickable="true"' not in n: continue
        b=bounds(n)
        if not b: continue
        x1,y1,x2,y2=b
        if y1<miny or y2-y1<minh or x2-x1<minw: continue
        if best is None or y1<best[0]: best=(y1,n)
    return best[1] if best else None
def shot(name): sh("adb exec-out screencap -p > "+name); print("SHOT",name,flush=True)
def log(m): print("==",m,flush=True)

log("START")
x=dump("s0-login.xml")
print("BOOT",str(texts(x))[:300],flush=True)
n=find(x,"المتابعة كزائر")
if n:
    tap(n); print("GUEST",flush=True); time.sleep(12)
    x=dump("s0b.xml"); print("AFTERGUEST",str(texts(x))[:300],flush=True)
for i in range(6):
    x=dump("d%d.xml"%i)
    n=find(x,"اغلاق") or find(x,"تخط")
    if not n: break
    tap(n); time.sleep(5)
x=dump("s1-home.xml"); print("HOME",str(texts(x))[:400],flush=True); shot("01-home.png")
n=big(x,300,150,150)
if n: tap(n); time.sleep(12)
x=dump("s2-detail.xml"); print("DETAIL",str(texts(x))[:400],flush=True); shot("02-detail.png")
n=find(x,"المشاهدة والتحميل")
if n: tap(n); time.sleep(12)
x=dump("s3-episodes.xml"); print("EPISODES",str(texts(x))[:500],flush=True); shot("03-episodes.png")
n=big(x,200,80,200)
if n: tap(n); time.sleep(12)
x=dump("s4-servers.xml"); print("SERVERS",str(texts(x))[:700],flush=True); shot("04-servers.png")
n=None
for want in ("PD","1080"):
    for nn in nodes(x):
        m=re.search(r'text="([^"]*)"',nn)
        if m and want in m.group(1):
            n=nn; print("SERVERPICK",want,flush=True); break
    if n: break
if n is None: n=big(x,200,80,150)
if n: tap(n); time.sleep(22)
x=dump("s5-player0.xml"); print("PLAYER0",str(texts(x))[:500],flush=True); shot("05-player.png")
sh("adb shell input tap 540 900"); time.sleep(4)
x=dump("s6-controls.xml"); print("CTRL",str(texts(x))[:500],flush=True); shot("06-controls.png")
n=findid(x,"024c")
print("NEXTFOUND",bool(n),flush=True)
if n: tap(n); time.sleep(15)
x=dump("s7-next.xml"); print("AFTER_NEXT",str(texts(x))[:500],flush=True); shot("07-after-next.png")
sh("adb shell input tap 540 900"); time.sleep(4)
x=dump("s8-controls2.xml"); print("CTRL2",str(texts(x))[:500],flush=True); shot("08-controls2.png")
n=findid(x,"0255")
print("PREVFOUND",bool(n),flush=True)
if n: tap(n); time.sleep(15)
x=dump("s9-prev.xml"); print("AFTER_PREV",str(texts(x))[:500],flush=True); shot("09-after-prev.png")
sh("adb logcat -d > logcat.txt")
print("DONE",flush=True)
