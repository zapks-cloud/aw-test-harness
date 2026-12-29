import re, subprocess, time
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
        if m and m.group(1).strip()==w: return n
    return None
def findsub(x,w):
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
def center(): sh("adb shell input tap 540 1170")

log("START")
x=dump("s0.xml")
print("BOOT",str(texts(x))[:300],flush=True)
n=findsub(x,"المتابعة كزائر")
if n: tap(n); time.sleep(12)
for i in range(4):
    x=dump("d%d.xml"%i)
    n=findsub(x,"اغلاق") or findsub(x,"تخط")
    if not n: break
    tap(n); time.sleep(5)
x=dump("s1-home.xml"); print("HOME",str(texts(x))[:300],flush=True); shot("01-home.png")
n=big(x,300,150,150)
if n: tap(n); time.sleep(12)
x=dump("s2-detail.xml"); print("DETAIL",str(texts(x))[:200],flush=True); shot("02-detail.png")
n=find(x,"المشاهدة والتحميل")
if n: tap(n); time.sleep(12)
x=dump("s3-episodes.xml"); print("EPISODES",str(texts(x))[:400],flush=True); shot("03-episodes.png")
n=find(x,"الحلقة 7") or find(x,"الحلقة 6") or big(x,200,80,200)
if n: tap(n); time.sleep(10)
x=dump("s4-sheet.xml"); print("SHEET",str(texts(x))[:400],flush=True); shot("04-sheet.png")
n=find(x,"المشاهدة والتحميل")
if n: tap(n); time.sleep(14)
x=dump("s5-servers.xml"); print("SERVERS",str(texts(x))[:700],flush=True); shot("05-servers.png")
n=findsub(x,"PD") or findsub(x,"1080") or findsub(x,"سيرفر")
print("SERVERPICK",bool(n),flush=True)
if n is None: n=big(x,200,60,150)
if n: tap(n); time.sleep(25)
x=dump("s6-player0.xml"); print("PLAYER0",str(texts(x))[:400],flush=True); shot("06-player0.png")
center(); time.sleep(5)
x=dump("s7-controls.xml"); print("CTRL",str(texts(x))[:400],flush=True); shot("07-controls.png")
print("IDS",str([re.search(r'resource-id="([^"]*)"',n).group(1) for n in nodes(x) if re.search(r'resource-id="[^"]+"',n)])[:600],flush=True)
n=findid(x,"024c")
print("NEXTFOUND",bool(n),flush=True)
if n:
    tap(n); time.sleep(15)
    x=dump("s8-afternext.xml"); print("AFTER_NEXT",str(texts(x))[:400],flush=True); shot("08-after-next.png")
    center(); time.sleep(5)
    x=dump("s9-controls2.xml"); print("CTRL2",str(texts(x))[:400],flush=True); shot("09-controls2.png")
    n=findid(x,"0255")
    print("PREVFOUND",bool(n),flush=True)
    if n:
        tap(n); time.sleep(15)
        x=dump("s10-afterprev.xml"); print("AFTER_PREV",str(texts(x))[:400],flush=True); shot("10-after-prev.png")
sh("adb logcat -d > logcat.txt")
print("DONE",flush=True)
