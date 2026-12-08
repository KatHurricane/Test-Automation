import xml.etree.ElementTree as ET
#TODO: first read xml and get file name

xml_file = 

with open(xml_file, 'rb') as f:
    xml_data = f.read()

# xml.etree.ElementTree.ParseError: not well-formed (invalid token): line 1, column 4
root = ET.fromstring(xml_data)
file_path = []
for child in root.iter('test-script-reference'):
    https_links = child.text
    file_path.append(https_links[https_links.find('test_cases'):])
    
print(file_path)