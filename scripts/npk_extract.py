import argparse,json
from pathlib import Path
from common import ROOT,load_task,save
from nxpk_parser import read_header,read_entries,unpack_entry

def main():
    p=argparse.ArgumentParser(description='NXPK layout adapter; verify header and variant before use')
    p.add_argument('--game',required=True);p.add_argument('--source',required=True)
    p.add_argument('--max-entries',type=int,default=5000);p.add_argument('--max-gb',type=float,default=2)
    a=p.parse_args();load_task(a.game);source=Path(a.source).resolve(strict=True)
    output=ROOT/'work'/a.game/'raw'/('nxpk_'+source.stem);output.mkdir(parents=True,exist_ok=True)
    total=0;rows=[]
    with source.open('rb') as handle:
        header=read_header(handle)
        if header.entry_count>1000000:raise ValueError('entry count too large')
        if header.entry_encryption_mode:raise ValueError('encrypted index needs a version-specific adapter')
        if header.entry_offset+header.entry_count*28>source.stat().st_size:raise ValueError('index out of bounds')
        entries=read_entries(handle,header)
        for entry in entries[:a.max_entries]:
            row={'index':entry.index,'id':entry.id_hex,'flags':entry.flags}
            try:
                if entry.offset+entry.packed_size>source.stat().st_size:raise ValueError('entry out of bounds')
                if max(entry.raw_size,entry.packed_size)>256*1024**2:raise ValueError('entry exceeds 256 MiB bound')
                if total+entry.raw_size>a.max_gb*1024**3:raise ValueError('output byte budget reached')
                handle.seek(entry.offset);raw=unpack_entry(handle.read(entry.packed_size),entry)
                if len(raw)!=entry.raw_size:raise ValueError('unpacked length differs from header')
                dest=output/(str(entry.index)+'_'+entry.id_hex+'.bin');dest.write_bytes(raw)
                row.update(exported=dest.name,bytes=len(raw));total+=len(raw)
            except Exception as e:row['error']=str(e)
            rows.append(row)
    save(output/'extraction_index.json',{'source':str(source),'entry_count':header.entry_count,'processed':len(rows),'records':rows})
    print(json.dumps({'output':str(output),'processed':len(rows),'failed':sum('error' in r for r in rows)},ensure_ascii=False))

if __name__=='__main__':main()
