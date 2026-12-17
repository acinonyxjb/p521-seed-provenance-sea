import hashlib
p=2**521-1
M=(1<<48)-1
def stream(s,nbytes):
    X=((s<<16)|0x330E)&M; out=bytearray()
    while len(out)<nbytes:
        X=(0x5DEECE66D*X+0xB)&M; out.append(X>>40)
    return bytes(out)
def expand_c(seed):
    g=160; s=3; h=41
    H=hashlib.sha1(seed).digest(); W=int.from_bytes(H,'big')&((1<<h)-1); W&=~(1<<(h-1))
    z=int.from_bytes(seed,'big')
    for i in range(1,s+1): W=(W<<g)|int.from_bytes(hashlib.sha1(((z+i)%(1<<g)).to_bytes(20,'big')).digest(),'big')
    return W
def seeds(t=871002724,K=1136):
    st=stream(t,20*K); return [st[20*k:20*k+20] for k in range(K)]
def qr(c):  # is -27/c a square mod p  (b^2 = -27/c solvable)
    if c%p==0: return None
    return pow((-27*pow(c,-1,p))%p,(p-1)//2,p)==1
