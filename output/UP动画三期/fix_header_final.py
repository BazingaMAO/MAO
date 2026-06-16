import zipfile
import shutil
import os
from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def fix_header_complete(header_path):
    """Completely fix header: merge 【XXX】 into single blank run with underline"""
    tree = ET.parse(header_path)
    root = tree.getroot()
    
    all_p = list(root.iter(f'{{{W_NS}}}p'))
    
    for p in all_p:
        all_r = list(p.iter(f'{{{W_NS}}}r'))
        
        # Find contiguous runs that together form 【XXX】 or similar
        i = 0
        while i < len(all_r):
            r = all_r[i]
            texts = list(r.iter(f'{{{W_NS}}}t'))
            run_text = ''.join(t.text or '' for t in texts)
            
            # Check if this run is part of a bracket group
            if '【' in run_text or '】' in run_text or 'XXX' in run_text:
                # Find all contiguous runs that are part of this group
                group = [r]
                j = i + 1
                while j < len(all_r):
                    next_r = all_r[j]
                    next_texts = list(next_r.iter(f'{{{W_NS}}}t'))
                    next_text = ''.join(t.text or '' for t in next_texts)
                    
                    # Check if next run is also part of bracket/XXX group
                    if '【' in next_text or '】' in next_text or 'XXX' in next_text:
                        group.append(next_r)
                        j += 1
                    else:
                        break
                
                # Also check previous run
                if i > 0:
                    prev_r = all_r[i-1]
                    prev_texts = list(prev_r.iter(f'{{{W_NS}}}t'))
                    prev_text = ''.join(t.text or '' for t in prev_texts)
                    if '【' in prev_text or '】' in prev_text or 'XXX' in prev_text:
                        # Previous is part of group, already handled
                        pass
                
                if len(group) > 1 or 'XXX' in run_text or '【' in run_text or '】' in run_text:
                    # Clear all runs in group except the first
                    # Replace first run with blank + underline
                    first_r = group[0]
                    
                    # Clear text in all group runs
                    for gr in group:
                        gr_texts = list(gr.iter(f'{{{W_NS}}}t'))
                        for t in gr_texts:
                            t.text = ''
                        # Remove underline from extra runs
                        grPr = gr.find(f'{{{W_NS}}}rPr')
                        if grPr is not None:
                            u = grPr.find(f'{{{W_NS}}}u')
                            if u is not None:
                                grPr.remove(u)
                    
                    # Set first run to blank with underline
                    first_texts = list(first_r.iter(f'{{{W_NS}}}t'))
                    if first_texts:
                        first_texts[0].text = ' ' * 15  # 15 spaces
                        if len(first_texts) > 1:
                            for t in first_texts[1:]:
                                t.text = ''
                    
                    # Add underline to first run
                    rPr = first_r.find(f'{{{W_NS}}}rPr')
                    if rPr is None:
                        rPr = ET.SubElement(first_r, f'{{{W_NS}}}rPr')
                    u = rPr.find(f'{{{W_NS}}}u')
                    if u is None:
                        u = ET.SubElement(rPr, f'{{{W_NS}}}u')
                        u.set(f'{{{W_NS}}}val', 'single')
                    
                    # Remove other runs in group from paragraph
                    for gr in group[1:]:
                        p.remove(gr)
                    
                    # Refresh list since we modified it
                    all_r = list(p.iter(f'{{{W_NS}}}r'))
                    i = 0  # Restart scan
                    continue
            
            i += 1
    
    tree.write(header_path, xml_declaration=True, encoding='UTF-8', standalone=True)

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_header_final_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    header_path = os.path.join(extract_dir, 'word/header1.xml')
    fix_header_complete(header_path)
    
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
