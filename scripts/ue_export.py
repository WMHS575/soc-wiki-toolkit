from __future__ import annotations
import argparse, os, subprocess
from pathlib import Path
from common import ROOT, load_task, resource_policy

def main():
    p=argparse.ArgumentParser(description='UE export wrapper using bundled .NET; creates a new output directory')
    p.add_argument('--game',required=True);p.add_argument('--paks',required=True)
    p.add_argument('--engine',required=True);p.add_argument('--assets',required=True)
    p.add_argument('--mappings');p.add_argument('--key-file');p.add_argument('--pass-name',default='ue_export')
    a=p.parse_args();load_task(a.game)
    from common import slug
    slug(a.pass_name)
    policy=resource_policy()
    if policy['pause_heavy_work']:p.error('available memory below resource schedule')
    output=ROOT/'work'/a.game/'raw'/a.pass_name
    if output.exists():p.error('choose a fresh --pass-name; exporter can clear existing output')
    if not Path(a.paks).is_dir() or not Path(a.assets).is_file():p.error('paks directory and asset list must exist')
    env=os.environ.copy();env['DOTNET_ROOT']=str(ROOT/'runtime/dotnet')
    env['DOTNET_PROCESSOR_COUNT']=str(max(1,min(2,policy['recommended_max_workers'])))
    argv=[str(ROOT/'runtime/dotnet/dotnet.exe'),str(ROOT/'tools/Ue4Export/Ue4Export.dll'),
          a.paks,a.engine,a.assets,str(output),'--mix-output']
    if a.mappings:argv+=['--mappings',a.mappings]
    if a.key_file:argv+=['--key',Path(a.key_file).read_text().strip()]
    log=ROOT/'work'/a.game/'logs'/(a.pass_name+'.log');log.parent.mkdir(parents=True,exist_ok=True)
    with log.open('w',encoding='utf-8') as handle:
        result=subprocess.run(argv,env=env,stdout=handle,stderr=subprocess.STDOUT,check=False)
    print('exit_code='+str(result.returncode)+'; output='+str(output)+'; log='+str(log))
    raise SystemExit(result.returncode)

if __name__=='__main__':main()
