#!/usr/bin/env python3
"""
소스명   : tool_cfg_size_cmp_0204.py
분류     : 계획 도구(0204_020 단위 10)
모듈명   : 설정 JSON 형식별 크기·LittleFS 블록 비교
기능 요약:
  - 폴더 안 *.json을 압축 JSON · MessagePack · deflate(zlib 9)로 바꿨을 때의 바이트와 4 KB 블록 수를 표로 출력
  - MessagePack은 표준 라이브러리만으로 크기를 계산하는 최소 인코더(외부 패키지 불필요)
  - 파일 내용은 출력하지 않는다(cfg_system 등에 키 항목이 있음)
사용:
  PYTHONIOENCODING=utf-8 python src/v0204/impl_plan/0204_020/tools/tool_cfg_size_cmp_0204.py src/v0204/fe/dist/json
관련 문서: 0204_020_10_prd_03.md §4.2.6 · DEC-020-10-24
"""
import json, os, struct, sys, zlib
def mp(o):
    if o is None: return b"\xc0"
    if o is True: return b"\xc3"
    if o is False: return b"\xc2"
    if isinstance(o,int):
        if 0<=o<128: return bytes([o])
        if -32<=o<0: return struct.pack("b",o)
        for f,lo,hi,c in ((">B",0,255,0xcc),(">H",0,65535,0xcd),(">I",0,2**32-1,0xce),(">b",-128,127,0xd0),(">h",-32768,32767,0xd1),(">i",-2**31,2**31-1,0xd2)):
            if lo<=o<=hi: return bytes([c])+struct.pack(f,o)
        return b"\xd3"+struct.pack(">q",o)
    if isinstance(o,float):
        f32=struct.unpack(">f",struct.pack(">f",o))[0]
        return (b"\xca"+struct.pack(">f",o)) if abs(f32-o)<1e-6*max(1,abs(o)) else (b"\xcb"+struct.pack(">d",o))
    if isinstance(o,str):
        b=o.encode(); n=len(b)
        return (bytes([0xa0|n]) if n<32 else b"\xd9"+bytes([n]) if n<256 else b"\xda"+struct.pack(">H",n))+b
    if isinstance(o,list):
        n=len(o); h=bytes([0x90|n]) if n<16 else b"\xdc"+struct.pack(">H",n)
        return h+b"".join(mp(x) for x in o)
    if isinstance(o,dict):
        n=len(o); h=bytes([0x80|n]) if n<16 else b"\xde"+struct.pack(">H",n)
        return h+b"".join(mp(k)+mp(v) for k,v in o.items())
    raise TypeError(type(o))
B=4096; blk=lambda n: max(1,-(-n//B))
d=sys.argv[1]; T=[0]*8
print(f"{'파일':28s} {'압축JSON':>8s} {'블록':>3s} | {'MsgPack':>7s} {'블록':>3s} | {'deflate':>7s} {'블록':>3s}")
for f in sorted(os.listdir(d)):
    if not f.endswith(".json"): continue
    raw=open(os.path.join(d,f),"rb").read(); o=json.loads(raw)
    j=len(json.dumps(o,ensure_ascii=False,separators=(",",":")).encode()); m=len(mp(o)); z=len(zlib.compress(raw,9))
    print(f"{f:28s} {j:8,} {blk(j):3d} | {m:7,} {blk(m):3d} | {z:7,} {blk(z):3d}")
    for i,v in enumerate((j,blk(j),m,blk(m),z,blk(z))): T[i]+=v
print(f"{'합계':28s} {T[0]:8,} {T[1]:3d} | {T[2]:7,} {T[3]:3d} | {T[4]:7,} {T[5]:3d}")
print(f"MsgPack 크기 비율 {T[2]/T[0]:.0%}, deflate 비율 {T[4]/T[0]:.0%}")
