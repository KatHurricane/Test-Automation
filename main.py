import xml.etree.ElementTree as ET
import argparse
from xml.etree.ElementTree import Element
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict
from typing import Iterator
# is there a good way to sort all imports?

class ProtocolError(Exception):
    '''Error related to xml files and protocols'''

def read_xml_file(xml_file: Path) -> Element[str]:
    parsed = ET.parse(xml_file)
    return parsed.getroot()

def get_protocol_test_script_reference(root: Element[str]) -> list[list[str]]:
    protocol_info: list[list[str]] = []
    for i, child in enumerate(root.iter('protocol')): # add that counts -- Inumerate something. Add to error messages
        protocol = child.attrib
        protocol_attributes = ''
        for keys, values in protocol.items():
            protocol_attributes += f'{keys}="{values}" '

        https_links = child.find('test-script-reference')
        if https_links is None:
            raise ProtocolError(f'No test-script-reference atribute in protocol: {i}')
        https_path = https_links.text

        if https_path is None:
            raise ProtocolError(f'No link was provided in test-script-reference: {i}')

        separator = 'test_cases'
        if separator not in https_path:
            print(f'Test scripth path, does not have "{separator}" in link: {https_path}')
            continue

        test_script_path = ''.join(https_path.partition(separator)[1:])
        if not test_script_path.endswith('.py'):
            test_script_path = test_script_path.rsplit('" t')[0]
            test_script_path = test_script_path.replace('/<span style="font-size: 10pt;line-height: 1.5;">', '')
            test_script_path = test_script_path.rsplit('<')[0]
        protocol_info.append([protocol_attributes, test_script_path, https_path])
    return protocol_info

def xml_information(root: Element[str]) -> str:
    xml_info = ET.tostring(root, encoding='utf8').decode('utf8')
    print(type(xml_info))
    xml_info_snippet = ''
    for letter in xml_info:
        xml_info_snippet += letter
        if '<protocols>' in xml_info_snippet:
            break
    return xml_info_snippet
        
def find_file_setup(f: Iterator[str]) -> str:
    for line in f:
        line = line.lower()
        if 'title' in line and 'semi-automated' in line:
            return 'semi-automated'
        if 'setup:' in line:
            setup = line.replace('setup:', '')
            setup = setup.split()[0]
            setup = setup.replace('-bibag', '') # ????????? should i keep it this way?
            return setup
    return 'unknown'

@dataclass
class ProtocolInfo:
    protocol:str
    url:str

def write_to_xml(protocols_by_setup: dict[str, list[ProtocolInfo]], output_dir: Path, xml_info) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for key, value in protocols_by_setup.items():
        path_new_xml_file = Path(f'{output_dir}/{key.strip('\n')}.xml')
        f = path_new_xml_file.open('w')
        f.write(xml_info)
        for info in value:
            f.write(f'''
            <protocol {info.protocol}>
                <test-script-reference>{info.url}</test-script-reference>
            </protocol>''')
        f.write('''
        </protocols>
    </dv-plan>
</ta-tool-export>''')
        f.close()
    print(f'Files where created in directort: {output_dir}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Program takes xml file and splits all test cases into smaller xml files')
    parser.add_argument('--xml_file', type=Path, required=True, help='Path to xml file')
    parser.add_argument('--path', type=Path, required=True, help='Path from code to test folder')
    parser.add_argument('--output_dir', type=Path, default='task/xml_files', help='Path from where code is placed to where output will be generated')
    args: argparse.Namespace = parser.parse_args()
    xml_file: Path = args.xml_file
    dir_path: Path = args.path

    if xml_file.suffix != '.xml' or not xml_file.exists() or not xml_file.is_file():
        parser.error('provided --xml_file value is not a link to xml file')
    if not dir_path.exists() or not dir_path.is_dir():
            parser.error('provided --path is not a link to directory')

    root = read_xml_file(xml_file)
    protocol_info = get_protocol_test_script_reference(root)
    xml_info = xml_information(root)
    protocols_by_setup: dict[str, list[ProtocolInfo]] = defaultdict(list)

    for protocol, file_path, original_path in protocol_info:
        path_to_the_file = Path(file_path)
        path_python_file = dir_path / path_to_the_file
        try:
            f = path_python_file.open()
        except Exception as exp:
            print(f'Failed to open file with an error: {exp}')
            setup = 'unknown'
        else:
            setup = find_file_setup(f) 
            f.close()
        protocols_by_setup[setup].append(ProtocolInfo(protocol=protocol, url=original_path))

    write_to_xml(protocols_by_setup, args.output_dir, xml_info)