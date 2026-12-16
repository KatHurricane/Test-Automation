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

        if https_links is None:
            raise AttributeError('No test-script-reference atribute') #---------------------- add a better text
        https_path = https_links.text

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

def add_values_to_dictionary(file_path_dictionary: dict[str, list[ProtocolInfo]], key: str, file_path: str, protocol: str) -> dict[str, list[ProtocolInfo]]:
    if key in file_path_dictionary:
        file_path_dictionary[key] += [ProtocolInfo(protocol=protocol, url=file_path)]
    else:
        file_path_dictionary[key] = [ProtocolInfo(protocol=protocol, url=file_path)]#----- change
    return file_path_dictionary#----- change

def sort_file_by_setup(f: _io.TextIOWrapper) -> str:
    for line in f:
        if "Title" in line and "Semi-automated" in line:
            return "semi-automated"
        if "Setup:" in line:
            file_name = line.lower()
            file_name = file_name.replace("setup:", "")
            file_name = file_name.replace(" (powerfail)", "") # -------------- change
            file_name = file_name.replace("-bibag", "") # -------------- change
            file_name = file_name.replace(" ", "") # -------------- maybe change
            return file_name
    return 'unknown'

def write_to_XML(file_path_dictionary: dict[str, list[ProtocolInfo]], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for key, value in file_path_dictionary.items():
        path_new_xml_file = Path(f'{output_dir}/{key.strip('\n')}.xml') #what happens if there two "\\" in path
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
    file_path = get_protocol_test_script_reference(root)
    file_path_dictionary: dict[str, list[ProtocolInfo]] = dict() #----- change

    for protocol, file in file_path:
        path_to_the_file = Path(file)
        path_python_file = dir_path / path_to_the_file
        try:
            f = path_python_file.open()
        except Exception as exp:
            print(f'Failed to open file with an error: {exp}')
            setup = 'unknown'
        else:
            setup = sort_file_by_setup(f)  
        file_path_dictionary = add_values_to_dictionary(file_path_dictionary, setup, file, protocol)    

    f.close()
    write_to_XML(file_path_dictionary, args.output_dir)