import zipfile
import shutil
import os
from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def rebuild_header(header_path):
    """Rebuild header runs to have proper single blank"""
    tree = ET.parse(header_path)
    root = tree.getroot()
    
    all_p = list(root.iter(f'{{{W_NS}}}p'))
    
    for p in all_p:
        all_r = list(p)
        # Filter to only w:r elements
        all_r = [r for r in all_r if r.tag == f'{{{W_NS}}}r']
        
        # Collect runs to process
        new_runs = []
        skip_next = 0
        
        for i, r in enumerate(all_r):
            if skip_next > 0:
                skip_next -= 1
                continue
            
            texts = list(r.iter(f'{{{W_NS}}}t'))
            run_text = ''.join(t.text or '' for t in texts)
            
            # Check if this run contains bracket/XXX markers
            if '【' in run_text or '】' in run_text or 'XXX' in run_text:
                # This is part of a fillable blank group
                # Find how many consecutive runs form this group
                group = [r]
                j = i + 1
                while j < len(all_r):
                    next_r = all_r[j]
                    next_texts = list(next_r.iter(f'{{{W_NS}}}t'))
                    next_text = ''.join(t.text or '' for t in next_texts)
                    if '【' in next_text or '】' in next_text or 'XXX' in next_text:
                        group.append(next_r)
                        j += 1
                    else:
                        break
                
                # Remove all group runs from paragraph
                for gr in group:
                    if gr in p:
                        p.remove(gr)
                
                # Create a single clean run with spaces + underline
                new_r = ET.Element(f'{{{W_NS}}}r')
                
                # Add rPr with underline
                rPr = ET.SubElement(new_r, f'{{{W_NS}}}rPr')
                u = ET.SubElement(rPr, f'{{{W_NS}}}u')
                u.set(f'{{{W_NS}}}val', 'single')
                
                # Add text with spaces
                new_t = ET.SubElement(new_r, f'{{{W_NS}}}t')
                new_t.text = ' ' * 15
                new_t.set(f'{{{W_NS}}}space', 'preserve')
                
                new_runs.append(new_r)
                skip_next = len(group) - 1
            else:
                new_runs.append(r)
        
        # Replace paragraph content with new runs (keeping pPr if exists)
        # First remove all children
        for child in list(p):
            if child.tag != f'{{{W_NS}}}pPr':
                p.remove(child)
        
        # Re-add runs
        for nr in new_runs:
            p.append(nr)
    
    tree.write(header_path, xml_declaration=True, encoding='UTF-8', standalone=True)

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_header_rebuild_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    header_path = os.path.join(extract_dir, 'word/header1.xml')
    rebuild_header(header_path)
    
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
