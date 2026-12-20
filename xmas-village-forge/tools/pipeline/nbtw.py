import struct, gzip
class B(int): pass
class F(float): pass
class IA(list): pass
class L(int): pass
class LA(list): pass
def _s(v): b=v.encode('utf-8'); return struct.pack('>H',len(b))+b
def tid(v):
    if isinstance(v,L): return 4
    if isinstance(v,B): return 1
    if isinstance(v,bool): return 1
    if isinstance(v,int): return 3
    if isinstance(v,LA): return 12
    if isinstance(v,F): return 5
    if isinstance(v,float): return 6
    if isinstance(v,str): return 8
    if isinstance(v,IA): return 11
    if isinstance(v,(list,tuple)): return 9
    if isinstance(v,dict): return 10
    raise TypeError(type(v))
def pay(v):
    t=tid(v)
    if t==1: return struct.pack('>b',int(v))
    if t==3: return struct.pack('>i',v)
    if t==4: return struct.pack('>q',v)
    if t==12: return struct.pack('>i',len(v))+b''.join(struct.pack('>q',x) for x in v)
    if t==5: return struct.pack('>f',v)
    if t==6: return struct.pack('>d',v)
    if t==8: return _s(v)
    if t==11: return struct.pack('>i',len(v))+b''.join(struct.pack('>i',x) for x in v)
    if t==9:
        if not v: return struct.pack('>bi',0,0)
        et=tid(v[0]); return struct.pack('>bi',et,len(v))+b''.join(pay(x) for x in v)
    if t==10: return b''.join(struct.pack('>b',tid(x))+_s(k)+pay(x) for k,x in v.items())+b'\x00'
def dumps(root): return struct.pack('>b',10)+_s('')+pay(root)
def save(path,root):
    with open(path,'wb') as raw, gzip.GzipFile(filename='',mode='wb',fileobj=raw,compresslevel=9,mtime=0) as f: f.write(dumps(root))
