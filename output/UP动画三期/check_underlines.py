import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find all w:r blocks with underline
run_pattern = r'<w:r[^>]*>.*?</w:r>'
runs = re.findall(run_pattern, content, re.DOTALL)

print(f'Total w:r elements: {len(runs)}')

table_underlines = []
normal_underlines = []

for run in runs:
    has_u = '<w:u ' in run or '<w:u/>' in run or '<w:u>' in run
    if not has_u:
        continue
    
    # Extract text
    t_match = re.search(r'<w:t[^>]*>(.*?)</w:t>', run, re.DOTALL)
    text = t_match.group(1) if t_match else ''
    
    # Check if in table by looking for w:tc in the run or nearby
    # The run itself might contain tc, or be nested in tc
    in_tbl = '<w:tc' in run
    
    if in_tbl:
        table_underlines.append(text[:50])
    else:
        normal_underlines.append(text[:50])

print(f'\nUnderlined elements inside w:tc (tables): {len(table_underlines)}')
for t in table_underlines[:20]:
    print(f'  [TABLE] "{t}"')
if len(table_underlines) > 20:
    print(f'  ... and {len(table_underlines)-20} more')

print(f'\nUnderlined elements outside tables: {len(normal_underlines)}')
for t in normal_underlines[:15]:
    print(f'  [NORMAL] "{t}"')
if len(normal_underlines) > 15:
    print(f'  ... and {len(normal_underlines)-15} more')
