import xml.etree.ElementTree as ET
import argparse
import _io
from xml.etree.ElementTree import Element
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict


def read_xml_file(xml_file: Path) -> Element[str]:
    parsed = ET.parse(xml_file)
    return parsed.getroot()

def get_protocol_test_script_reference(root: Element[str]) -> list[list[str]]:
    protocol_info: list[list[str]] = []
    for child in root.iter('protocol'):
        protocol = child.attrib
        protocol_attributes = ''
        for keys, values in protocol.items():
            protocol_attributes += f'{keys}="{values}" '

        https_links = child.find('test-script-reference')
        if https_links is None:
            raise AttributeError('No test-script-reference atribute') #---------------------- add a better text
        https_path = https_links.text

        if https_path is None:
            raise AttributeError('No link was provided') #---------------------- add a better text

        if 'test_cases' in https_path:
            test_script_path = "".join(https_path.partition("test_cases")[1:])
            if not test_script_path.endswith('.py'):
                test_script_path = test_script_path.rsplit('" t')[0]
                test_script_path = test_script_path.replace('/<span style="font-size: 10pt;line-height: 1.5;">', '')
                test_script_path = test_script_path.rsplit('<')[0]
            protocol_info.append([protocol_attributes, test_script_path])
        else:
            print(f'Test scripth path, does not have "test_cases" in link: {https_path}')
    return protocol_info

@dataclass
class ProtocolInfo:
    protocol:str
    url:str

def add_values_to_dictionary(protocols_by_setup: dict[str, list[ProtocolInfo]], key: str, file_path: str, protocol: str) -> dict[str, list[ProtocolInfo]]:
    protocols_by_setup[key].append(ProtocolInfo(protocol=protocol, url=file_path))
    return protocols_by_setup

def find_file_by_setup(f: _io.TextIOWrapper) -> str:
    for line in f:
        if "Title" in line and "Semi-automated" in line:
            return "semi-automated"
        if "Setup:" in line:
            file_name = line.lower()
            file_name = file_name.replace("setup:", "")
            file_name_list = file_name.split(" ")
            while "" in file_name_list: file_name_list.remove("")
            file_name = file_name_list[0]
            file_name = file_name.replace("-bibag", "") # ????????? should i keep it this way? or make that any symbols (spcific) symbols split the name... maybe it's need to have a symbol...
            return file_name
    return 'unknown'

def write_to_XML(protocols_by_setup: dict[str, list[ProtocolInfo]], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for key, value in protocols_by_setup.items():
        path_new_xml_file = Path(f'{output_dir}/{key.strip('\n')}.xml')
        f = path_new_xml_file.open('w') 
        for info in value:
            f.write(f'''
            <protocol {info.protocol}>
                <test-script-reference>{info.url}</test-script-reference>
            </protocol>
            ''')
        f.close()
    print(f'Files where created in directort: {output_dir}')

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Program takes xml file and splits all test cases into smaller xml files')
    parser.add_argument('--xml_file', type=Path, required=True, help='Path to xml file')
    parser.add_argument('--path', type=Path, required=True, help='Path from code to test folder')
    parser.add_argument('--output_dir', type=Path, default='task/xml_files', help='Path from where code is placed to where output will be generated')
    args: argparse.Namespace = parser.parse_args()
    xml_file: Path = args.xml_file
    dir_path: Path = args.path

    if xml_file.suffix != ".xml" or not xml_file.exists() or not xml_file.is_file():
        parser.error('provided --xml_file value is not a link to xml file')
    if not dir_path.exists() or not dir_path.is_dir():
            parser.error('provided --path is not a link to directory')

    root = read_xml_file(xml_file)
    protocol_info = get_protocol_test_script_reference(root)
    protocols_by_setup: dict[str, list[ProtocolInfo]] = defaultdict(list)

    for protocol, file_path in protocol_info:
        path_to_the_file = Path(file_path)
        path_python_file = dir_path / path_to_the_file
        try:
            f = path_python_file.open()
        except Exception as exp:
            print(f'Failed to open file with an error: {exp}')
            setup = 'unknown'
        else:
            setup = find_file_by_setup(f)  
        protocols_by_setup = add_values_to_dictionary(protocols_by_setup, setup, file_path, protocol)    

    f.close()
    write_to_XML(protocols_by_setup, args.output_dir)