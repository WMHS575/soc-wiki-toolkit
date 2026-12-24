from __future__ import annotations
import html, json, os, re, threading
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote, urlsplit, unquote
from datetime import datetime, timezone
import markdown, yaml
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from common import ROOT, slug, safe_target

WIKI = ROOT / 'site/wiki'

# In-process caches keyed by file mtime/size so edits or deployments are picked up automatically.
_lock = threading.RLock()
_yaml_cache = {}
_discover_cache = {'sig': None, 'value': None}
_render_cache = {}
_plain_cache = {}

def _stat_sig(path):
    try:
        st = Path(path).stat()
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return None

def read_yaml(path):
    path = Path(path)
    sig = _stat_sig(path)
    if sig is None:
        return {}
    key = path.as_posix()
    with _lock:
        hit = _yaml_cache.get(key)
        if hit is not None and hit[0] == sig:
            return hit[1]
    data = yaml.safe_load(path.read_text(encoding='utf-8')) or {}
    with _lock:
        _yaml_cache[key] = (sig, data)
    return data

def split_document(text):
    if text.startswith('---\n') or text.startswith('---\r\n'):
        parts = re.split(r'^---\s*$', text, maxsplit=2, flags=re.M)
        if len(parts) == 3: return yaml.safe_load(parts[1]) or {}, parts[2].lstrip()
    return {}, text

def route(game, page=None):
    return '/wiki/game/' + quote(game) + ('?page=' + quote(page, safe='') if page else '')

def _discover_sig():
    parts = []
    games_dir = os.path.join(str(WIKI), 'games')
    cfg_dir = os.path.join(str(ROOT), 'configs', 'games')
    if not os.path.isdir(games_dir):
        return ()
    for name in sorted(os.listdir(games_dir)):
        d = os.path.join(games_dir, name)
        if not os.path.isdir(d) or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', name):
            continue
        try:
            cs = os.stat(os.path.join(cfg_dir, name + '.yaml'))
            cfg_sig = (cs.st_mtime_ns, cs.st_size)
        except OSError:
            cfg_sig = None
        files = []
        stack = [d]
        while stack:
            cur = stack.pop()
            with os.scandir(cur) as it:
                for entry in it:
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(entry.path)
                    elif entry.name.endswith('.md') and not entry.is_symlink():
                        st = entry.stat()
                        files.append((entry.path, st.st_mtime_ns, st.st_size))
        files.sort()
        parts.append((name, cfg_sig, tuple(files)))
    return tuple(parts)

def discover():
    sig = _discover_sig()
    with _lock:
        cached = _discover_cache
        if cached['sig'] == sig and cached['value'] is not None:
            return cached['value']
        games, pages = {}, []
        for directory in sorted((WIKI/'games').iterdir()):
            if not directory.is_dir() or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}',directory.name): continue
            game=directory.name
            config=read_yaml(ROOT/'configs/games'/(game+'.yaml'))
            if config.get('frontstage_hidden'): continue
            game_pages=[]
            for path in sorted(directory.rglob('*.md')):
                if path.is_symlink(): continue
                meta, body=split_document(path.read_text(encoding='utf-8'))
                if meta.get('frontstage_hidden') or path.stem.startswith('backstage_'):continue
                page_slug=path.relative_to(directory).with_suffix('').as_posix()
                title=meta.get('title') or (re.search(r'^#\s+(.+)',body,re.M).group(1) if re.search(r'^#\s+(.+)',body,re.M) else path.stem)
                st=path.stat()
                page={'game_slug':game,'slug':page_slug,'title':str(title),'page_type':meta.get('page_type','detail'),
                    'nav_group':meta.get('nav_group','玩法与系统'),'order':meta.get('order',100),
                    'updated_at':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),
                    'status':meta.get('status','draft'),'body':body,'meta':meta,
                    'path':path.relative_to(ROOT).as_posix(),'reader_url':route(game,page_slug),'wiki_url':route(game,page_slug)}
                game_pages.append(page)
            if game_pages:
                games[game]={'slug':game,'name_zh':config.get('name_zh') or game,'name_en':config.get('name_en',''),
                    'summary':config.get('summary',''),'latest_version_label':config.get('latest_version_label',''),
                    'page_count':len(game_pages),'detail_url':route(game)}
                pages.extend(game_pages)
        cached['sig'] = sig
        cached['value'] = (games, pages)
        _render_cache.clear()
        _plain_cache.clear()
        return games, pages

def directory_sections(game, pages):
    registry={p['slug']:p for p in pages}
    def entry(page,label=None):
        return {'slug':page['slug'],'label':label or page['title'],'reader_url':page['reader_url']}
    def nodes(specs,prefix):
        result=[]
        for i,spec in enumerate(specs):
            if 'page' in spec:
                if spec['page'] in registry:result.append(entry(registry[spec['page']],spec.get('title')))
            elif 'include_group' in spec:
                selected=[p for p in pages if p['nav_group']==spec['include_group']]
                result.extend(entry(p) for p in sorted(selected,key=lambda p:(p['order'],p['title'])))
            elif 'items' in spec:
                children=nodes(spec['items'],prefix+'/'+str(i))
                if children:result.append({'label':spec.get('title','目录'),'items':children,'node_key':prefix+'/'+str(i),'default_expanded':spec.get('default_expanded',False)})
        return result
    config=read_yaml(ROOT/'configs/wiki/directory_layouts'/(game+'.yaml'))
    if config.get('sections'):
        return [{'title':s['title'],'items':nodes(s.get('items',[]),game+'/'+str(i))} for i,s in enumerate(config['sections'])]
    groups=defaultdict(list)
    for page in sorted(pages,key=lambda p:(p['order'],p['title'])):groups[page['nav_group']].append(entry(page))
    return [{'title':group,'items':items} for group,items in groups.items()]

def references(game):
    config=read_yaml(ROOT/'configs/wiki/references'/(game+'.yaml'))
    return {r['key']:r for r in config.get('sources',[])}

def _rewrite_value(value, game, page):
    parsed=urlsplit(value)
    if parsed.scheme or value.startswith(('/', '#')):return None
    if parsed.path.endswith('.md'):
        target=(WIKI/'games'/game/Path(page).parent/unquote(parsed.path)).resolve()
        root=(WIKI/'games'/game).resolve()
        if target.is_relative_to(root):
            return route(game,target.relative_to(root).with_suffix('').as_posix())+('#'+parsed.fragment if parsed.fragment else '')
    elif parsed.path:
        target=(WIKI/'games'/game/Path(page).parent/unquote(parsed.path)).resolve()
        if target.is_relative_to(WIKI.resolve()):
            return '/wiki-files/'+quote(target.relative_to(WIKI).as_posix(),safe='/')
    return None

_TAG_ATTR_RE=re.compile(r'<(a|img|video|source)\b((?:"[^"]*"|\'[^\']*\'|[^>"\'])*)>',re.I|re.S)

def _rewrite_links(content,game,page):
    def fix_tag(match):
        tag=match.group(1);attrs=match.group(2)
        attr='href' if tag.lower()=='a' else 'src'
        pat=re.compile(r'(\s'+attr+r'\s*=\s*)(["\'])(.*?)\2',re.I|re.S)
        changed=[False]
        def sub(m):
            new=_rewrite_value(html.unescape(m.group(3)),game,page)
            if new is None:return m.group(0)
            changed[0]=True
            return m.group(1)+m.group(2)+html.escape(new,quote=True)+m.group(2)
        out=pat.sub(sub,attrs)
        if not changed[0]:return match.group(0)
        return '<'+tag+out+'>'
    return _TAG_ATTR_RE.sub(fix_tag,content)

def _render_key(body,game,page):
    ref_sig=_stat_sig(ROOT/'configs/wiki/references'/(game+'.yaml'))
    return (game,page,ref_sig,len(body),hash(body))

def render(body,game,page):
    key=_render_key(body,game,page)
    with _lock:
        hit=_render_cache.get(key)
        if hit is not None:return hit
    refs=references(game)
    keys=list(refs)
    def citation(match):
        k=match.group(1)
        if k not in refs:return '<sup>[来源待核对]</sup>'
        return '<sup><a href="'+html.escape(route(game,'references')+'#source-'+k,quote=True)+'">['+str(keys.index(k)+1)+']</a></sup>'
    body=re.sub(r'\{\{cite:([a-zA-Z0-9_.-]+)\}\}',citation,body)
    if '{{reference_list}}' in body:
        items=[]
        for k,ref in refs.items():
            title=html.escape(ref.get('title',k));url=ref.get('url','')
            if url.startswith(('https://','http://')):title='<a href="'+html.escape(url,quote=True)+'" target="_blank" rel="noreferrer">'+title+'</a>'
            items.append('<li id="source-'+html.escape(k,quote=True)+'">'+title+(' · '+html.escape(str(ref['date'])) if ref.get('date') else '')+'</li>')
        body=body.replace('{{reference_list}}','<ol>'+''.join(items)+'</ol>')
    body=re.sub(r'^#\s+.*\n?', '',body,count=1)
    content=markdown.markdown(body,extensions=['tables','fenced_code','toc','sane_lists'],output_format='html')
    content=_rewrite_links(content,game,page)
    with _lock:
        _render_cache[key]=content
    return content

def _plain_text(body,game,page):
    key=_render_key(body,game,page)
    with _lock:
        hit=_plain_cache.get(key)
        if hit is not None:return hit
    text=re.sub(r'```.*?```',' ',body,flags=re.S)
    text=re.sub(r'\{\{[^}]*\}\}',' ',text)
    text=re.sub(r'!\[([^\]]*)\]\([^)]*\)',r'\1',text)
    text=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',text)
    text=re.sub(r'<[^>]+>',' ',text)
    text=re.sub(r'^[ \t]*#{1,6}[ \t]*','',text,flags=re.M)
    text=re.sub(r'^[ \t]*[-*+][ \t]+','',text,flags=re.M)
    text=text.replace('|',' ')
    text=re.sub(r'[*_`>]+',' ',text)
    plain=re.sub(r'\s+',' ',text).strip()
    with _lock:
        _plain_cache[key]=plain
    return plain

app=FastAPI(title='SOC研究组竞品WIKI')
app.mount('/wiki-assets',StaticFiles(directory=ROOT/'site/wiki_app'),name='wiki_assets')
app.mount('/wiki-files/media',StaticFiles(directory=WIKI/'media'),name='wiki_media')

@app.get('/')
def root():return RedirectResponse('/wiki')

@app.get('/wiki')
@app.get('/wiki/search')
@app.get('/wiki/game/{game}')
def shell(game=None):return FileResponse(ROOT/'site/wiki_app/index.html')

@app.get('/wiki/page/{game}/{page:path}')
def page_alias(game,page):return RedirectResponse(route(game,page.removesuffix('.md')))

@app.get('/health')
def health():return {'status':'ok','runtime':'portable','history_games':0}

@app.get('/wiki-data/home')
def home():
    games,pages=discover()
    return {'games':list(games.values()),'catalog_totals':{'games':len(games),'pages':len(pages)},
        'recent_updates':[{k:p[k] for k in ['game_slug','slug','title','updated_at','wiki_url']} for p in sorted(pages,key=lambda p:p['updated_at'],reverse=True)[:10]],
        'upcoming_competitors':[],'latest_report':None}

@app.get('/wiki-data/game/{game}')
def game_data(game):
    games,pages=discover()
    if game not in games:raise HTTPException(404,'Unknown game')
    selected=[p for p in pages if p['game_slug']==game]
    return {'game':games[game],'lead_summary':games[game]['summary'],'directory_sections':directory_sections(game,selected),
        'default_page_slug':'overview' if any(p['slug']=='overview' for p in selected) else selected[0]['slug'],
        'frontstage_page_count':len(selected),'recent_updates':[],'detail_url':route(game)}

@app.get('/wiki-data/page/{game}/{page:path}')
def page_data(game,page):
    games,pages=discover()
    record=next((p for p in pages if p['game_slug']==game and p['slug']==page),None)
    if not record:raise HTTPException(404,'Unknown page')
    return {'game':games[game],'slug':page,'title':record['title'],'title_html':html.escape(record['title']),
        'nav_label':record['title'],'section_title':record['nav_group'],'updated_at':record['updated_at'],
        'page_type':record['page_type'],'status':record['status'],'reader_url':route(game,page),
        'content_html':render(record['body'],game,page)}

@app.get('/wiki-data/search')
def search(q:str,game_slug:str|None=None,limit:int=Query(10,ge=1,le=100)):
    _,pages=discover();results=[]
    terms=[t.lower() for t in q.split() if t]
    for p in pages:
        if game_slug and p['game_slug']!=game_slug:continue
        if not terms:continue
        text=p['title']+' '+p['body'];low=text.lower()
        if not all(term in low for term in terms):continue
        score=sum(low.count(term)+3*p['title'].lower().count(term) for term in terms)
        plain=_plain_text(p['body'],p['game_slug'],p['slug'])
        pos=max(0,plain.lower().find(terms[0])-80)
        results.append({'kind':'page','score':score,'game_slug':p['game_slug'],'slug':p['slug'],'title':p['title'],
            'text':plain[pos:pos+320],'reader_url':p['reader_url'],'wiki_url':p['wiki_url']})
    return {'query':q,'game_slug':game_slug,'backend':'frontstage','results':sorted(results,key=lambda r:r['score'],reverse=True)[:limit]}
