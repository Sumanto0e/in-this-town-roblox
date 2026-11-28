"""Step 1 (Fish Audio voice): word timings for a voice made as ONE take of the whole script.
python rt_voice_fish.py stories/<story>.json build/fish_raw.mp3 build
The Fish take has natural pauses but no word timings, so this finds the speech segments by loudness,
matches the long pauses (>= 0.28 s) to sentence ends in order (dynamic programming; a comma before a
capitalised word, like `said, Finally`, counts as a sentence end), snaps shorter pauses to commas, and
spreads the words inside each piece by their letter count. Then it shortens every pause (0.09 s after a
sentence, 0.05 s after a comma), speeds up only if the take is longer than the story's "seconds", and writes
build/vo.wav + build/words.json in the same shape rt_voice.py writes. make.py applies the pitch shift after."""
import sys, json, re, subprocess, numpy as np
story_path, mp3, build = sys.argv[1:4]
SR=48000; hop=int(0.01*SR)
story=json.load(open(story_path))
a=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",mp3,"-ac","1","-ar",str(SR),"-f","s16le","-"]),np.int16).astype(np.float32)/32768
n=len(a)//hop; e=np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2)) for i in range(n)])
thr=max(0.01,np.percentile(e,95)*0.06); v=e>thr
segs=[];s=None
for i,x in enumerate(list(v)+[False]):
    if x and s is None: s=i
    if not x and s is not None:
        if segs and s-segs[-1][1]<6: segs[-1][1]=i
        else: segs.append([s,i])
        s=None
segs=[q for q in segs if q[1]-q[0]>=4]
gaps=[(segs[k][1],segs[k+1][0]) for k in range(len(segs)-1)]  # frames
words=[]
for si,sh in enumerate(story["shots"]):
    for w in sh["line"].split():
        if re.sub(r"[^A-Za-z0-9']","",w): words.append([si,w])
N=len(words)
wt=np.array([len(re.sub(r"[^A-Za-z0-9]","",w))+1.5 for _,w in words])
cw=np.concatenate([[0],np.cumsum(wt)])/wt.sum()
def brk(w): return 2 if re.search(r"[.!?…]$",w) else (1 if re.search(r"[,;:]$",w) else 0)
cand=[i for i in range(N-1) if brk(words[i][1])]          # break after word i
S0,S1=segs[0][0],segs[-1][1]
def assign(gl, cands, lo_w, hi_w, lo_t, hi_t, must):
    """DP: map gaps gl (in time order) to subset of cands in order. cost = position error; skipping a must-cand costs 0.15"""
    G=len(gl); K=len(cands); INF=1e9
    span_w=cw[hi_w]-cw[lo_w]; span_t=hi_t-lo_t
    pw=[(cw[c+1]-cw[lo_w])/span_w for c in cands]
    pt=[((g[0]+g[1])/2-lo_t)/span_t for g in gl]
    D=np.full((G+1,K+1),INF); D[0,:]=0; B={}
    # D[g][k]: first g gaps assigned within first k cands
    for k in range(K+1):
        D[0][k]=sum(1.0 for c in cands[:k] if must(c))
    for g in range(1,G+1):
        for k in range(1,K+1):
            skip=D[g][k-1]+(1.0 if must(cands[k-1]) else 0)
            take=D[g-1][k-1]+abs(pw[k-1]-pt[g-1])
            if take<=skip: D[g][k]=take; B[g,k]=1
            else: D[g][k]=skip; B[g,k]=0
    res=[];g,k=G,K
    while g>0 and k>0:
        if B.get((g,k))==1: res.append((gl[g-1],cands[k-1])); g-=1
        k-=1
    return res[::-1]
big=[g for g in gaps if g[1]-g[0]>=28]
n_strong=sum(1 for c in range(N-1) if brk(words[c][1])==2 or (brk(words[c][1])==1 and words[c+1][1][0].isupper() and words[c+1][1]!="I"))
if story.get("pauses"):     # hand-picked: the start (s) of the pause after each sentence end, in order
    big=sorted({min(gaps,key=lambda g:abs(g[0]/100-p)) for p in story["pauses"]})
    print("using the",len(big),"pauses from the story json")
elif len(big)<n_strong*0.7:   # fast voices barely pause: take the n longest pauses instead (at least 0.08 s each)
    big=sorted(sorted([g for g in gaps if g[1]-g[0]>=8],key=lambda g:g[0]-g[1])[:n_strong])
    print("fast voice: using the",len(big),"longest pauses")
strong=lambda c: brk(words[c][1])==2 or (brk(words[c][1])==1 and c+1<N and words[c+1][1][0].isupper() and words[c+1][1] not in ("I",))
m1=assign(big,cand,0,N,S0,S1,strong)
for g,c in m1: print("  gap %.2f-%.2f after %r"%(g[0]/100,g[1]/100,words[c][1]))
anch=[(0,S0)]+[(c+1,g) for g,c in m1]+[(N,S1)]
# second level: inside each group, snap small gaps to remaining commas/periods
fine=[]
for (w0,t0),(w1,t1) in zip(anch,anch[1:]):
    T0=t0 if not isinstance(t0,tuple) else t0[1]; T1=t1 if not isinstance(t1,tuple) else t1[0]
    sub=[g for g in gaps if T0<g[0] and g[1]<T1 and g[1]-g[0]>=9]
    cs=[c for c in cand if w0<=c<w1-1]
    fine.append((w0,T0))
    if sub and cs:
        for g,c in assign(sub,cs,w0,w1,T0,T1,lambda c:False):
            fine.append((c+1,g[0],g[1]))
    fine.append((w1,T1,'end'))
# word times: within each piece interpolate by weight
starts=[0.0]*N; ends=[0.0]*N
pts=[]
for f in fine:
    pts.append(f)
# build piecewise list of (w_start, t_start, w_end, t_end)
pieces=[]; cur=None
for f in fine:
    if len(f)==2: cur=(f[0],f[1])
    elif f[-1]=='end': pieces.append((cur[0],cur[1],f[0],f[1])); cur=None
    else: pieces.append((cur[0],cur[1],f[0],f[1])); cur=(f[0],f[2])
for w0,t0,w1,t1 in pieces:
    if w1<=w0: continue
    c=np.concatenate([[0],np.cumsum(wt[w0:w1])])/wt[w0:w1].sum()*(t1-t0)+t0
    for q in range(w1-w0): starts[w0+q]=c[q]; ends[w0+q]=c[q+1]
# compact audio: sentence gaps 0.09, comma gaps 0.05, others 0.02 (or natural if shorter)
kind={}
for g,c in m1: kind[g]=brk(words[c][1])
for f in fine:
    if len(f)==3 and f[-1]!='end':
        for g in gaps:
            if g[0]==f[1]: kind[g]=brk(words[f[0]-1][1])
out=[];tmap=[];t=0.0
for k,(s0,s1) in enumerate(segs):
    lo=max(0,s0*hop-int(0.015*SR)); hi=min(len(a),s1*hop+int(0.03*SR))
    seg=a[lo:hi].copy(); f=int(0.006*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
    tmap.append((lo/SR,hi/SR,t)); out.append(seg); t+=len(seg)/SR
    if k<len(gaps):
        g=gaps[k]; nat=max(0,(g[1]-g[0])*0.01-0.045)
        p={2:0.09,1:0.05}.get(kind.get(g),min(0.02,nat))
        out.append(np.zeros(int(p*SR),np.float32)); t+=p
def remap(fr):
    x=fr*hop/SR
    for lo,hi,ts in tmap:
        if x<=hi: return ts+max(0,x-lo)
    return t
out=np.concatenate(out)
lead=story.get("lead",0.1); target=story.get("seconds",20)-story.get("tail",0.25)-lead
speed=max(1.0,(len(out)/SR)/target)
open(build+"/_c.raw","wb").write(out.astype(np.float32).tobytes())
subprocess.check_call(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i",build+"/_c.raw","-af",f"atempo={speed:.4f},adelay={int(lead*1000)}","-ar",str(SR),build+"/_t.wav"])
b=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",build+"/_t.wav","-f","f32le","-"]),np.float32); b=b/np.abs(b).max()*0.89
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-",build+"/vo.wav"],input=b.tobytes(),check=True)
W=[{"t0":round(remap(starts[i])/speed+lead,3),"t1":round(remap(ends[i])/speed+lead,3),"word":w,"shot":si} for i,(si,w) in enumerate(words)]
json.dump({"voice":"fish:Verity","rate":f"x{speed:.3f}","duration":len(b)/SR,"words":W},open(build+"/words.json","w"),indent=1)
print("big gaps",len(big),"matched",len(m1),"speed x%.3f dur %.2f"%(speed,len(b)/SR))
for si,sh in enumerate(story["shots"]):
    ws=[w for w in W if w["shot"]==si]; print(f"  {ws[0]['t0']:6.2f}-{ws[-1]['t1']:6.2f}  {sh['id']:8s} {sh['line']}")
