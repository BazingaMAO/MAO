import zipfile
import shutil
import os
import re

from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def get_parent_element(elem, tag_name):
    """Find ancestor with given tag name"""
    parent = elem.getparent()
    while parent is not None:
        if parent.tag == f'{{{W_NS}}}{tag_name}':
            return parent
        parent = parent.getparent()
    return None

def get_element_text(elem):
    """Get all text from an element"""
    texts = []
    for t in elem.iter(f'{{{W_NS}}}t'):
        if t.text:
            texts.append(t.text)
    return ''.join(texts)

def determine_field_type_v2(r_elem):
    """Determine field type based on paragraph or table cell context"""
    
    # Try paragraph context first
    p = get_parent_element(r_elem, 'p')
    if p is not None:
        para_text = get_element_text(p)
    else:
        para_text = ''
    
    # Try table cell context
    tc = get_parent_element(r_elem, 'tc')
    tr = get_parent_element(r_elem, 'tr') if tc else None
    
    cell_text = get_element_text(tc) if tc is not None else ''
    row_text = get_element_text(tr) if tr is not None else ''
    
    # Combined context for matching
    combined = para_text + ' ' + cell_text + ' ' + row_text
    before = para_text[:para_text.find('_')] if '_' in para_text else para_text
    
    # Field definitions with patterns and target lengths
    fields = [
        # (pattern, field_name, target_length)
        (r'甲方[：:]', '甲方名称', 20),
        (r'乙方[：:]', '乙方名称', 20),
        (r'身份证号|护照号码|证件号码', '身份证号', 20),
        (r'联系地址|地址[：:]', '联系地址', 40),
        (r'联系人', '联系人', 15),
        (r'联系电话|电话[：:]', '联系电话', 15),
        (r'联系邮箱|邮箱[：:]', '联系邮箱', 25),
        (r'作品名称|授权作品|《.*》', '作品名称', 25),
        (r'UID', 'UID', 12),
        (r'声明人.*签字|签字捺印|声明人[：:]', '声明人签字', 20),
        (r'承诺方', '承诺方', 20),
        (r'签署日期|日期[：:]', '签署日期', 6),
        (r'年\s*__', '签约年', 6),
        (r'月\s*__', '签约月', 4),
        (r'日\s*__', '签约日', 4),
        (r'授权期限|上线.*\d+.*年|正式上线', '授权年限', 6),
        (r'总集数|集数.*__|不少于.*集', '集数', 6),
        (r'时长.*__|分钟', '时长', 6),
        (r'分成比例|比例.*__|甲方.*乙方.*%', '分成比例', 6),
        (r'结算周期', '结算周期', 6),
        (r'更新周期', '更新周期', 6),
        (r'AI.*披露|披露.*小时|小时.*内', 'AI披露时限', 6),
    ]
    
    for pattern, field_name, length in fields:
        if re.search(pattern, combined) or re.search(pattern, before) or re.search(pattern, row_text):
            return field_name, length
    
    # Check if in table cell (likely contact info)
    if tc is not None:
        # Check neighboring cells in the same row
        if tr is not None:
            for cell in tr.iter(f'{{{W_NS}}}tc'):
                if cell is tc:
                    continue
                cell_txt = get_element_text(cell)
                for pattern, field_name, length in fields:
                    if re.search(pattern, cell_txt):
                        return field_name, length
    
    # Default
    return '未知', 15

def extend_blanks_v2(doc_path):
    tree = ET.parse(doc_path)
    root = tree.getroot()
    
    modified = 0
    field_stats = {}
    
    for r_elem in root.iter(f'{{{W_NS}}}r'):
        texts = list(r_elem.iter(f'{{{W_NS}}}t'))
        if not texts:
            continue
        
        run_text = ''.join(t.text or '' for t in texts).strip()
        
        if not run_text or not all(c == '_' for c in run_text):
            continue
        
        field_name, target_length = determine_field_type_v2(r_elem)
        current_length = len(run_text)
        
        if current_length < target_length:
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
    
    extract_dir = 'contract_extend_v2_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    doc_path = os.path.join(extract_dir, 'word/document.xml')
    modified, stats = extend_blanks_v2(doc_path)
    
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(extract_dir):
            for file in files:
                file_path = os.path.join(root_dir, file)
                arc_name = os.path.relpath(file_path, extract_dir)
                zf.write(file_path, arc_name)
    
    shutil.rmtree(extract_dir)
    
    print(f'Total fields extended: {modified}')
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
