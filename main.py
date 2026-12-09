import xml.etree.ElementTree as ET
from pathlib import Path
from task.xml_file import XMLFile

class XML(XMLFile):
    def __init__(self):
        super().__init__()
        with open(self.xml_file, 'r', encoding='UTF-8') as f:
            self.xml_data = f.read()
        self.root = ET.fromstring(self.xml_data)

    def get_test_script_reference(self):
        # xml.etree.ElementTree.ParseError: not well-formed (invalid token): line 1, column 4
        file_path = []
        for child in self.root.iter('test-script-reference'):
            #child.attrib
            https_links = child.text #---
            file = https_links[https_links.find('test_cases'):] #what if no test_cases

            #should i trim the last part of the link?
            if not file.endswith(".py"):
                file = file[:file.find('"')]
                file = file.replace('<br/', '')

            file_path.append(file)
        return file_path

    def get_protocol(self, line): #maybe this as well
        line_number = 0
        for child in self.root.iter("protocol"):
            if line_number == line:
                return child.attrib
            line_number += 1

    def write_to_XML(self, file_name, line, file):
        child = self.get_protocol(line)
        with open(f'task/xml_files/{file_name}.xml', 'a', encoding='UTF-8') as f:
            f.write(f'''
            <protocol {child}>
               <test-script-reference>{file}</test-script-reference>
            </protocol>
            ''')

if __name__ == "__main__":
    xml = XML()
    file_path = xml.get_test_script_reference()

    number = 0
    for file in file_path:
        print(number)
        number += 1
        try:
            with open(f'task/TestAutomation 4/{file}', 'r', encoding='UTF-8') as f:
                for line in f:
                    if "Title" in line and "Semi-automated" in line:
                        print(line)
                        xml.write_to_XML("semi-automated", number, file)
                        break
                    if "Setup" in line:
                        line = line.replace("Setup:  ", "")
                        line = line.replace(" (PowerFail)", "")
                        line = line.replace("-bibag", "")
                        file_name = line.lower() #why not working???
                        print(file_name)
                        # xml.write_to_XML(file_name, number, file)
                        break
        except FileNotFoundError, OSError:
            print("--------")