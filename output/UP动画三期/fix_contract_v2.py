import zipfile
import shutil
import os
import re

from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
XML_NS = 'http://www.w3.org/XML/1998/namespace'

def is_inside_table_cell(elem):
    parent = elem.getparent()
    while parent is not None:
        if parent.tag == f'{{{W_NS}}}tc':
            return True
        parent = parent.getparent()
    return False

def copy_element(src_elem):
    return ET.fromstring(ET.tostring(src_elem))

def process_document(doc_path):
    tree = ET.parse(doc_path)
    root = tree.getroot()
    
    all_r = list(root.iter(f'{{{W_NS}}}r'))
    modified_count = 0
    bracket_count = 0
    
    for r_elem in all_r:
        rPr = r_elem.find(f'{{{W_NS}}}rPr')
        t_elems = list(r_elem.findall(f'{{{W_NS}}}t'))
        
        if not t_elems:
            continue
        
        texts = [t.text or '' for t in t_elems]
        combined_text = ''.join(texts)
        
        if '【' not in combined_text and '】' not in combined_text:
            continue
        
        bracket_count += 1
        in_table = is_inside_table_cell(r_elem)
        
        # Replace 【xxx】 with underscores
        def bracket_replacer(match):
            inner = match.group(1)
            length = max(len(inner) + 2, 6)
            return '_' * length
        
        new_text = re.sub(r'【([^】]*)】', bracket_replacer, combined_text)
        new_text = new_text.replace('【', '').replace('】', '')
        
        # Split by underscore segments
        segments = re.split(r'(_+)', new_text)
        segments = [s for s in segments if s]
        
        if len(segments) == 0:
            continue
        
        # If only one segment
        if len(segments) == 1:
            seg = segments[0]
            is_underscore = all(c == '_' for c in seg)
            
            # Update first t element, clear others
            if t_elems:
                t_elems[0].text = seg
                for t in t_elems[1:]:
                    t.text = ''
            
            # Handle underline formatting
            if is_underscore and not in_table:
                if rPr is None:
                    rPr = ET.SubElement(r_elem, f'{{{W_NS}}}rPr')
                u = rPr.find(f'{{{W_NS}}}u')
                if u is None:
                    u = ET.SubElement(rPr, f'{{{W_NS}}}u')
                    u.set(f'{{{W_NS}}}val', 'single')
            elif is_underscore and in_table:
                if rPr is not None:
                    u = rPr.find(f'{{{W_NS}}}u')
                    if u is not None:
                        rPr.remove(u)
            else:
                if rPr is not None:
                    u = rPr.find(f'{{{W_NS}}}u')
                    if u is not None:
                        rPr.remove(u)
            continue
        
        # Multiple segments - split the run
        parent = r_elem.getparent()
        idx = list(parent).index(r_elem)
        
        for seg in segments:
            new_r = ET.Element(f'{{{W_NS}}}r')
            
            # Copy rPr
            if rPr is not None:
                new_rPr = copy_element(rPr)
                new_r.append(new_rPr)
            else:
                new_rPr = ET.SubElement(new_r, f'{{{W_NS}}}rPr')
            
            is_underscore = all(c == '_' for c in seg)
            
            if is_underscore:
                if in_table:
                    # Table: remove underline (avoid double line)
                    u = new_rPr.find(f'{{{W_NS}}}u')
                    if u is not None:
                        new_rPr.remove(u)
                else:
                    # Non-table: add underline for fillable blanks
                    u = new_rPr.find(f'{{{W_NS}}}u')
                    if u is None:
                        u = ET.SubElement(new_rPr, f'{{{W_NS}}}u')
                        u.set(f'{{{W_NS}}}val', 'single')
            else:
                # Non-underscore text: remove any underline
                u = new_rPr.find(f'{{{W_NS}}}u')
                if u is not None:
                    new_rPr.remove(u)
            
            new_t = ET.SubElement(new_r, f'{{{W_NS}}}t')
            new_t.text = seg
            if seg and (seg[0].isspace() or seg[-1].isspace()):
                new_t.set(f'{{{XML_NS}}}space', 'preserve')
            
            parent.insert(idx, new_r)
            idx += 1
        
        parent.remove(r_elem)
        modified_count += 1
    
    tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    print(f'Runs with brackets found: {bracket_count}')
    print(f'Runs split into multiple segments: {modified_count}')

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    doc_path = os.path.join(extract_dir, 'word/document.xml')
    process_document(doc_path)
    
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(extract_dir):
            for file in files:
                file_path = os.path.join(root_dir, file)
                arc_name = os.path.relpath(file_path, extract_dir)
                zf.write(file_path, arc_name)
    
    shutil.rmtree(extract_dir)
    print(f'Done: {dst}')

if __name__ == '__main__':
    main()
