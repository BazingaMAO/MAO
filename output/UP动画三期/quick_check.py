import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find table cells with underline - look for tc blocks containing w:u
tc_blocks = re.findall(r'<w:tc>.*?</w:tc>', content, re.DOTALL)
table_cells_with_u = 0
table_cell_texts = []
for tc in tc_blocks:
    if '<w:u ' in tc or '<w:u/>' in tc:
        table_cells_with_u += 1
        texts = re.findall(r'<w:t[^>]*>([^\u003c]{2,50})</w:t>', tc)
        if texts:
            table_cell_texts.append(texts[0])

print(f'Table cells with underline: {table_cells_with_u}')
for t in table_cell_texts[:5]:
    print(f'  Cell text: "{t}"')

# Check "动画剧集授权合作合同" - find its context
idx = content.find('动画剧集授权合作合同')
if idx >= 0:
    ctx = content[max(0,idx-150):idx+150]
    # Count w:u in this context
    u_count = ctx.count('<w:u ')
    print(f'\n"动画剧集授权合作合同" has {u_count} underline tags in its context')
    print(f'This is likely the TITLE which may have pre-existing formatting')

# Check for "集" and "分钟" underlined
for word in ['集', '分钟']:
    # Find runs containing this word and underline
    runs = re.findall(r'<w:r>.*?</w:r>', content, re.DOTALL)
    count = 0
    for run in runs:
        if word in run and ('<w:u ' in run or '<w:u/>' in run):
            count += 1
    print(f'\n"{word}" in underlined run: {count} times')

# Check overall: are there paragraphs where underline covers entire paragraph?
# Look for long text blocks with underline
runs = re.findall(r'<w:r>.*?</w:r>', content, re.DOTALL)
long_underlined = 0
for run in runs:
    if '<w:u ' not in run and '<w:u/>' not in run:
        continue
    texts = re.findall(r'<w:t>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts)
    if len(full) > 20:  # Long text block
        long_underlined += 1
        if long_underlined <= 5:
            print(f'\nLong underlined text ({len(full)} chars): "{full[:50]}..."')

print(f'\nTotal long underlined runs (>20 chars): {long_underlined}')
print('\n=== CONCLUSION ===')
print('Table cells with underline (double-line issue): {} - {}'.format(
    table_cells_with_u, 
    'FIXED if 0, NEEDS FIX if >0' 
))
