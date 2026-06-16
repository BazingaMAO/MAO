import zipfile
import re

# Check original file
with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定.docx', 'r') as z:
    orig = z.read('word/document.xml').decode('utf-8')

# Check processed file
with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    proc = z.read('word/document.xml').decode('utf-8')

# Count underlines in original
orig_runs = re.findall(r'<w:r>.*?</w:r>', orig, re.DOTALL)
orig_mixed = 0
orig_blank = 0
for run in orig_runs:
    if '<w:u ' not in run and '<w:u/>' not in run:
        continue
    texts = re.findall(r'<w:t>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts).strip()
    if not full:
        continue
    if all(c == '_' for c in full):
        orig_blank += 1
    else:
        orig_mixed += 1

# Count underlines in processed
proc_runs = re.findall(r'<w:r>.*?</w:r>', proc, re.DOTALL)
proc_mixed = 0
proc_blank = 0
for run in proc_runs:
    if '<w:u ' not in run and '<w:u/>' not in run:
        continue
    texts = re.findall(r'<w:t>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts).strip()
    if not full:
        continue
    if all(c == '_' for c in full):
        proc_blank += 1
    else:
        proc_mixed += 1

print(f'ORIGINAL doc:')
print(f'  Mixed underlined runs: {orig_mixed}')
print(f'  Pure blank underlined runs: {orig_blank}')
print()
print(f'PROCESSED doc:')
print(f'  Mixed underlined runs: {proc_mixed}')
print(f'  Pure blank underlined runs: {proc_blank}')
print()
print(f'Delta: {proc_mixed - orig_mixed} new mixed underlines added')
print(f'Delta: {proc_blank - orig_blank} new blank underlines added')
print()

# Find remaining brackets in processed
brackets = re.findall(r'【|】', proc)
print(f'Remaining brackets: {len(brackets)}')
if brackets:
    matches = re.finditer(r'.{0,60}【.{0,60}', proc)
    for i, m in enumerate(matches):
        if i >= 5:
            break
        print(f'  Context: {m.group()[:100]}')

# Table cells with underline in processed
tc_u = len(re.findall(r'<w:tc>.*?<w:u .*?</w:tc>', proc, re.DOTALL))
print(f'Table cells with underline: {tc_u}')
