import xml.etree.ElementTree as ET
from task.xml_file import XMLFile


xml = XMLFile()
xml_file = xml.get_XML_file()

with open(xml_file, 'rb') as f:
    xml_data = f.read()

# xml.etree.ElementTree.ParseError: not well-formed (invalid token): line 1, column 4
root = ET.fromstring(xml_data)
file_path = []
for child in root.iter('test-script-reference'):
    #child.attrib
    https_links = child.text
    file = https_links[https_links.find('test_cases'):]

    #should i trim the last part of the link?
    if file[-1] != 'y':
        file = file[:file.find('"')]
        file = file.replace('<br/', '')

    file_path.append(file)
    
for file in file_path:
    print(file)