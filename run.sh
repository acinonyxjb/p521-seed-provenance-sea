#!/bin/bash
# usage: run.sh k b2  -> prints "k n isprime(n) isprime(twist) b"
k=$1; b2=$2
echo "p=2^521-1; b2=$b2; b=lift(sqrt(Mod(b2,p))); E=ellinit([-3,b],p); N=ellcard(E); T=2*p+2-N; print($k,\" \",N,\" \",isprime(N),\" \",isprime(T),\" \",b)" | gp -q -s ${GPSTACK:-256M} 2>&1
