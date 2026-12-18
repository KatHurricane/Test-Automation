import pytest
import xml.etree.ElementTree as ET
from main import ProtocolError, get_protocol_test_script_reference, find_file_setup, write_to_xml, ProtocolInfo
from collections import defaultdict
from pathlib import Path


def test_get_protocol_test_script_reference_correct() -> None:
    xml_snippet = '''
    <ta-tool-export>
        <dv-plan project-id="Package2" id="P123">
            <build-result>Package2:P123-12345</build-result>
            <verification-loop>P123</verification-loop>
            <protocols>
                <protocol project-id="Package2" id="PR456">
                    <test-script-reference>apps/trunk/test_automation/test_cases/EBM/BloodPump/test_bp_monitoring.py</test-script-reference>
                </protocol>
            </protocols>
        </dv-plan>
    </ta-tool-export>'''
    parsed_snippet = ET.fromstring(xml_snippet)
    protocol_info = get_protocol_test_script_reference(parsed_snippet)
    expected_result = [['project-id="Package2" id="PR456" ', 'test_cases/EBM/BloodPump/test_bp_monitoring.py', 'apps/trunk/test_automation/test_cases/EBM/BloodPump/test_bp_monitoring.py']]
    assert protocol_info == expected_result, f'Expected to get: {expected_result}'

def test_get_protocol_test_script_reference_with_no_values_in_test_script() -> None:
    xml_snippet = '''
    <ta-tool-export>
        <dv-plan project-id="Package2" id="P123">
            <build-result>Package2:P123-12345</build-result>
            <verification-loop>P123</verification-loop>
            <protocols>
                <protocol project-id="Package2" id="PR456">
                    <test-script-reference></test-script-reference>
                </protocol>
            </protocols>
        </dv-plan>
    </ta-tool-export>'''
    parsed_snippet = ET.fromstring(xml_snippet)
    with pytest.raises(ProtocolError):
        get_protocol_test_script_reference(parsed_snippet)

def test_get_protocol_test_script_reference_with_empty_protocol() -> None:
    xml_snippet = '''
    <ta-tool-export>
        <dv-plan project-id="Package2" id="P123">
            <build-result>Package2:P123-12345</build-result>
            <verification-loop>P123</verification-loop>
            <protocols>
                <protocol project-id="Package2" id="PR456">
                </protocol>
            </protocols>
        </dv-plan>
    </ta-tool-export>'''
    parsed_snippet = ET.fromstring(xml_snippet)
    with pytest.raises(ProtocolError):
        get_protocol_test_script_reference(parsed_snippet)

def test_get_protocol_test_script_reference_modified_link() -> None:
    xml_snippet = '''
    <ta-tool-export>
        <dv-plan project-id="Package2" id="P123">
            <build-result>Package2:P123-12345</build-result>
            <verification-loop>P123</verification-loop>
            <protocols>
                <protocol project-id="Package2" id="PR456">
                    <test-script-reference>apps/trunk/test_automation/test_ca1ses/EBM/BloodPump/test_bp_monitoring.py</test-script-reference>
                </protocol>
            </protocols>
        </dv-plan>
    </ta-tool-export>'''
    parsed_snippet = ET.fromstring(xml_snippet)
    expected_result = get_protocol_test_script_reference(parsed_snippet)
    assert not expected_result, 'Expected to get an empty list'

#should i have some kinda seperator for diferent function tests?
def test_find_file_setup_semi_automated() -> None:
    python_file_snippet = """
    ID: A-1234
    Title: Semi-automated: Blood Pump
    Description: for adapting the blood rate.
    Author: L-1234
    Related manual test case: 1111-22222:333333
    Setup: Treatment
    Initial estimate: 00:15:00
    """
    snippet = python_file_snippet.split('\n')
    iterated_snipped = iter(snippet)
    setup = find_file_setup(iterated_snipped)
    expected_result = 'semi-automated'
    assert setup == expected_result, f'Expected to get {expected_result}'

def test_find_file_setup_semi_automated_uppercase() -> None:
    python_file_snippet = """
    ID: A-1234
    TITLE: Semi-autoMATED: Blood Pump
    Description: for adapting the blood rate.
    Author: L-1234
    Related manual test case: 1111-22222:333333
    Setup: Treatment
    Initial estimate: 00:15:00
    """
    snippet = python_file_snippet.split('\n')
    iterated_snipped = iter(snippet)
    setup = find_file_setup(iterated_snipped)
    expected_result = 'semi-automated'
    assert setup == expected_result, f'Expected to get {expected_result}'

def test_find_file_setup_unknown() -> None:
    python_file_snippet = """
    ID: A-1234
    Title: Blood Pump
    Description: for adapting the blood rate.
    Author: L-1234
    Related manual test case: 1111-22222:333333
    Initial estimate: 00:15:00
    """
    snippet = python_file_snippet.split('\n')
    iterated_snipped = iter(snippet)
    setup = find_file_setup(iterated_snipped)
    expected_result = 'unknown'
    assert setup == expected_result, f'Expected to get {expected_result}'

def test_find_file_setup_setup() -> None:
    python_file_snippet = """
    ID: A-1234
    Title: Blood Pump
    Description: for adapting the blood rate.
    Author: L-1234
    Related manual test case: 1111-22222:333333
    Setup: Treatment
    Initial estimate: 00:15:00
    """
    snippet = python_file_snippet.split('\n')
    iterated_snipped = iter(snippet)
    setup = find_file_setup(iterated_snipped)
    expected_result = 'treatment'
    assert setup == expected_result, f'Expected to get {expected_result}'
#what if first line is setup:... next is semi-automated? does it supposed to go to setup?

def test_write_to_xml() -> None: #need to fix test
    #'test\\test.xml ????? in the main.py
    protocols_by_setup: dict[str, list[ProtocolInfo]] = defaultdict(list)
    protocols_by_setup['test'].append(ProtocolInfo(protocol='test_123', url='link_123'))
    test_path: Path = Path('test')
    xml_info = "<?xml version='1.0' encoding='utf8'?>"
    write_to_xml(protocols_by_setup, test_path, xml_info)
    expected_file_path: Path = Path('test/test.xml')
    expected_result = '''<?xml version='1.0' encoding='utf8'?>
            <protocol test_123>
                <test-script-reference>link_123</test-script-reference>
            </protocol>
        </protocols>
    </dv-plan>
</ta-tool-export>'''
    
    assert expected_file_path.open('r').read() == expected_result, 'Output was inccorect'