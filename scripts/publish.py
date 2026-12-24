import argparse
from common import ROOT,save,now,slug
from portal import discover,directory_sections

def main():
    p=argparse.ArgumentParser(description='Rebuild portable, relative-path wiki indexes')
    p.add_argument('--game');a=p.parse_args()
    if a.game:slug(a.game)
    games,pages=discover()
    if a.game and a.game not in games:p.error('no visible pages exist for that game')
    clean=[{k:v for k,v in page.items() if k not in {'body','meta'}} for page in pages]
    save(ROOT/'site/wiki/frontstage_catalog.json',{'generated_at':now(),'games':list(games.values()),'pages':clean})
    save(ROOT/'site/wiki/frontstage_search_index.json',{'generated_at':now(),'pages':[{'game_slug':p['game_slug'],'slug':p['slug'],'title':p['title'],'text':p['body']} for p in pages]})
    save(ROOT/'site/wiki/manifest.json',{'generated_at':now(),'pages':[{'title':p['title'],'path':p['path']} for p in pages]})
    payload_dir=(ROOT/'site/wiki/frontstage_game_payloads').resolve()
    if not payload_dir.is_relative_to(ROOT.resolve()):raise ValueError('payload directory escaped toolkit root')
    for old_payload in payload_dir.glob('*.json'):
        if old_payload.stem not in games:old_payload.unlink()
    for game in games:
        save(ROOT/'site/wiki/frontstage_game_payloads'/(game+'.json'),{'game':games[game],'directory_sections':directory_sections(game,[p for p in pages if p['game_slug']==game])})
    print('published games='+str(len(games))+' pages='+str(len(pages)))

if __name__=='__main__':main()
