import zipfile
import shutil
import os
import re

from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def is_inside_table_cell(elem):
    parent = elem.getparent()
    while parent is not None:
        if parent.tag == f'{{{W_NS}}}tc':
            return True
        parent = parent.getparent()
    return False

def get_paragraph_text(p_elem):
    """Extract all text from a paragraph"""
    texts = []
    for t in p_elem.iter(f'{{{W_NS}}}t'):
        if t.text:
            texts.append(t.text)
    return ''.join(texts)

def get_nearby_text(r_elem, direction='before', chars=100):
    """Get text before or after a run element within the same paragraph"""
    p = r_elem.getparent()
    while p is not None and p.tag != f'{{{W_NS}}}p':
        p = p.getparent()
    
    if p is None:
        return ''
    
    full_text = get_paragraph_text(p)
    
    # Find position of this run's text in paragraph
    run_texts = [t.text or '' for t in r_elem.iter(f'{{{W_NS}}}t')]
    run_text = ''.join(run_texts)
    
    idx = full_text.find(run_text)
    if idx < 0:
        return full_text[:chars]
    
    if direction == 'before':
        return full_text[max(0, idx-chars):idx]
    else:
        return full_text[idx+len(run_text):idx+len(run_text)+chars]

def determine_field_type(r_elem):
    """Determine what field type an underscore run belongs to based on context"""
    before = get_nearby_text(r_elem, 'before', 80)
    after = get_nearby_text(r_elem, 'after', 40)
    combined = before + after
    
    # Check for specific field patterns
    patterns = [
        (r'甲方[：:]', '甲方名称', 20),
        (r'乙方[：:]', '乙方名称', 20),
        (r'身份证号|护照号码', '身份证号', 20),
        (r'联系地址', '联系地址', 40),
        (r'联系人', '联系人', 15),
        (r'联系电话', '联系电话', 15),
        (r'联系邮箱', '联系邮箱', 25),
        (r'作品名称|授权作品', '作品名称', 25),
        (r'UID', 'UID', 12),
        (r'声明人.*签字|签字捺印', '声明人签字', 20),
        (r'承诺方', '承诺方', 20),
        (r'签署日期|日期[：:]', '签署日期', 6),  # Keep short
        (r'年\s*__', '签约年', 6),
        (r'月\s*__', '签约月', 4),
        (r'日\s*__', '签约日', 4),
        (r'授权期限.*\d+.*年', '授权年限', 6),
        (r'总集数|集数', '集数', 6),
        (r'时长|分钟', '时长', 6),
        (r'分成比例|比例', '分成比例', 6),
        (r'结算周期', '结算周期', 6),
        (r'更新周期', '更新周期', 6),
        (r'AI.*披露|披露.*小时|小时.*内', 'AI披露时限', 6),
    ]
    
    for pattern, field_name, length in patterns:
        if re.search(pattern, combined) or re.search(pattern, before):
            return field_name, length
    
    # Default - if can't determine, check if in header area vs body
    p = r_elem.getparent()
    while p is not None and p.tag != f'{{{W_NS}}}p':
        p = p.getparent()
    
    if p is not None:
        para_text = get_paragraph_text(p)
        # Check for attachment context
        if '声明' in para_text or '权利正当性' in para_text:
            return '附件通用', 20
        if '承诺' in para_text or '商业道德' in para_text:
            return '附件通用', 20
    
    return '未知', 15  # Default to medium length

def extend_blanks(doc_path):
    tree = ET.parse(doc_path)
    root = tree.getroot()
    
    modified = 0
    field_stats = {}
    
    for r_elem in root.iter(f'{{{W_NS}}}r'):
        texts = list(r_elem.iter(f'{{{W_NS}}}t'))
        if not texts:
            continue
        
        run_text = ''.join(t.text or '' for t in texts).strip()
        
        # Only process pure underscore runs
        if not run_text or not all(c == '_' for c in run_text):
            continue
        
        field_name, target_length = determine_field_type(r_elem)
        current_length = len(run_text)
        
        if current_length < target_length:
            # Extend the text
            new_text = '_' * target_length
            for t in texts:
                t.text = new_text if t == texts[0] else ''
            modified += 1
            
            if field_name not in field_stats:
                field_stats[field_name] = {'count': 0, 'old': current_length, 'new': target_length}
            field_stats[field_name]['count'] += 1
    
    tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    return modified, field_stats

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_extend_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    doc_path = os.path.join(extract_dir, 'word/document.xml')
    modified, stats = extend_blanks(doc_path)
    
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(extract_dir):
            for file in files:
                file_path = os.path.join(root_dir, file)
                arc_name = os.path.relpath(file_path, extract_dir)
                zf.write(file_path, arc_name)
    
    shutil.rmtree(extract_dir)
    
    print(f'Fields extended: {modified}')
    print()
    print('Field length adjustments:')
    print(f'{"Field":<20} {"Count":<8} {"Old Len":<10} {"New Len":<10}')
    print(f'{"-"*50}')
    for field, info in sorted(stats.items()):
        print(f'{field:<20} {info["count"]:<8} {info["old"]:<10} {info["new"]:<10}')
    print()
    print(f'Done: {dst}')

if __name__ == '__main__':
    main()
