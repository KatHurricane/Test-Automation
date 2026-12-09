import xml.etree.ElementTree as ET
from pathlib import Path
from task.xml_file import XMLFile

class XML(XMLFile):
    def __init__(self):
        super().__init__()
        path_xml_file = Path(self.xml_file)
        with path_xml_file.open() as f:
            self.xml_data = f.read()
        self.root = ET.fromstring(self.xml_data)

    def get_test_script_reference(self):
        # xml.etree.ElementTree.ParseError: not well-formed (invalid token): line 1, column 4
        file_path = []
        for child in self.root.iter('test-script-reference'):
            #child.attrib
            https_links = child.text #---
            file = https_links[https_links.find('test_cases'):] #what if no test_cases

            #should i trim the last part of the link? -- there still posible places to edit...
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
        path_new_xml_file = Path(f'task/xml_files/{file_name}.xml') # for now only writing one line... not overwriting?
        path_new_xml_file.write_text(f'''
            <protocol {child}>
               <test-script-reference>{file}</test-script-reference>
            </protocol>
        ''')

def adding_values_to_dictionary(dictionary, key, value, number):
    if key in dictionary:
        dictionary[key].append({number, value})
    else:
        dictionary[key] = [{number, value}]
    return dictionary

if __name__ == "__main__":
    xml = XML()
    file_path = xml.get_test_script_reference()
    file_dictionary = dict()

    number = 0
    for file in file_path:
        # print(number)
        number += 1
        path_python_file = Path(f'task/TestAutomation 4/{file}')
        try:
            with path_python_file.open() as f:
                for line in f:
                    if "Title" in line and "Semi-automated" in line:
                        adding_values_to_dictionary(file_dictionary, "semi-automated", file, number)
                        # xml.write_to_XML("semi-automated", number, file)
                        break
                    if "Setup:" in line:
                        file_name = line.lower().replace("setup:", "").replace(" (powerfail)", "").replace("-bibag", "").replace(" ", "")
                        adding_values_to_dictionary(file_dictionary, file_name, file, number)
                        # xml.write_to_XML(file_name, number, file)
                        break
        except FileNotFoundError, OSError:
            adding_values_to_dictionary(file_dictionary, "unknown", file, number)