from __future__ import annotations
import argparse,json,re
from urllib.parse import urlsplit,unquote,parse_qs
from pathlib import Path
from common import ROOT,save,slug
from portal import discover,render,directory_sections,references,read_yaml
from bs4 import BeautifulSoup

def check(game):
    games,pages=discover();selected=[p for p in pages if p['game_slug']==game]
    registry={p['slug']:p for p in selected};errors=[]
    if not selected:errors.append('no visible pages')
    for needed in ['overview','references']:
        if needed not in registry:errors.append('missing '+needed)
    def visit(items):
        for item in items:
            if 'slug' in item:yield item['slug']
            yield from visit(item.get('items',[]))
    layout=read_yaml(ROOT/'configs/wiki/directory_layouts'/(game+'.yaml'))
    def explicit(items):
        for item in items:
            if 'page' in item and item['page'] not in registry:errors.append('directory target missing: '+str(item['page']))
            yield from explicit(item.get('items',[]))
    for section in layout.get('sections',[]):list(explicit(section.get('items',[])))
    sections=directory_sections(game,selected);listed=[s for section in sections for s in visit(section['items'])]
    for page in registry:
        if page not in listed:errors.append('page not in directory: '+page)
        if listed.count(page)>1:errors.append('page appears twice in directory: '+page)
    refs=references(game)
    root=ROOT/'site/wiki'
    for page in selected:
        body=page['body']
        if re.search(r'待填写|核对后填写|TODO|PLACEHOLDER',body,re.I):errors.append(page['slug']+': template placeholder')
        for key in re.findall(r'\{\{cite:([a-zA-Z0-9_.-]+)\}\}',body):
            if key not in refs:errors.append(page['slug']+': missing reference '+key)
        soup=BeautifulSoup(render(body,game,page['slug']),'html.parser')
        for node in soup.find_all(['a','img','video','source']):
            value=node.get('href' if node.name=='a' else 'src','');url=urlsplit(value)
            if url.path.startswith('/wiki/game/'+game):
                target=parse_qs(url.query).get('page',['overview'])[0]
                if target not in registry:errors.append(page['slug']+': broken page '+target)
                elif url.fragment:
                    target_html=BeautifulSoup(render(registry[target]['body'],game,target),'html.parser')
                    if not target_html.find(id=unquote(url.fragment)):errors.append(page['slug']+': missing anchor '+target+'#'+url.fragment)
            elif url.path.startswith('/wiki-files/'):
                dest=(root/unquote(url.path.removeprefix('/wiki-files/'))).resolve()
                if not dest.is_relative_to(root.resolve()) or not dest.is_file():errors.append(page['slug']+': missing media '+value)
            elif url.scheme in {'file'} or re.match(r'^[A-Za-z]:',value):errors.append(page['slug']+': machine-specific absolute path')
            elif value.startswith('#') and not soup.find(id=unquote(value[1:])):errors.append(page['slug']+': missing in-page anchor '+value)
            elif value and not url.scheme and not value.startswith('/') and not value.startswith('#'):errors.append(page['slug']+': unresolved relative link '+value)
    return {'game':game,'visible_pages':len(selected),'detail_pages':sum(p['page_type']=='detail' for p in selected),
        'references':len(refs),'errors':errors,'pass':not errors,'note':'Structural checks only; source accuracy and coverage require AI review.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--game',required=True);a=p.parse_args();slug(a.game)
    report=check(a.game);save(ROOT/'work'/a.game/'validation.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2));return 0 if report['pass'] else 1

if __name__=='__main__':raise SystemExit(main())
