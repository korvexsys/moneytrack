from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, re
src=Path(__file__).resolve().parent
root=src.parent
cfg=json.loads((src/'config.json').read_text(encoding='utf-8'))
money=cfg['site']=='moneytrack'
site='https://moneytrack.korvexsys.com/' if money else 'https://korvexsys.com/'
files=['index.html']+list(cfg.get('legal',{}))
class Document(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.ids=set(); self.links=[]; self.images=[]; self.scripts=[]; self.canon=[]; self.headings=0; self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, f"Duplicate id {a['id']}"
            self.ids.add(a['id'])
        if tag=='a': self.links.append(a.get('href',''))
        if tag=='img': self.images.append(a)
        if tag=='script': self.scripts.append(a)
        if tag=='link' and a.get('rel')=='canonical': self.canon.append(a.get('href'))
        if tag=='h1': self.headings+=1
docs={}
for filename in files:
    page=(root/filename).read_text(encoding='utf-8')
    assert len(page.encode())<26000, f'{filename} exceeds HTML size budget'
    assert '@media' in page and 'prefers-reduced-motion' in page
    doc=Document(page); docs[filename]=doc
    assert doc.headings==1 and not doc.scripts, filename
    assert doc.canon==[site+('' if filename=='index.html' else filename)], filename
    if filename in cfg.get('legal',{}):
        expected=cfg['legal'][filename]
        actual=re.search(r'<article[^>]*>(.*?)</article>',page,re.S).group(1)
        # React preserves raw legal copy exactly.
        assert actual==expected['article'], filename+' legal content changed'
        assert expected['date'] in page
    for img in doc.images:
        assert (root/img['src']).is_file(), img['src']
        assert img.get('width') and img.get('height'), 'Missing image dimensions'
for filename,doc in docs.items():
    for link in doc.links:
        dest=urlsplit(link)
        if dest.scheme or dest.netloc: continue
        target=unquote(dest.path) or filename
        if target=='/': target='index.html'
        assert target in docs or (root/target).is_file(), f'{filename}: missing {link}'
        if dest.fragment: assert dest.fragment in docs[target].ids, f'{filename}: invalid anchor {link}'
assert (root/'CNAME').read_text().strip()==urlsplit(site).hostname
if money:
    release=json.loads((root/'release.json').read_text())
    assert release=={'version':'0.8.0','status':'not_released'}
    assert (root/'brand-icon.png').stat().st_size<50000
else:
    assert 'https://moneytrack.korvexsys.com/' in docs['index.html'].links
print(f'PASS: {len(files)} HTML pages; legal copy, navigation, image dimensions, static assets, domain, release status and size budget.')
