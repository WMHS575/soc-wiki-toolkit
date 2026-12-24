from __future__ import annotations
import argparse, hashlib, json, shutil, struct, zipfile
from pathlib import Path
from common import ROOT, load_task, safe_target, save, resource_policy

def archive(source, output, pattern, max_bytes):
    import fnmatch
    rows, total = [], 0
    with zipfile.ZipFile(source) as z:
        for info in z.infolist():
            if info.is_dir() or not fnmatch.fnmatch(info.filename, pattern): continue
            dest = safe_target(output, info.filename)
            if info.file_size + total > max_bytes: raise ValueError('archive extraction byte budget exceeded; narrow --pattern')
            if ((info.external_attr >> 16) & 0o170000) == 0o120000: raise ValueError('archive symlink rejected')
            dest.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, dest.open('wb') as dst: shutil.copyfileobj(src,dst,1024*1024)
            total += info.file_size
            rows.append({'path': info.filename,'bytes': info.file_size})
    return rows

def unity(source, output, max_objects):
    import UnityPy
    env = UnityPy.load(str(source))
    rows = []
    for obj in env.objects:
        if len(rows) >= max_objects: break
        row = {'path_id': obj.path_id,'type': obj.type.name,'source': str(source)}
        ident = hashlib.sha256((str(obj.assets_file.name) + ':' + str(obj.path_id)).encode()).hexdigest()[:20]
        try:
            if obj.type.name == 'Texture2D':
                data = obj.read(); dest = output / (ident + '.png'); data.image.save(dest)
                row.update(name=data.m_Name, exported=dest.name)
            elif obj.type.name == 'Sprite':
                data = obj.read(); dest = output / (ident + '.png'); data.image.save(dest)
                row.update(name=data.m_Name, exported=dest.name)
            elif obj.type.name == 'TextAsset':
                data = obj.read(); dest = output / (ident + '.txt')
                content = data.m_Script
                dest.write_bytes(content if isinstance(content,bytes) else content.encode('utf-8',errors='surrogateescape'))
                row.update(name=data.m_Name,exported=dest.name)
            elif obj.type.name in {'MonoBehaviour','MonoScript','GameObject'}:
                tree = obj.read_typetree()
                save(output / (ident + '.json'), tree)
                row.update(name=tree.get('m_Name',''),exported=ident+'.json')
        except Exception as e: row['error'] = str(e)[:800]
        rows.append(row)
    return rows

def pck(source, output, pattern, max_bytes):
    import fnmatch
    rows, total = [], 0
    with source.open('rb') as f:
        if f.read(4) != b'GDPC': raise ValueError('standalone GDPC package required; embedded/encrypted needs version-specific adapter')
        version,major,minor,patch = struct.unpack('<4I',f.read(16))
        if version == 2:
            flags,base = struct.unpack('<IQ',f.read(12))
            if flags & 1: raise ValueError('encrypted PCK directory is unsupported')
            f.read(64)
        elif version == 1:
            flags,base = 0,0; f.read(64)
        else: raise ValueError('PCK version requires an adapter: '+str(version))
        count = struct.unpack('<I',f.read(4))[0]
        if count > 1000000: raise ValueError('invalid PCK entry count')
        records = []
        for _ in range(count):
            length = struct.unpack('<I',f.read(4))[0]
            if length > 65536: raise ValueError('invalid PCK path length')
            name = f.read(length).rstrip(b'\x00').decode('utf-8')
            offset,size = struct.unpack('<QQ',f.read(16)); digest=f.read(16)
            entry_flags = struct.unpack('<I',f.read(4))[0] if version==2 else 0
            records.append((name,offset+base,size,digest,entry_flags))
        for name,offset,size,digest,entry_flags in records:
            if not fnmatch.fnmatch(name,pattern): continue
            if entry_flags & 1: raise ValueError('encrypted PCK entry')
            if entry_flags & 2: continue
            if offset+size > source.stat().st_size: raise ValueError('PCK entry is out of bounds')
            if total+size > max_bytes: raise ValueError('PCK byte budget exceeded')
            dest=safe_target(output,name.removeprefix('res://'));dest.parent.mkdir(parents=True,exist_ok=True)
            f.seek(offset); remaining=size; checksum=hashlib.md5()
            with dest.open('wb') as out:
                while remaining:
                    chunk=f.read(min(1024*1024,remaining))
                    if not chunk: raise ValueError('truncated PCK entry')
                    out.write(chunk);checksum.update(chunk);remaining-=len(chunk)
            if digest != b'\x00'*16 and checksum.digest()!=digest: raise ValueError('PCK checksum mismatch')
            total+=size;rows.append({'path':name,'bytes':size})
    return rows

def main():
    p=argparse.ArgumentParser(description='Bounded extraction, one source file at a time')
    p.add_argument('--game',required=True);p.add_argument('--source',required=True)
    p.add_argument('--route',choices=['zip','unity','pck','copy'],required=True)
    p.add_argument('--pattern',default='*');p.add_argument('--max-gb',type=float,default=2)
    p.add_argument('--max-objects',type=int,default=100000)
    a=p.parse_args();task=load_task(a.game)
    source=Path(a.source).resolve(strict=True)
    if not source.is_file(): p.error('select one file, not an entire game directory')
    policy=resource_policy()
    if policy['pause_heavy_work']: p.error('available memory below resource schedule; retry after load falls')
    output=ROOT/'work'/a.game/'raw'/(source.stem+'_'+hashlib.sha256(str(source).encode()).hexdigest()[:8])
    output.mkdir(parents=True,exist_ok=True)
    if a.route=='zip': rows=archive(source,output,a.pattern,int(a.max_gb*1024**3))
    elif a.route=='unity': rows=unity(source,output,a.max_objects)
    elif a.route=='pck': rows=pck(source,output,a.pattern,int(a.max_gb*1024**3))
    else:
        if source.stat().st_size > a.max_gb*1024**3: p.error('source exceeds copy budget')
        shutil.copy2(source,output/source.name);rows=[{'path':source.name,'bytes':source.stat().st_size}]
    save(output/'extraction_index.json',{'source':str(source),'route':a.route,'objects_or_files':len(rows),'failed':sum('error' in r for r in rows),'records':rows})
    print(json.dumps({'output':str(output),'count':len(rows),'failed':sum('error' in r for r in rows)},ensure_ascii=False))

if __name__=='__main__': main()
