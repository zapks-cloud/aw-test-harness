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
def center(x=None):
    xx = x if x else dump("cx.xml")
    ns=nodes(xx)
    if ns:
        b=bounds(ns[0])
        if b and b[2]-b[0]>200 and b[3]-b[1]>200:
            cx=(b[0]+b[2])//2; cy=(b[1]+b[3])//2
            sh("adb shell input tap %d %d"%(cx,cy)); print("CENTERTAP",cx,cy,flush=True); return
    sh("adb shell input tap 540 1170"); print("CENTERTAP fallback",flush=True)

def dump_clickables(x):
    out=[]
    for n in nodes(x):
        if 'clickable="true"' not in n: continue
        b=bounds(n)
        if not b: continue
        rid=re.search(r'resource-id="([^"]*)"',n)
        dsc=re.search(r'content-desc="([^"]*)"',n)
        tx=re.search(r'text="([^"]*)"',n)
        out.append((rid.group(1) if rid else '', dsc.group(1) if dsc else '', tx.group(1) if tx else '', b))
    return out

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
def choose_for(x,label):
    t=find(x,label)
    if not t: return None
    b=bounds(t)
    if not b: return None
    cy=(b[1]+b[3])//2
    best=None
    for nn in nodes(x):
        if 'clickable="true"' not in nn: continue
        if 'server_choose_btn' not in nn: continue
        bb=bounds(nn)
        if not bb: continue
        cc=(bb[1]+bb[3])//2
        if abs(cc-cy)<90:
            if best is None or abs(cc-cy)<best[0]: best=(abs(cc-cy),nn)
    return best[1] if best else None
n=choose_for(x,"سيرفر: PD")
print("SERVERPICK",bool(n),flush=True)
if n is None:
    n=choose_for(x,"سيرفر: MF2")
if n is None:
    for nn in nodes(x):
        if 'clickable="true"' in nn and 'server_choose_btn' in nn:
            n=nn; break
if n: tap(n); time.sleep(28)
sh("adb shell settings put system accelerometer_rotation 0")
sh("adb shell settings put system user_rotation 0")
time.sleep(4)
sz=sh("adb shell wm size").stdout
m=re.search(r"(\d+)x(\d+)",sz); W,H=int(m.group(1)),int(m.group(2)); print("SIZE",W,H,flush=True)
def ctr(): sh("adb shell input tap %d %d"%(W//2,H//2)); print("CTR",W//2,H//2,flush=True)
def show(tag,shotname):
    ctr(); time.sleep(4.0); ctr(); time.sleep(0.4)
    shot(shotname)
    d=dump(tag+".xml"); print(tag,"TEXTS",str(texts(d))[:300],flush=True)
    ms=sh("adb shell dumpsys media_session").stdout
    lines=[l.strip() for l in ms.split("\n") if "metadata" in l.lower() or "state=PlaybackState" in l]
    print(tag,"MEDIA",(" | ".join(lines))[:400],flush=True)
    return d
x=dump("s6-player0.xml"); print("PLAYER0",str(texts(x))[:300],flush=True); shot("06-player0.png")
d1=show("p1","07-controls.png")
open("player_controls_dump.xml","w",encoding="utf-8").write(d1)
for n in nodes(d1):
    b=bounds(n)
    if not b: continue
    rid=re.search(r'resource-id="([^"]*)"',n); cd=re.search(r'content-desc="([^"]*)"',n)
    r=rid.group(1) if rid else ""; c=cd.group(1) if cd else ""
    if (r or c) and b[0] < W*0.4: print("LEFTNODE",b,r,c,flush=True)
nx=findid(d1,"024c"); pv=findid(d1,"0255"); print("NEXTID",bool(nx),"PREVID",bool(pv),flush=True)
def press(node,tag,ry):
    ctr(); time.sleep(4.0); ctr(); time.sleep(0.4)
    if node:
        print("PRESS_ID",tag,flush=True); tap(node)
    else:
        px,py=int(0.091*W),int(ry*H)
        sh("adb shell input tap %d %d"%(px,py)); print("PRESS_RATIO",tag,px,py,flush=True)
press(nx,"NEXT",0.378); time.sleep(11)
d2=show("p2","08-after-next.png")
press(pv,"PREV",0.652); time.sleep(11)
d3=show("p3","09-after-prev.png")
sh("adb logcat -d > logcat.txt")
print("SRV",sh("grep -i 'utils.Srv' logcat.txt | head -15").stdout[:800],flush=True)
print("DONE",flush=True)
