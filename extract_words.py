import pdfplumber, re, json
from collections import defaultdict

PATH = r'D:\作业\sb\20周搞定专升本英语核心800词.pdf'
OUT = r'D:\作业\sb\words.json'

EN_RE = re.compile(r"^[A-Za-z][A-Za-z' \-…]*$")
ZH_RE = re.compile(r'[\u4e00-\u9fff]')
DIGIT = re.compile(r'^\d+$')

en_by_seq = {}
zh_by_seq = {}

with pdfplumber.open(PATH) as pdf:
    for page in pdf.pages:
        words = page.extract_words()
        rows = defaultdict(list)
        for w in words:
            rows[round(w['top'])].append(w)
        page_seq_rows = []                 # (top, seq)
        page_zh = defaultdict(list)        # top -> [(x0, text)]
        for top, items in rows.items():
            items.sort(key=lambda x: x['x0'])
            seq = None
            for w in items:
                if w['x0'] <= 210 and DIGIT.fullmatch(w['text'].strip()):
                    seq = int(w['text'])
                    break
            if seq is not None and 1 <= seq <= 800:
                en_toks = [w['text'].strip() for w in items
                           if 120 <= w['x0'] <= 345 and EN_RE.match(w['text'].strip())]
                if en_toks:
                    cand = ' '.join(en_toks)
                    cur = en_by_seq.get(seq)
                    # keep the shortest English form (vocab word, not a
                    # review-page example sentence that also carries the seq)
                    if cur is None or len(cand.split()) < len(cur.split()):
                        en_by_seq[seq] = cand
                    page_seq_rows.append((top, seq))
            for w in items:
                if ZH_RE.search(w['text']):
                    page_zh[top].append((w['x0'], w['text'].strip()))
        # assign zh to each seq row from the row at or just above it (page-local)
        for top, seq in page_seq_rows:
            toks = []
            for t in range(top - 14, top + 3):
                if t in page_zh:
                    toks.extend(page_zh[t])
            toks.sort(key=lambda x: x[0])
            zh = ''.join(tx for _, tx in toks).replace(' ', '')
            if zh:
                zh_by_seq[seq] = zh

missing_en = [s for s in range(1, 801) if s not in en_by_seq]
missing_zh = [s for s in range(1, 801) if s not in zh_by_seq]

words = []
for s in range(1, 801):
    if s in en_by_seq and s in zh_by_seq:
        words.append({'seq': s, 'en': en_by_seq[s], 'zh': zh_by_seq[s]})

phrases = [w for w in words if ' ' in w['en']]
print('en entries:', len(en_by_seq), 'zh entries:', len(zh_by_seq))
print('complete words:', len(words), 'phrases:', len(phrases))
print('missing en:', missing_en)
print('missing zh (excl en-missing):', [s for s in missing_zh if s in en_by_seq])
print('head:', words[:3])
print('tail:', words[-2:])

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(words, f, ensure_ascii=False, indent=0)
print('written', OUT)
