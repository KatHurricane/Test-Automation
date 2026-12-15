from ast import arg
import xml.etree.ElementTree as ET
from xml.etree.ElementTree import Element
import argparse
from pathlib import Path
import _io
from dataclasses import dataclass


def read_xml_file(xml_file: Path) -> Element[str]:
    parsed = ET.parse(xml_file)
    return parsed.getroot()

def get_protocol_test_script_reference(root: Element[str]) -> list[list[str]]:
    file_path: list[list[str]] = []
    for child in root.iter('protocol'):
        protocol = child.attrib
        edited_protocol = ''
        for keys, values in protocol.items():
            edited_protocol += f'{keys}="{values}" '

        https_links = child.find('test-script-reference')

        https_path = https_links.text # ????????????????????
        if https_path is None:
            raise AttributeError('No link was provided') #---------------------- add a better text

        file = "".join(https_path.partition("test_cases")[1:])
        if not file.endswith('.py'):
            file = file.rsplit('" t')[0]
            file = file.replace('/<span style="font-size: 10pt;line-height: 1.5;">', '')
            file = file.rsplit('<')[0]
        file_path.append([edited_protocol, file])
    return file_path

@dataclass
class ProtocolInfo:
    protocol:str
    url:str

def add_values_to_dictionary(file_path_dictionary: dict[str, ProtocolInfo], key: str, file_path: str, protocol: str) -> dict[str, ProtocolInfo]:
    if key in file_path_dictionary:
        print(type(ProtocolInfo(protocol=protocol, url=file_path)))
        file_path_dictionary[key] += [ProtocolInfo(protocol=protocol, url=file_path)]
    else:
        file_path_dictionary[key] = [ProtocolInfo(protocol=protocol, url=file_path)]
    return file_path_dictionary

def sort_file_by_setup(f: _io.TextIOWrapper) -> str:
    for line in f:
        if "Title" in line and "Semi-automated" in line:
            return "semi-automated"
        if "Setup:" in line:
            file_name = line.lower().replace("setup:", "").replace(" (powerfail)", "").replace("-bibag", "").replace(" ", "")
            return file_name
    return 'unknown'

def write_to_XML(file_path_dictionary: dict[str, ProtocolInfo]):
    for key, value in file_path_dictionary.items():
        Path(f'task/xml_files').mkdir(parents=True, exist_ok=True)
        path_new_xml_file = Path(f'task/xml_files/{key.strip('\n')}.xml')
        f = path_new_xml_file.open('w')
        for info in value:
            f.write(f'''
            <protocol {info.protocol}>
                <test-script-reference>{info.url}</test-script-reference>
            </protocol>
            ''')
        f.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Program takes xml file and splits all test cases into smaller xml files')
    parser.add_argument('--xml_file', required=True, help='Path to xml file')
    parser.add_argument('--path', required=True, help='Path from code to test folder')
    args: argparse.Namespace = parser.parse_args()
    if not args.xml_file.endswith('.xml'):
        parser.error('provided --xml_file value is not a link to xml file')
    print(type(args.path))

    root = read_xml_file(args.xml_file)
    file_path = get_protocol_test_script_reference(root)
    file_path_dictionary: dict[str, ProtocolInfo] = dict()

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
            setup = sort_file_by_setup(f)  
        file_path_dictionary = add_values_to_dictionary(file_path_dictionary, setup, file, protocol)    

    f.close()
    write_to_XML(file_path_dictionary)