import argparse,json,struct
from pathlib import Path
from common import ROOT,load_task,save

def main():
    p=argparse.ArgumentParser(description='MPK indexed-container adapter; exports raw bytes, not decoded content')
    p.add_argument('--game',required=True);p.add_argument('--index',required=True)
    p.add_argument('--data',action='append',required=True,help='index=path, repeatable (for example 0=D:\\Game\\Resources.mpk)')
    p.add_argument('--max-entries',type=int,default=5000);p.add_argument('--max-gb',type=float,default=2)
    a=p.parse_args();load_task(a.game);index=Path(a.index).resolve(strict=True)
    handles={};rows=[];total=0
    output=ROOT/'work'/a.game/'raw'/('mpk_'+index.stem);output.mkdir(parents=True,exist_ok=True)
    try:
        for value in a.data:
            key,path=value.split('=',1);handles[int(key)]=Path(path).open('rb')
        with index.open('rb') as f:
            version,count=struct.unpack('<II',f.read(8))
            if version not in (3,4):raise ValueError('unknown MPK index version; inspect before adapting')
            stride=24 if version==4 else 20
            if count>1000000 or 8+count*stride>index.stat().st_size:raise ValueError('index length does not match count')
            for i in range(min(count,a.max_entries)):
                key,offset,size,flags=struct.unpack('<QQII' if version==4 else '<QIII',f.read(stride))
                bank=flags>>1;row={'index':i,'key':f'{key:016x}','offset':offset,'size':size,'flags':flags,'bank':bank}
                try:
                    handle=handles[bank]
                    if size>256*1024**2 or total+size>a.max_gb*1024**3:raise ValueError('output byte budget exceeded')
                    handle.seek(0,2)
                    if offset+size>handle.tell():raise ValueError('data entry out of bounds')
                    handle.seek(offset);data=handle.read(size)
                    dest=output/(str(i)+'_'+row['key']+'.bin');dest.write_bytes(data)
                    row.update(exported=dest.name,magic=data[:16].hex());total+=size
                except Exception as e:row['error']=str(e)
                rows.append(row)
    finally:
        for handle in handles.values():handle.close()
    save(output/'extraction_index.json',{'index':str(index),'version':version,'entry_count':count,'records':rows,'decoded':False})
    print(json.dumps({'output':str(output),'count':len(rows),'failed':sum('error' in r for r in rows)},ensure_ascii=False))

if __name__=='__main__':main()
