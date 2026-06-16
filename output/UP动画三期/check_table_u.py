import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find table cells with underline and show their text
tc_blocks = re.findall(r'<w:tc>.*?</w:tc>', content, re.DOTALL)

table_cells_with_u = []
for tc in tc_blocks:
    if '<w:u ' in tc or '<w:u/>' in tc:
        texts = re.findall(r'<w:t[^>]*>([^\u003c]{1,100})</w:t>', tc)
        if texts:
            table_cells_with_u.append(texts)

print(f'Table cells with underline: {len(table_cells_with_u)}')
for texts in table_cells_with_u:
    print(f'  Cell texts: {texts}')

# Also check: are these cells in the info table (甲方/乙方 info)?
# Look for specific context
print()
print('Checking if these are fillable fields in tables:')
for i, tc in enumerate(tc_blocks):
    if '<w:u ' not in tc and '<w:u/>' not in tc:
        continue
    # Get nearby table structure
    idx = content.find(tc)
    before = content[max(0,idx-500):idx]
    # Look for row labels
    row_texts = re.findall(r'<w:t>([^\u003c]{2,20})</w:t>', before)
    if row_texts:
        print(f'  Row {i}, nearby labels: {row_texts[-3:]}')
        cell_texts = re.findall(r'<w:t[^>]*>([^\u003c]{1,50})</w:t>', tc)
        print(f'    Cell content: {cell_texts}')
