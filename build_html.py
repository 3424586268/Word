# -*- coding: utf-8 -*-
import json, re, urllib.parse

with open('words.json', encoding='utf-8') as f:
    words = json.load(f)

with open('template.html', encoding='utf-8') as f:
    html = f.read()

# 1) 注入词库，并防止 </script> 截断
words_json = json.dumps(words, ensure_ascii=False)
words_json = words_json.replace('</', '<\\/')
html = html.replace('__WORDS_JSON__', words_json)

# 2) 生成干净的 PWA manifest（含内联 SVG 图标，urlencoded data URI）
icon_svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
            '<rect width="100" height="100" rx="22" fill="#2BBFA3"/>'
            '<text x="50" y="71" font-size="58" text-anchor="middle" fill="#fff" '
            'font-family="sans-serif">词</text></svg>')
icon_datauri = 'data:image/svg+xml,' + urllib.parse.quote(icon_svg)
manifest = {
    "name": "专升本背单词",
    "short_name": "背单词",
    "display": "standalone",
    "background_color": "#F2FBF8",
    "theme_color": "#2BBFA3",
    "icons": [{"src": icon_datauri, "sizes": "100x100", "type": "image/svg+xml"}]
}
manifest_uri = 'data:application/manifest+json,' + urllib.parse.quote(json.dumps(manifest, ensure_ascii=False))
new_link = '<link rel="manifest" href="%s">' % manifest_uri
html = re.sub(r'<link rel="manifest"[^>]*>', new_link, html)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html)

# 校验
assert '__WORDS_JSON__' not in html, '占位符未替换'
print('OK -> index.html  size=%d bytes' % len(html))
print('词库条数:', len(words))
print('manifest 替换:', 'rel="manifest"' in html)
