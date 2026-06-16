import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find specific table cells with underline
tc_pattern = r'<w:tc>(.*?<w:u .*?.*?)</w:tc>'
tcs = re.findall(tc_pattern, content, re.DOTALL)

print(f'Table cells containing <w:u>: {len(tcs)}')
for i, tc in enumerate(tcs):
    # Extract human-readable text from the cell
    texts = re.findall(r'<w:t[^>]*>([^\u003c]{2,})</w:t>', tc)
    print(f'  Cell {i}: {texts}')

# Also check the specific "集" / "分钟" issue
print()
print('Checking "集" and "分钟" underlines:')
for keyword in ['集', '分钟']:
    pattern = r'<w:r[^>]*>([^<]*<w:u .*?)<w:t[^>]*>' + keyword + r'</w:t>.*?</w:r>'
    matches = re.findall(pattern, content, re.DOTALL)
    print(f'  "{keyword}" appears in underlined run: {len(matches)} times')
    if matches:
        # Get parent context
        idx = content.find('<w:t>' + keyword + '</w:t>')
        context = content[max(0,idx-300):idx+300]
        in_tc = '<w:tc' in context
        print(f'    Context in table cell: {in_tc}')

# Find all "______月______日" patterns to check if the month/day chars are underlined
date_runs = re.findall(r'<w:r[^>]*>.*?</w:r>', content, re.DOTALL)
for run in date_runs:
    if '______月______日' in run or '______月' in run or '月______日' in run:
        has_u = '<w:u ' in run or '<w:u/>' in run
        if has_u:
            texts = re.findall(r'<w:t[^>]*>(.*?)</w:t>', run, re.DOTALL)
            print(f'\nDate run text: {texts}, underlined: {has_u}')
            break

# Check "动画剧集授权合作合同" underline
idx = content.find('动画剧集授权合作合同')
if idx > 0:
    context = content[max(0,idx-200):idx+200]
    has_u = '<w:u ' in context
    print(f'\n"动画剧集授权合作合同" has underline in context: {has_u}')
    # Check if this is the title (first paragraph) - the original doc might have had underline already
    is_first_para = context.count('</w:p>') <= 1
    print(f'Is in first paragraph (title): {is_first_para}')

print()
print('Summary:')
print('- Table cells with underline: Need manual fix if > 0 and contains actual fillable blanks')
print('- "动画剧集授权合作合同" underline: Check if original had formatting')
print('- "集"/"分钟" underline: Likely from "______集" / "______分钟" where the unit is in same run')
