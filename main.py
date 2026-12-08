import xml.etree.ElementTree as ET
from task.xml_file import XMLFile

class XML(XMLFile):
    def __init__(self):
        super().__init__()
        with open(self.xml_file, 'r', encoding='UTF-8') as f:
            self.xml_data = f.read()

    def get_test_script_reference(self):
        # xml.etree.ElementTree.ParseError: not well-formed (invalid token): line 1, column 4
        root = ET.fromstring(self.xml_data)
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
        return file_path

    def write_to_XML(self, file_name):
        with open(f'task/xml_files/{file_name}.xml', 'a', encoding='UTF-8') as f:
            pass


xml = XML()
file_path = xml.get_test_script_reference()

number = 0
for file in file_path:
    try:
        print(number)
        number += 1
        with open(f'task/TestAutomation 4/{file}', 'r', encoding='UTF-8') as f:
            for line in f:
                if "Title" in line and "Semi-automated" in line:
                    print(line)
                    # xml.write_to_XML("Semi-automated")
                    break
                if "Setup" in line:
                    print(line)
                    break
    except FileNotFoundError, OSError:
        pass