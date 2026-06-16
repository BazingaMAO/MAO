import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find all text runs that contain ONLY underscores (fillable blanks)
# and get their context (parent paragraph or nearby text)
runs = re.findall(r'<w:r[^>]*>.*?</w:r>', content, re.DOTALL)

blanks = []

for run in runs:
    texts = re.findall(r'<w:t[^>]*>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts).strip()
    
    if not full or not all(c == '_' for c in full):
        continue
    
    # Get length
    length = len(full)
    
    # Get context - find the containing paragraph
    # Find position in content
    pos = content.find(run)
    # Get paragraph context
    para_start = content.rfind('<w:p>', max(0, pos-500), pos)
    if para_start < 0:
        para_start = content.rfind('<w:p ', max(0, pos-500), pos)
    para_end = content.find('</w:p>', pos)
    if para_end > 0:
        para_xml = content[para_start:para_end+6]
        # Extract readable text from paragraph
        para_texts = re.findall(r'<w:t[^>]*>([^<]{1,200})</w:t>', para_xml)
        context = ''.join(para_texts)[:150]
    else:
        context = full
    
    blanks.append((length, context))

print(f'Total blank fields found: {len(blanks)}')
print()
print('Field length check:')
print(f'{"Length":<10} {"Context (truncated)":<100}')
print(f'{"-"*110}')

# Sort by length to show shortest first
blanks_sorted = sorted(blanks, key=lambda x: x[0])

for length, context in blanks_sorted:
    status = "OK" if length >= 6 else "SHORT!"
    print(f'{length:<10} {context:<100} [{status}]')

# Summary
short_count = sum(1 for l, c in blanks if l < 6)
print()
print(f'Summary: {short_count} fields are SHORT (<6 chars), {len(blanks)-short_count} fields are OK (>=6 chars)')
