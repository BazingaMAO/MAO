import zipfile
import xml.etree.ElementTree as ET
import re
import shutil
import os

# File paths
src_file = '动画剧集授权合作合同（独家）-V2-20260522法务拟定.docx'
dst_file = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'

# Unzip
extract_dir = 'contract_temp'
if os.path.exists(extract_dir):
    shutil.rmtree(extract_dir)
os.makedirs(extract_dir)

with zipfile.ZipFile(src_file, 'r') as z:
    z.extractall(extract_dir)

# Read and parse document.xml
doc_xml_path = os.path.join(extract_dir, 'word/document.xml')

# Need to preserve original namespaces
# Read raw content first to check namespaces
with open(doc_xml_path, 'r', encoding='utf-8') as f:
    raw_content = f.read()

# Parse with namespace handling
# Use lxml if available for getparent(), otherwise use ElementTree iter approach
try:
    from lxml import etree as lxml_ET
    tree = lxml_ET.parse(doc_xml_path)
    root = tree.getroot()
    HAS_LXML = True
except ImportError:
    tree = ET.parse(doc_xml_path)
    root = tree.getroot()
    HAS_LXML = False

# Namespace mapping
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

# Function to check if an element is inside a table cell (w:tc)
def is_inside_table_cell(elem):
    """Check if the element is inside a w:tc (table cell)"""
    if HAS_LXML:
        parent = elem.getparent()
        while parent is not None:
            if parent.tag == f'{{{W_NS}}}tc':
                return True
            if parent.tag == f'{{{W_NS}}}tbl':
                return True  # Inside table but maybe not cell? still skip
            parent = parent.getparent()
        return False
    else:
        # For ElementTree, we need to search more carefully
        # We'll check all ancestors by traversing from root
        def find_element_path(current, target, path):
            if current is target:
                return path
            for child in current:
                result = find_element_path(child, target, path + [child])
                if result is not None:
                    return result
            return None
        
        path = find_element_path(root, elem, [root])
        if path:
            for ancestor in path:
                if ancestor.tag == f'{{{W_NS}}}tc' or ancestor.tag == f'{{{W_NS}}}tbl':
                    return True
        return False

# Find all w:t elements
count_table_skipped = 0
count_replaced = 0

for t_elem in root.iter(f'{{{W_NS}}}t'):
    if not t_elem.text:
        continue
    
    original = t_elem.text
    
    # Check if this text element is inside a table
    in_table = is_inside_table_cell(t_elem)
    
    if in_table:
        # For table cells: remove 【】 but do NOT add underline formatting
        new_text = re.sub(r'【([^】]*)】', lambda m: '_' * max(len(m.group(1)) + 2, 6), original)
        new_text = new_text.replace('【', '').replace('】', '')
        if new_text != original:
            t_elem.text = new_text
            count_table_skipped += 1
        continue
    
    # For non-table text: replace with underline formatting
    def replacer(match):
        inner = match.group(1)
        length = max(len(inner) + 2, 6)
        return '_' * length
    
    new_text = re.sub(r'【([^】]*)】', replacer, original)
    new_text = new_text.replace('【', '').replace('】', '')
    
    if new_text != original:
        t_elem.text = new_text
        count_replaced += 1
        
        # Add underline formatting ONLY for non-table text
        if HAS_LXML:
            r_elem = t_elem.getparent()
            if r_elem is not None and r_elem.tag == f'{{{W_NS}}}r':
                rPr = r_elem.find(f'{{{W_NS}}}rPr')
                if rPr is None:
                    rPr = lxml_ET.Element(f'{{{W_NS}}}rPr')
                    r_elem.insert(0, rPr)
                # Check if underline already exists
                existing_u = rPr.find(f'{{{W_NS}}}u')
                if existing_u is None:
                    u = lxml_ET.SubElement(rPr, f'{{{W_NS}}}u')
                    u.set(f'{{{W_NS}}}val', 'single')
        else:
            # ElementTree approach - find parent
            for parent in root.iter():
                found = False
                for child in parent:
                    if child is t_elem:
                        if parent.tag == f'{{{W_NS}}}r':
                            rPr = parent.find(f'{{{W_NS}}}rPr')
                            if rPr is None:
                                rPr = ET.Element(f'{{{W_NS}}}rPr')
                                # Insert at beginning
                                parent.insert(0, rPr)
                            existing_u = rPr.find(f'{{{W_NS}}}u')
                            if existing_u is None:
                                u = ET.SubElement(rPr, f'{{{W_NS}}}u')
                                u.set(f'{{{W_NS}}}val', 'single')
                        found = True
                        break
                if found:
                    break

print(f'Table cells processed (no underline): {count_table_skipped}')
print(f'Non-table fields processed (with underline): {count_replaced}')

# Write back
if HAS_LXML:
    tree.write(doc_xml_path, xml_declaration=True, encoding='UTF-8', standalone=True)
else:
    tree.write(doc_xml_path, xml_declaration=True, encoding='UTF-8')

# Repack docx
with zipfile.ZipFile(dst_file, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root_dir, dirs, files in os.walk(extract_dir):
        for file in files:
            file_path = os.path.join(root_dir, file)
            arc_name = os.path.relpath(file_path, extract_dir)
            zf.write(file_path, arc_name)

# Cleanup
shutil.rmtree(extract_dir)

print(f'')
print(f'Done. Fixed file saved as: {dst_file}')
print(f'')
print(f'Changes in this fix:')
print(f'- Table cells: 【】 replaced with underscores but NO underline formatting')
print(f'- Non-table fields: 【】 replaced with underscores + underline formatting')
