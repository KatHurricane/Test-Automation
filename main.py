import xml.etree.ElementTree as ET
import sys
from pathlib import Path

class XML():
    def __init__(self):
        #run file
        #python main.py 'xml file link'
        self.xml_file = sys.argv[1] #--- what if not a file??? what if not .xml file? what if no file exist
        path_xml_file = Path(self.xml_file)
        with path_xml_file.open() as f:
            self.xml_data = f.read()
        self.root = ET.fromstring(self.xml_data)

    def get_test_script_reference(self):
        file_path = []
        for child in self.root.iter('test-script-reference'):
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

    def get_protocol(self, line): #maybe this as well
        line_number = 0
        for child in self.root.iter("protocol"):
            if line_number == line:
                return child.attrib
            line_number += 1

def write_to_XML(dictionary):
    for key, value in dictionary.items():
        Path(f'task/xml_files').mkdir(parents=True, exist_ok=True)
        path_new_xml_file = Path(f'task/xml_files/{key.strip('\n')}.xml')
        path_new_xml_file.open('w').write(value)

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
    xml = XML()
    file_path = xml.get_test_script_reference()
    file_dictionary = dict()
    number = 0
    for file in file_path:
        path_python_file = Path(f'task/TestAutomation 4/{file}') #---- what if diferent path to file?
        protocol = str(xml.get_protocol(number))
        #replace this stuff V
        edited_protocol = protocol.replace("{'", "").replace("':", " -").replace(", '", " ").replace("'", '"').replace("}", "").replace(" - ", "=")
        try:
            f = path_python_file.open()
        except FileNotFoundError:
            #OSError ---- should i keep/add this to except? 
            adding_values_to_dictionary(file_dictionary, "unknown", file, edited_protocol)
        for line in f:
            #------ separate
            if "Title" in line and "Semi-automated" in line:
                adding_values_to_dictionary(file_dictionary, "semi-automated", file, edited_protocol)
                break
            if "Setup:" in line:
                file_name = line.lower().replace("setup:", "").replace(" (powerfail)", "").replace("-bibag", "").replace(" ", "")
                adding_values_to_dictionary(file_dictionary, file_name, file, edited_protocol)
                break
            #------ to here
        number += 1
    f.close() #is this correct place to close? 
    # print(file_dictionary)
    write_to_XML(file_dictionary)