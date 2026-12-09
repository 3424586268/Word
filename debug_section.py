from pdfminer.high_level import extract_text
import re

PATH = r'D:\作业\sb\20周搞定专升本英语核心800词.pdf'
text = extract_text(PATH)
lines = [l.strip() for l in text.splitlines() if l.strip()]
summary_idx = [i for i, l in enumerate(lines) if '单词汇总' in l]
task_idx = [i for i, l in enumerate(lines) if '学习任务' in l]
def nb(i):
    c = [x for x in summary_idx + task_idx if x > i]
    return min(c) if c else len(lines)

EN_RE = re.compile(r"^[A-Za-z][A-Za-z' \-]*$")
NOISE = re.compile(r'单词汇总|学习任务|周搞定|汇总|任务|第|个|序号|序|号')
def classify(t):
    if NOISE.search(t): return 'skip'
    if t in ('英文','中文'): return 'skip'
    if t.isdigit(): return 'skip'
    if re.search(r'[\u4e00-\u9fff]', t): return 'zh'
    if EN_RE.match(t) and len(t) <= 30: return 'en'
    return 'skip'

# week 2 = second summary
wk = 2
s = summary_idx[wk-1]
e = nb(s)
seg = lines[s:e]
print('WEEK', wk, 'seg len', len(seg))
for i,t in enumerate(seg):
    print(i, classify(t), repr(t))
