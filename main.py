import xml.etree.ElementTree as ET
import sys
from pathlib import Path


def read_xml_file():
    #run file
    #python main.py 'xml file link'
    xml_file = sys.argv[1] #--- what if not a file??? what if not .xml file? what if no file exist
    path_xml_file = Path(xml_file)
    with path_xml_file.open() as f:
        xml_data = f.read()
    root = ET.fromstring(xml_data)
    return root

def get_test_script_reference(root):
    file_path = []
    for child in root.iter('test-script-reference'):
        #child.attrib
        https_links = child.text #if 'test-script-reference' has no value it's empty?
        file = https_links[https_links.find('test_cases'):]

        if not file.endswith(".py"):
            file = file[:file.find('" t')]
            file = file.replace('<br/', '')
            file = file.replace('/<span style="font-size: 10pt;line-height: 1.5;">', '')
            file = file.replace('</span', '')
        file_path.append(file)
    return file_path

def get_protocol(root, line):
    line_number = 0
    for child in root.iter("protocol"):
        if line_number == line:
            return child.attrib
        line_number += 1

def write_to_XML(dictionary):
    for key, value in dictionary.items():
        Path(f'task/xml_files').mkdir(parents=True, exist_ok=True)
        path_new_xml_file = Path(f'task/xml_files/{key.strip('\n')}.xml')
        path_new_xml_file.open('w').write(value)

def sorting_values(f, file, file_dictionary, edited_protocol):
    for line in f:
        if "Title" in line and "Semi-automated" in line:
            adding_values_to_dictionary(file_dictionary, "semi-automated", file, edited_protocol)
            break
        if "Setup:" in line:
            file_name = line.lower().replace("setup:", "").replace(" (powerfail)", "").replace("-bibag", "").replace(" ", "")
            adding_values_to_dictionary(file_dictionary, file_name, file, edited_protocol)
            break

def adding_values_to_dictionary(dictionary, key, value, protocol):
    text = f'''<protocol {protocol}>
    <test-script-reference>{value}</test-script-reference>
</protocol>
'''
    if key in dictionary:
        dictionary[key] += text
    else:
        dictionary[key] = text
    return dictionary

if __name__ == "__main__":
    root = read_xml_file()
    file_path = get_test_script_reference(root)
    file_dictionary = dict()
    number = 0
    for file in file_path:
        path_python_file = Path(f'task/TestAutomation 4/{file}') #---- what if diferent path to file?
        protocol = get_protocol(root, number)
        edited_protocol = ''
        for keys, values in protocol.items():
            edited_protocol += f'{keys}="{values}" '
        try:
            f = path_python_file.open()
        except FileNotFoundError:
            #OSError ---- should i keep/add this to except? 
            adding_values_to_dictionary(file_dictionary, "unknown", file, edited_protocol)
        sorting_values(f, file, file_dictionary, edited_protocol)
        number += 1
    f.close() #is this correct place to close? 
    write_to_XML(file_dictionary)