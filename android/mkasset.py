"""Builds assets/index.html, the page the app shows: the site as one file with its fonts and all recordings inside, so the app needs no network.

  python3 mkasset.py [state.json]

state.json (optional) is a learning state the app starts with (window.__SEED); leave it out for a neutral build.
Fonts come from the npm packages @fontsource-variable/unbounded and @fontsource-variable/archivo (FONTS = their folder)."""
import base64, io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.environ.get('SITE', os.path.dirname(HERE))
FONTS = os.environ.get('FONTS', os.path.join(HERE, 'node_modules', '@fontsource-variable'))
OUT = os.path.join(HERE, 'assets', 'index.html')


def faces(pkg, cssfile, family):
    css = io.open(f'{FONTS}/{pkg}/{cssfile}', encoding='utf8').read()
    css = re.sub(r"font-family:\s*'[^']+'", f"font-family:'{family}'", css)
    keep = [b for b in css.split('@font-face') if '{' in b and re.search(r"files/[^)]*-latin(-ext)?-", b.split('{')[1].split('}')[0])]
    out = ''.join('@font-face' + b.split('}')[0] + '}' for b in keep)
    return re.sub(r"url\(\./files/([^)]+)\)", lambda m: "url(data:font/woff2;base64," + base64.b64encode(open(f'{FONTS}/{pkg}/files/{m.group(1)}', 'rb').read()).decode() + ")", out)


src = io.open(os.path.join(SITE, 'index.html'), encoding='utf8').read()
fonts = faces('unbounded', 'index.css', 'Unbounded') + faces('archivo', 'wdth.css', 'Archivo')
links = re.findall(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]+>\n?', src)
assert len(links) == 2
src = src.replace(links[0], '<style>' + fonts + '</style>\n').replace(links[1], '')
src = re.sub(r'<link rel="preconnect"[^>]+>\n', '', src)
aud = os.path.join(SITE, 'audio')
idx = json.load(io.open(f'{aud}/index.json', encoding='utf8'))
files = {f: json.load(io.open(f'{aud}/{f}.json', encoding='utf8')) for f in sorted(set(f for v in idx.values() for f in v.split('|')))}
blob = json.dumps({'i': idx, 'f': files}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
assert src.count('<script>') == 1
seed = ''
if len(sys.argv) > 1:
    seed = '<script>window.__SEED=' + json.dumps(json.load(io.open(sys.argv[1], encoding='utf8')), ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + '</script>\n'
src = src.replace('<script>', seed + '<script id="cz-audio" type="application/json">' + blob + '</script>\n<script>', 1)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
io.open(OUT, 'w', encoding='utf8').write(src)
print('asset', OUT, round(os.path.getsize(OUT) / 1e6, 2), 'MB |', len(idx), 'recordings |', 'with a learning state' if seed else 'neutral')
