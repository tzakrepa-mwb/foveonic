import glob,re,sys,numpy as np
V=("default","align","defringe"); spread={}; peak={}; err={}
for f in sorted(glob.glob(sys.argv[1]+"/text-*/*.txt")):
    n=f.replace("\\","/").split("/")[-1][:-4]; t=open(f,encoding="utf-8",errors="replace").read()
    for line in t.splitlines():
        v=line.split()[0] if line.split() else ""
        if v not in V: continue
        if "move" in line:
            z=[]
            for part in line.split(" | "):
                m=[float(x) for x in re.findall(r"move ([+-][\d.]+)",part)]; z.append(max(0,*m)-min(0,*m))
            spread[n,v]=z
        else: peak[n,v]=[float(x) for x in re.findall(r"([\d.]+)%",line)]
names=sorted({n for n,_ in spread}); print(len(names),"photos")
for n in names:
    print(f"{n:28}", " | ".join(" -> ".join(f"{spread[n,v][z]:.2f}" for v in V) for z in range(3)), " || mean peak", " -> ".join(f"{np.mean(peak[n,v]):.1f}%" for v in V))
print("median spread", " | ".join(" -> ".join(f"{np.median([spread[n,v][z] for n in names]):.3f}" for v in V) for z in range(3)))
print("median of mean peak", " -> ".join(f"{np.median([np.mean(peak[n,v]) for n in names]):.2f}" for v in V))
for v in V[1:]:
    print(v,"zones with a larger spread than off:",[(n,z,round(spread[n,"default"][z],3),round(spread[n,v][z],3)) for n in names for z in range(3) if spread[n,v][z]>spread[n,"default"][z]])
    print(v,"photos with a larger mean peak:",[n for n in names if np.mean(peak[n,v])>np.mean(peak[n,"default"])])
