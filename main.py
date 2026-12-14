import xml.etree.ElementTree as ET
import argparse
from pathlib import Path


def read_xml_file(xml_file):
    path_xml_file = Path(xml_file)
    with path_xml_file.open() as f:
        xml_data = f.read()
    root = ET.fromstring(xml_data)
    return root

def get_test_script_reference(root):
    file_path = []
    for child in root.iter("protocol"):
        protocol = child.attrib
        edited_protocol = ''
        for keys, values in protocol.items():
            edited_protocol += f'{keys}="{values}" '

        https_links = child.find('test-script-reference').text
        file = "".join(https_links.partition("test_cases")[1:])
        if not file.endswith(".py"):
            file = file.rsplit('" t')[0]
            file = file.replace('/<span style="font-size: 10pt;line-height: 1.5;">', '')
            file = file.rsplit('<')[0]
        file_path.append([edited_protocol, file])
    return file_path

def adding_values_to_dictionary(dictionary, key, value, protocol):
    if key in dictionary:
        dictionary[key] += (protocol, value)
    else:
        dictionary[key] = (protocol, value)
    return dictionary

def sorting_values(f, file, file_dictionary, edited_protocol):
    for line in f:
        if "Title" in line and "Semi-automated" in line:
            adding_values_to_dictionary(file_dictionary, "semi-automated", file, edited_protocol)
            break
        if "Setup:" in line:
            file_name = line.lower().replace("setup:", "").replace(" (powerfail)", "").replace("-bibag", "").replace(" ", "")
            adding_values_to_dictionary(file_dictionary, file_name, file, edited_protocol)
            break

def write_to_XML(dictionary):
    for key, value in dictionary.items():
        Path(f'task/xml_files').mkdir(parents=True, exist_ok=True)
        path_new_xml_file = Path(f'task/xml_files/{key.strip('\n')}.xml')
        f = path_new_xml_file.open('w')
        for i in range(0, len(value)):
            if i % 2 == 0:
                f.write(f'<protocol {value[i]}>')
            else:
                 f.write(f'''
    <test-script-reference>{value[i]}</test-script-reference>
</protocol>
''')
        f.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("xml_file", help="Path to xml file")
    parser.add_argument("path", help="Path from code to test folder")
    args = parser.parse_args()

    root = read_xml_file(args.xml_file)
    file_path = get_test_script_reference(root)
    file_dictionary = dict()
    number = 0

    for protocol, file in file_path:
        #f'task/TestAutomation 4/{file}'
        path_python_file = Path(f'{args.path}{file}')
        try:
            f = path_python_file.open()
        except FileNotFoundError:
            #OSError ---- should i keep/add this to except? 
            adding_values_to_dictionary(file_dictionary, "unknown", file, protocol)
        sorting_values(f, file, file_dictionary, protocol)
        number += 1
    
    f.close() 
    write_to_XML(file_dictionary)