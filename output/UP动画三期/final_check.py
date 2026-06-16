import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

runs = re.findall(r'<w:r>.*?</w:r>', content, re.DOTALL)

fields = []

for i, run in enumerate(runs):
    texts = re.findall(r'<w:t>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts).strip()
    
    if not full or not all(c == '_' for c in full):
        continue
    
    length = len(full)
    pos = content.find(run)
    
    # Get context
    para_start = content.rfind('<w:p>', max(0, pos-1000), pos)
    if para_start < 0:
        para_start = content.rfind('<w:p ', max(0, pos-1000), pos)
    para_end = content.find('</w:p>', pos)
    
    tr_start = content.rfind('<w:tr>', max(0, pos-2000), pos)
    tr_end = content.find('</w:tr>', pos)
    
    context = ''
    if tr_start >= 0 and tr_end > 0:
        tr_xml = content[tr_start:tr_end+7]
        row_texts = re.findall(r'<w:t[^>]*>([^<]{1,100})</w:t>', tr_xml)
        context = ' | '.join(row_texts)[:80]
    elif para_start >= 0 and para_end > 0:
        para_xml = content[para_start:para_end+6]
        para_texts = re.findall(r'<w:t[^>]*>([^<]{1,200})</w:t>', para_xml)
        context = ''.join(para_texts)[:80]
    else:
        context = '(no context found)'
    
    # Determine field type from context
    field_type = '未知'
    if '甲方' in context and '乙方' not in context:
        if '联系人' in context:
            field_type = '甲方-联系人'
        elif '联系电话' in context:
            field_type = '甲方-联系电话'
        elif '地址' in context:
            field_type = '甲方-地址'
        elif '邮箱' in context:
            field_type = '甲方-邮箱'
        elif '身份证' in context or '护照' in context:
            field_type = '甲方-身份证号'
        else:
            field_type = '甲方-名称'
    elif '乙方' in context and '甲方' not in context:
        if '联系人' in context:
            field_type = '乙方-联系人'
        elif '联系电话' in context:
            field_type = '乙方-联系电话'
        elif '地址' in context:
            field_type = '乙方-地址'
        elif '邮箱' in context:
            field_type = '乙方-邮箱'
        elif '身份证' in context or '护照' in context:
            field_type = '乙方-身份证号'
        else:
            field_type = '乙方-名称'
    elif 'UID' in context or 'uid' in context.lower():
        field_type = 'UID'
    elif '作品名称' in context or '授权作品' in context:
        field_type = '作品名称'
    elif '承诺方' in context:
        field_type = '承诺方'
    elif '日期' in context or '年' in context:
        field_type = '日期'
    elif '签署' in context and '盖章' in context:
        field_type = '签署页-名称'
    elif '附件' in context or '声明' in context:
        field_type = '附件字段'
    
    fields.append((length, field_type, context))

# Sort by field type
fields_sorted = sorted(fields, key=lambda x: x[1])

print('最终空格长度检查结果：')
print(f'{"字段类型":<20} {"长度":<8} {"上下文片段":<80}')
print(f'{"-"*110}')
for length, field_type, context in fields_sorted:
    status = "✅" if length >= 6 else "⚠️ 短"
    print(f'{field_type:<20} {length:<8} {context:<80} {status}')

print()
print(f'共 {len(fields)} 个填空字段')

# Check for any short ones
short = [f for f in fields if f[0] < 6]
if short:
    print(f'⚠️ 发现 {len(short)} 个字段长度不足：')
    for s in short:
        print(f'  {s[1]}: {s[0]} chars')
else:
    print('✅ 所有字段长度均 ≥ 6')
