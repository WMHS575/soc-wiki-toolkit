from __future__ import annotations
import argparse,importlib,importlib.metadata as metadata,json,os,platform,subprocess,sys
from common import ROOT,save,resource_policy

def main():
    p=argparse.ArgumentParser();p.add_argument('--save',action='store_true');a=p.parse_args()
    modules={}
    for name in ('fastapi','uvicorn','yaml','markdown','bs4','UnityPy','dnfile','dncil','psutil','PIL','lz4','zstandard','xdis','capstone'):
        try:importlib.import_module(name);modules[name]='ok'
        except Exception as e:modules[name]=str(e)
    manifest=json.loads((ROOT/'TOOLS.json').read_text(encoding='utf-8'))
    desktop_path=next(tool['path'] for tool in manifest['tools'] if tool['name']=='.NET WindowsDesktop Runtime')
    tool_paths={'dotnet':'runtime/dotnet/dotnet.exe','Ue4Export':'tools/Ue4Export/Ue4Export.dll',
        'ILSpy':'tools/ilspy/ilspycmd.dll','FModel':'tools/FModel/FModel.exe',
        'repak':'tools/repak/repak.exe','Cpp2IL':'tools/cpp2il/Cpp2IL.exe','umodel':'tools/umodel/umodel.exe',
        'WindowsDesktop':desktop_path}
    binaries={k:(ROOT/v).is_file() for k,v in tool_paths.items()}
    probes={}
    env=os.environ.copy();env['DOTNET_ROOT']=str(ROOT/'runtime/dotnet');env['DOTNET_PROCESSOR_COUNT']='2'
    for name,argv in {
        'dotnet':[str(ROOT/tool_paths['dotnet']),'--list-runtimes'],
        'Ue4Export':[str(ROOT/tool_paths['dotnet']),str(ROOT/tool_paths['Ue4Export'])],
        'ILSpy':[str(ROOT/tool_paths['dotnet']),str(ROOT/tool_paths['ILSpy']),'--version'],
        'repak':[str(ROOT/tool_paths['repak']),'--version'],
        'Cpp2IL':[str(ROOT/tool_paths['Cpp2IL']),'--version'],
        'umodel':[str(ROOT/tool_paths['umodel']),'-version'],
    }.items():
        try:
            r=subprocess.run(argv,env=env,cwd=ROOT,capture_output=True,text=True,errors='replace',timeout=30)
            output=(r.stdout+r.stderr)[:2400]
            probes[name]={'exit_code':r.returncode,'output':output,'ok':('Usage:' in output if name=='Ue4Export' else r.returncode==0)}
        except Exception as e:probes[name]={'ok':False,'error':str(e)}
    report={'python':sys.version,'executable':str(sys.executable),'platform':platform.platform(),
        'modules':modules,'binaries':binaries,'probes':probes,'resource_policy':resource_policy(),
        'pass':all(v=='ok' for v in modules.values()) and all(binaries.values()) and all(v['ok'] for v in probes.values())}
    if a.save:save(ROOT/'output/doctor.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if report['pass'] else 1

if __name__=='__main__':raise SystemExit(main())
