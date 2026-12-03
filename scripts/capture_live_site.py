"""Capture only the owner's existing public marketing deployment."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlsplit,urljoin,unquote
from html.parser import HTMLParser
import hashlib,json,re,xml.etree.ElementTree as ET
ORIGIN='https://matcalc360.com'
DEST=Path('site')
AGENT='MatCalc360 owner migration check'
LIMIT=25_000_000
TRACKER='<script defer src="/analytics.js"></script>'

def safe_path(value):
    u=urlsplit(urljoin(ORIGIN+'/',value))
    p=unquote(u.path)
    if u.scheme!='https' or u.netloc!='matcalc360.com' or u.query or u.fragment or '..' in p.split('/') or '\\' in p:
        raise ValueError('Only explicit same-origin public paths may be captured.')
    return p
def fetch(path,types):
    path=safe_path(path)
    with urlopen(Request(ORIGIN+path,headers={'User-Agent':AGENT}),timeout=30) as r:
        if urlsplit(r.url).netloc!='matcalc360.com': raise ValueError('Unexpected external redirect.')
        ct=r.headers.get_content_type()
        if not any(ct.startswith(t) for t in types): raise ValueError('Unexpected content type: '+path+' '+ct)
        data=r.read(LIMIT+1)
        if len(data)>LIMIT: raise ValueError('Asset exceeds size limit.')
        return data
class Linked(HTMLParser):
    def __init__(self):
        super().__init__();self.paths=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='script' and a.get('src'): self.paths.add(a['src'])
        if tag=='link' and a.get('href') and a.get('rel') in ('stylesheet','icon','manifest','preload'): self.paths.add(a['href'])
def save(relative,data):
    p=DEST/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    return hashlib.sha256(data).hexdigest()
def validate_public_text(data):
    patterns=[rb'(?i)-----BEGIN (?:RSA |EC )?PRIVATE KEY-----',rb'sk-(?:proj-)?[A-Za-z0-9_-]{35,}',rb'AKIA[A-Z0-9]{16}',rb'(?i)mongodb(?:\+srv)?://[^\s"]+:[^\s"]+@']
    if any(re.search(p,data) for p in patterns): raise ValueError('Potential credential in public asset; request original source instead.')
def main():
    DEST.mkdir(exist_ok=True)
    inventory={}
    sitemap=fetch('/sitemap.xml',('application/xml','text/xml'))
    paths=[safe_path(e.text) for e in ET.fromstring(sitemap).iter() if e.tag.endswith('loc') and e.text]
    if '/' not in paths or not 20<=len(paths)<=100: raise ValueError('Unexpectedly incomplete sitemap.')
    inventory['sitemap.xml']=save('sitemap.xml',sitemap)
    inventory['robots.txt']=save('robots.txt',fetch('/robots.txt',('text/plain',)))
    manifest=fetch('/asset-manifest.json',('application/json',))
    inventory['asset-manifest.json']=save('asset-manifest.json',manifest)
    assets={safe_path(p) for p in json.loads(manifest).get('files',{}).values() if not p.endswith('.map') and p!='/index.html'}
    for path in paths:
        html=fetch(path,('text/html',));validate_public_text(html)
        page=html.decode('utf-8')
        if 'MatCalc360' not in page or '</head>' not in page: raise ValueError('Unexpected HTML: '+path)
        parser=Linked();parser.feed(page)
        for asset in parser.paths:
            if urlsplit(urljoin(ORIGIN+'/',asset)).netloc=='matcalc360.com': assets.add(safe_path(asset))
        page=page.replace('href="/favicon.ico"','href="/favicon.svg"').replace('</head>',TRACKER+'</head>',1)
        # Preserve the same URL and original application renderer.
        file='index.html' if path=='/' else path.strip('/')+'.html'
        inventory[file]=save(file,page.encode('utf-8'))
    for path in sorted(assets):
        if path.endswith('.map') or path=='/favicon.ico': continue
        asset=fetch(path,('application/javascript','text/javascript','text/css','image/','application/json','application/manifest+json','font/','application/font','application/octet-stream'))
        if path.endswith(('.js','.css','.json')): validate_public_text(asset)
        inventory[path.lstrip('/')]=save(path.lstrip('/'),asset)
    inventory['favicon.svg']=save('favicon.svg',b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#1d252b"/><path d="M12 46V18l20 19 20-19v28" fill="none" stroke="#e87524" stroke-width="6" stroke-linejoin="round"/></svg>')
    Path('capture-inventory.json').write_text(json.dumps({'origin':ORIGIN,'sitemap_pages':len(paths),'sha256':inventory},indent=2)+'\n')
    print('Preserved',len(paths),'public routes and',len(assets),'linked assets.')
if __name__=='__main__': main()
