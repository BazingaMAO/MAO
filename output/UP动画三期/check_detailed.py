import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find runs that have underline AND contain text that is NOT just underscores (i.e., collateral underlining)
run_pattern = r'<w:r[^>]*>.*?</w:r>'
runs = re.findall(run_pattern, content, re.DOTALL)

collateral_underlines = []  # Runs where underline covers more than just the fillable field
just_underscores = []  # Runs that only have underscores (correct)

for run in runs:
    has_u = '<w:u ' in run or '<w:u/>' in run or '<w:u>' in run
    if not has_u:
        continue
    
    # Extract all text in this run
    t_matches = re.findall(r'<w:t[^>]*>(.*?)</w:t>', run, re.DOTALL)
    full_text = ''.join(t_matches)
    
    # Check if text is ONLY underscores (with possible whitespace)
    stripped = full_text.strip()
    is_just_underscores = stripped and all(c == '_' for c in stripped)
    
    if is_just_underscores:
        just_underscores.append(stripped[:60])
    else:
        collateral_underlines.append(full_text[:80])

print(f'=== Runs with underline that ONLY contain underscores (CORRECT): {len(just_underscores)} ===')
for t in just_underscores[:10]:
    print(f'  OK: "{t}"')
if len(just_underscores) > 10:
    print(f'  ... and {len(just_underscores)-10} more')

print(f'\n=== Runs with underline covering MIXED TEXT (may need fix): {len(collateral_underlines)} ===')
for t in collateral_underlines[:20]:
    print(f'  WARN: "{t}"')
if len(collateral_underlines) > 20:
    print(f'  ... and {len(collateral_underlines)-20} more')

# Also check for remaining brackets
brackets = re.findall(r'【|】', content)
print(f'\nRemaining 【】 brackets: {len(brackets)}')

# Find table cells that contain underline
# Look for <w:tc>...<w:u>...</w:tc> patterns
tc_pattern = r'<w:tc>.*?</w:tc>'
tcs = re.findall(tc_pattern, content, re.DOTALL)
tc_with_u = 0
for tc in tcs:
    if '<w:u ' in tc:
        tc_with_u += 1
        
print(f'Table cells (w:tc) containing underline: {tc_with_u}')
