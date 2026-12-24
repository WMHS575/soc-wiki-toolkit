import struct,json
from pathlib import Path

class BinDict:
    def __init__(self,b):
        self.b=b;self.cache={};self.node_count=0;self.compound_keys=[]
        n=struct.unpack_from('<I',b)[0]
        if n>1000000:raise ValueError('invalid string count')
        offsets=struct.unpack_from('<'+str(n+1)+'I',b,4)
        start=4+4*(n+1)
        self.strings=[]
        for i in range(n):
            raw=b[start+offsets[i]:start+offsets[i+1]]
            try: value=raw.decode('utf8')
            except UnicodeDecodeError:value=raw.decode('gb18030','replace')
            self.strings.append(value)
        self.base=start+offsets[-1]
        self.root=self.base+struct.unpack_from('<i',b,self.base)[0]
    def var(self,p):
        v=0
        for shift in range(0,70,7):
            c=self.b[p];p+=1;v|=(c&127)<<shift
            if c<128:return v,p
        raise ValueError('bad varint')
    def read(self,p,tag=0,depth=0):
        if depth>100:raise ValueError('recursion too deep')
        start=p;key=(p,tag)
        if key in self.cache:return self.cache[key]
        if not tag:tag=self.b[p];p+=1
        t=tag&15;flags=tag&240;self.node_count+=1
        if t==1:
            v,p=self.var(p)
            if flags==16:v=(v>>1)^-(v&1)
        elif t==2:
            fmt,n=('<f',4) if flags==16 else ('<d',8)
            assert flags in [16,32],(p,tag)
            v=struct.unpack_from(fmt,self.b,p)[0];p+=n
        elif t==3:v=bool(self.b[p]);p+=1
        elif t==4:v=None
        elif t==5:
            idx,p=self.var(p);v=self.strings[idx]
        elif t==11:
            offset,p=self.var(p);v,_=self.read(self.base+offset,depth=depth+1)
        elif t==9:
            n,p=self.var(p);optional,p=self.var(p);fields=[]
            assert n<100000
            for i in range(n):
                idx,p=self.var(p);ft=self.b[p];p+=1;fields.append((self.strings[idx],ft))
            v={'__struct__':fields,'optional':optional}
        elif t==6:
            v={}
            if flags&128:
                offset,p=self.var(p);s,_=self.read(self.base+offset,9,depth+1)
                masklen=(s['optional']+7)//8
                if flags&64:
                    offset,p=self.var(p);mask=self.b[self.base+offset:self.base+offset+masklen]
                else:mask=self.b[p:p+masklen];p+=masklen
                for i,(name,ft) in enumerate(s['__struct__']):
                    if i<s['optional'] and not mask[i//8]&(1<<(i%8)):continue
                    value,p=self.read(p,ft,depth+1);v[name]=value
            else:
                kt=vt=0
                if flags&16:kt=self.b[p];p+=1
                if flags&32:vt=self.b[p];p+=1
                n,p=self.var(p);assert n<1000000
                for _ in range(n):
                    if flags&64:
                        offset=struct.unpack_from('<I',self.b,p+4)[0];p+=8;q=self.base+offset
                        k,q=self.read(q,kt,depth+1);value,q=self.read(q,vt,depth+1)
                    else:k,p=self.read(p,kt,depth+1);value,p=self.read(p,vt,depth+1)
                    if isinstance(k,(list,dict)):
                        original=k
                        k='@bindict_key:'+json.dumps(original,ensure_ascii=False,sort_keys=True,separators=(',',':'))
                        self.compound_keys.append({'serialized':k,'original':original,'offset':start})
                    assert k not in v,('duplicate',k,start)
                    v[k]=value
        elif t in [7,8]:
            et=0
            if flags&32:et=self.b[p];p+=1
            n,p=self.var(p);assert n<1000000
            v=[]
            for _ in range(n):
                if flags&64:
                    if t==8:p+=4
                    offset=struct.unpack_from('<I',self.b,p)[0];p+=4
                    value,_=self.read(self.base+offset,et,depth+1)
                else:value,p=self.read(p,et,depth+1)
                v.append(value)
        else:raise ValueError(f'unknown tag {tag:02x} at {start:#x}')
        self.cache[key]=(v,p)
        return v,p
    def parse(self):
        v,end=self.read(self.root)
        return v


if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Static BinDict layout adapter; confirm variant first')
    parser.add_argument('source');parser.add_argument('output');args=parser.parse_args()
    value=BinDict(Path(args.source).read_bytes()).parse()
    Path(args.output).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
