import os,sys,hashlib,collections
root=sys.argv[1]; W=8
files=[]
for d in ['app','components','lib','workers']:
    for dp,_,fs in os.walk(os.path.join(root,d)):
        for f in fs:
            if f.endswith(('.ts','.tsx')): files.append(os.path.join(dp,f))
norm={}
for f in files:
    L=[l.strip() for l in open(f,encoding='utf-8')]
    norm[f]=[(i,l) for i,l in enumerate(L) if len(l)>3 and not l.startswith(('import','//','*','/*','}','{',')','];','});','</'))]
idx=collections.defaultdict(list)
for f,L in norm.items():
    for k in range(len(L)-W+1):
        h=hashlib.md5('\n'.join(l for _,l in L[k:k+W]).encode()).hexdigest()
        idx[h].append((f,k))
dupl=collections.defaultdict(set); pairs=collections.Counter()
for h,occ in idx.items():
    if len(occ)>1:
        for f,k in occ:
            for j in range(W): dupl[f].add(k+j)
        fs=sorted(set(f for f,_ in occ))
        for a in range(len(fs)):
            for b in range(a+1,len(fs)): pairs[(fs[a],fs[b])]+=1
tot=sum(len(L) for L in norm.values()); dup=sum(len(s) for s in dupl.values())
print(f"significant lines {tot}, duplicated (>= {W}-line windows) {dup} = {100*dup/tot:.1f}%")
for (a,b),c in pairs.most_common(15): print(c, a.replace(root+'/',''), '<->', b.replace(root+'/',''))
print('-- intra-file top')
for f,s in sorted(dupl.items(),key=lambda x:-len(x[1]))[:10]: print(len(s), f.replace(root+'/',''))
