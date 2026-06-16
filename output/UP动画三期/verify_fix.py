import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find runs with underline that also contain text that is NOT underscores
# These are the "collateral damage" cases
runs = re.findall(r'<w:r>.*?</w:r>', content, re.DOTALL)

collateral = []
for run in runs:
    if '<w:u ' not in run and '<w:u/>' not in run:
        continue
    texts = re.findall(r'<w:t>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts).strip()
    
    # Skip if empty or pure underscores
    if not full or all(c == '_' for c in full):
        continue
    
    # Skip if it's just XML tags without readable text
    if len(full) < 2:
        continue
    
    collateral.append(full[:60])

print(f'Runs with underline covering mixed text (NOT just blanks): {len(collateral)}')
for t in collateral[:15]:
    print(f'  "{t}"')
if len(collateral) > 15:
    print(f'  ... and {len(collateral)-15} more')

# Also check: runs that ONLY contain underscores (these are correct)
pure_underscores = []
for run in runs:
    if '<w:u ' not in run and '<w:u/>' not in run:
        continue
    texts = re.findall(r'<w:t>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts).strip()
    if full and all(c == '_' for c in full):
        pure_underscores.append(full[:20])

print(f'')
print(f'Correct runs (underline ONLY on blank spaces): {len(pure_underscores)}')
for t in pure_underscores[:10]:
    print(f'  "{t}"')

# Check for remaining brackets
brackets = re.findall(r'【|】', content)
print(f'')
print(f'Remaining 【】 brackets: {len(brackets)}')

# Check table cells with underline
tc_with_u = len(re.findall(r'<w:tc>.*?<w:u .*?</w:tc>', content, re.DOTALL))
print(f'Table cells with underline (double-line issue): {tc_with_u}')
