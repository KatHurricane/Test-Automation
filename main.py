import xml.etree.ElementTree as ET
from xml.etree.ElementTree import Element
import argparse
from pathlib import Path


def read_xml_file(xml_file: Path) -> Element[str]:
    parsed = ET.parse(xml_file)
    return parsed.getroot()

def get_test_script_reference(root: Element[str]) -> list[list[str]]:
    file_path: list[list[str]] = []
    for child in root.iter('protocol'):
        protocol = child.attrib
        edited_protocol = ''
        for keys, values in protocol.items():
            edited_protocol += f'{keys}="{values}" '

        https_links = child.find('test-script-reference')
        if https_links is None:
            raise Exception ('No link provided') #---------------------- add a better text
        https_path = https_links.text
        file = "".join(https_path.partition("test_cases")[1:]) #??????
        if not file.endswith('.py'):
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

def sorting_values(f):
    for line in f:
        if "Title" in line and "Semi-automated" in line:
            return "semi-automated"
        if "Setup:" in line:
            file_name = line.lower().replace("setup:", "").replace(" (powerfail)", "").replace("-bibag", "").replace(" ", "")
            return file_name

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
    parser = argparse.ArgumentParser(description='Program takes xml file and splits all test cases into smaller xml files')
    parser.add_argument('--xml_file', type=Path, required=True, help='Path to xml file')
    parser.add_argument('--path', type=Path, required=True, help='Path from code to test folder')
    args = parser.parse_args()
    # parser.error('Type needs to be Path')

    root = read_xml_file(args.xml_file)
    file_path = get_test_script_reference(root)
    file_dictionary = dict()
    number = 0

    for protocol, file in file_path:
        path_to_the_file = Path(file)
        path_python_file = args.path / path_to_the_file
        try:
            f = path_python_file.open()
        except FileNotFoundError:
            #OSError ---- should i keep/add this to except? 
            #---- and print or something
            setup = 'unknown'
        else:
            setup = sorting_values(f)        
    
        file_dictionary = adding_values_to_dictionary(file_dictionary, setup, file, protocol)
        number += 1
    
    f.close() 
    write_to_XML(file_dictionary)