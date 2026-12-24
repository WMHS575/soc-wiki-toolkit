from __future__ import annotations
import hashlib,json,os,shutil,struct,subprocess,sys,tempfile,uuid,zipfile
from pathlib import Path
from common import ROOT

def main():
    game='selftest-'+uuid.uuid4().hex[:12]
    cleanup=[ROOT/'work'/game,ROOT/'site/wiki/games'/game,ROOT/'site/wiki/media'/game,
        ROOT/'configs/games'/(game+'.yaml'),ROOT/'configs/wiki/references'/(game+'.yaml'),
        ROOT/'configs/wiki/directory_layouts'/(game+'.yaml')]
    checks={}
    def run(*args):
        r=subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True,text=True,errors='replace',timeout=60)
        if r.returncode:raise RuntimeError(r.stdout+r.stderr)
        return r.stdout
    try:
        with tempfile.TemporaryDirectory(prefix='game kit 中文 spaces ') as temp:
            install=Path(temp)
            archive=install/'payload.zip'
            with zipfile.ZipFile(archive,'w') as z:z.writestr('data/items.json','{"id":"sample","value":7}')
            run('scripts/intake.py','--name','合成测试','--slug',game,'--path',str(install));checks['intake_unicode_spaces']=True
            run('scripts/extract.py','--game',game,'--source',str(archive),'--route','zip')
            checks['zip_extract']=any((ROOT/'work'/game/'raw').rglob('items.json'))
            pak_source=install/'pak source';pak_source.mkdir()
            (pak_source/'sample.json').write_text('{"synthetic":7}',encoding='utf-8')
            pak=install/'sample.pak'
            for argv in [
                [str(ROOT/'tools/repak/repak.exe'),'pack',str(pak_source),str(pak),'--compression','Zlib'],
                [str(ROOT/'tools/repak/repak.exe'),'list',str(pak)],
                [str(ROOT/'tools/repak/repak.exe'),'unpack',str(pak),'--output',str(install/'pak unpack')],
            ]:
                result=subprocess.run(argv,capture_output=True,text=True,errors='replace',timeout=30)
                if result.returncode:raise RuntimeError(result.stdout+result.stderr)
            checks['unreal_pak_zlib_container']=(install/'pak unpack/sample.json').read_text(encoding='utf-8')=='{"synthetic":7}'
            bad=install/'bad.zip'
            with zipfile.ZipFile(bad,'w') as z:z.writestr('../../escape.txt','bad')
            from extract import archive as extract_zip
            try:extract_zip(bad,install/'out','*',10000);checks['archive_traversal_rejected']=False
            except ValueError:checks['archive_traversal_rejected']=True
            payload=b'{"value":7}'
            name=b'res://data.json';name+=b'\0'*((-len(name))%4)
            header=b'GDPC'+struct.pack('<4I',2,4,2,0)+struct.pack('<IQ',0,0)+b'\0'*64+struct.pack('<I',1)
            offset=len(header)+4+len(name)+8+8+16+4
            pck=install/'sample.pck'
            pck.write_bytes(header+struct.pack('<I',len(name))+name+struct.pack('<QQ',offset,len(payload))+hashlib.md5(payload).digest()+struct.pack('<I',0)+payload)
            run('scripts/extract.py','--game',game,'--source',str(pck),'--route','pck')
            checks['pck_v2_extract']=any((ROOT/'work'/game/'raw').rglob('data.json'))
            npk=install/'sample.npk'
            npk.write_bytes(struct.pack('<4sIIIII',b'NXPK',1,0,0,0,24)+struct.pack('<7I',1,52,len(payload),len(payload),0,0,0)+payload)
            run('scripts/npk_extract.py','--game',game,'--source',str(npk))
            checks['nxpk_raw_variant']=(ROOT/'work'/game/'raw/nxpk_sample/0_00000001.bin').read_bytes()==payload
            mpk=install/'Resources.mpk';mpk.write_bytes(payload)
            info=install/'Resources.mpkinfo';info.write_bytes(struct.pack('<II',4,1)+struct.pack('<QQII',1,0,len(payload),0))
            run('scripts/mpk_extract.py','--game',game,'--index',str(info),'--data','0='+str(mpk))
            checks['mpk_index_v4']=(ROOT/'work'/game/'raw/mpk_Resources/0_0000000000000001.bin').read_bytes()==payload
            from PIL import Image
            media=ROOT/'site/wiki/media'/game;media.mkdir(parents=True,exist_ok=True)
            Image.new('RGB',(32,32),'#3366cc').save(media/'icon.png')
            wiki=ROOT/'site/wiki/games'/game;wiki.mkdir(parents=True,exist_ok=True)
            for name,title,kind,body in [
                ('overview','合成测试总览','overview','[物品索引](items/index.md)'),
                ('systems','合成测试系统','system','仅供验证工作流的合成内容。'),
                ('items/index','合成测试物品索引','index','[合成条目](sample.md)'),
                ('items/sample','合成条目','detail','![图标](/wiki-files/media/'+game+'/icon.png)\n\n| 属性 | 值 |\n|---|---|\n| 测试值 | 7 |\n\n{{cite:local_build}}'),
                ('references','合成测试参考来源','references','{{reference_list}}')]:
                target=wiki/(name+'.md');target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text('---\ntitle: '+title+'\npage_type: '+kind+'\nnav_group: 测试目录\nstatus: verified\n---\n# '+title+'\n\n'+body+'\n',encoding='utf-8')
            ref=ROOT/'configs/wiki/references'/(game+'.yaml');ref.parent.mkdir(parents=True,exist_ok=True)
            ref.write_text('sources:\n  - key: local_build\n    title: 临时合成数据\n',encoding='utf-8')
            run('scripts/publish.py','--game',game)
            run('scripts/check_delivery.py','--game',game);checks['publish_links_media_citations']=True
            from fastapi.testclient import TestClient
            from portal import app
            with TestClient(app) as client:
                checks['home_api']=any(g['slug']==game for g in client.get('/wiki-data/home').json()['games'])
                detail=client.get('/wiki-data/page/'+game+'/items/sample').json()
                checks['table_media_render']='<table>' in detail['content_html'] and '/wiki-files/media/' in detail['content_html']
                checks['search_api']=bool(client.get('/wiki-data/search',params={'q':'合成条目','game_slug':game}).json()['results'])
                checks['media_api']=client.get('/wiki-files/media/'+game+'/icon.png').status_code==200
                checks['wiki_shell']=client.get('/wiki/game/'+game).status_code==200
                checks['work_not_exposed']=client.get('/wiki-files/../../work/'+game+'/task.json').status_code==404
            # Unknown references and broken links must fail, not be counted as success.
            with (wiki/'items/sample.md').open('a',encoding='utf-8') as f:f.write('\n{{cite:missing}}\n[坏链接](missing.md)\n')
            from check_delivery import check
            checks['broken_source_and_link_detection']=len(check(game)['errors'])>=2
    finally:
        for path in cleanup:
            if not path.resolve().is_relative_to(ROOT.resolve()):
                raise RuntimeError('refusing cleanup outside toolkit workspace')
            if path.is_dir():shutil.rmtree(path)
            elif path.exists():path.unlink()
        for name in ['manifest.json','frontstage_catalog.json','frontstage_search_index.json']:
            path=ROOT/'site/wiki'/name
            if path.exists():path.unlink()
        payload=ROOT/'site/wiki/frontstage_game_payloads'/(game+'.json')
        if payload.exists():payload.unlink()
        # Rebuild indexes from actual surviving content after the test.
        run('scripts/publish.py')
    result={'pass':all(checks.values()),'checks':checks,'synthetic_only':True,'scope':'environment and pipeline; not real-game extraction completeness'}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result['pass'] else 1

if __name__=='__main__':raise SystemExit(main())
