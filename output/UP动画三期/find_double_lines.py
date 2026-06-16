import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find all pure underscore runs
runs = re.findall(r'<w:r>.*?</w:r>', content, re.DOTALL)

blanks = []
for i, run in enumerate(runs):
    texts = re.findall(r'<w:t[^>]*>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts).strip()
    
    if not full or not all(c == '_' for c in full):
        continue
    
    pos = content.find(run)
    blanks.append({
        'index': i,
        'text': full,
        'length': len(full),
        'pos': pos,
        'has_u': '<w:u ' in run or '<w:u/>' in run
    })

print(f'Pure underscore runs: {len(blanks)}')

# Check for overlapping positions
for i, b1 in enumerate(blanks):
    for j, b2 in enumerate(blanks):
        if i >= j:
            continue
        p1_start = b1['pos']
        p1_end = p1_start + len(b1['text'])
        p2_start = b2['pos']
        p2_end = p2_start + len(b2['text'])
        
        if p1_start < p2_end and p2_start < p1_end:
            t1 = b1['text'][:20]
            t2 = b2['text'][:20]
            msg = 'OVERLAP: Run ' + str(b1['index']) + ' (' + t1 + ') and Run ' + str(b2['index']) + ' (' + t2 + ')'
            print(msg)

# Check for consecutive blanks in same paragraph
print('\nConsecutive blank runs in same area:')
for i in range(len(blanks)-1):
    b1 = blanks[i]
    b2 = blanks[i+1]
    if abs(b1['pos'] - b2['pos']) < 100:
        print('  Near each other: len=' + str(b1['length']) + ' and len=' + str(b2['length']))

# List all blanks with context
print('\nAll blank fields:')
for b in blanks:
    pos = b['pos']
    para_start = content.rfind('<w:p>', max(0, pos-1000), pos)
    if para_start < 0:
        para_start = content.rfind('<w:p ', max(0, pos-1000), pos)
    para_end = content.find('</w:p>', pos)
    if para_start >= 0 and para_end > 0:
        para_xml = content[para_start:para_end+6]
        para_texts = re.findall(r'<w:t[^>]*>([^<]{1,150})</w:t>', para_xml)
        context = ''.join(para_texts)[:100]
    else:
        context = '(no context)'
    
    u_mark = 'U' if b['has_u'] else ' '
    print('  len=' + str(b['length']) + ' [' + u_mark + '] ' + context)
