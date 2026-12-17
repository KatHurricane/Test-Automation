import pytest
from main import ProtocolError, get_protocol_test_script_reference
import xml.etree.ElementTree as ET


# do i need assert if funstion only checks if code works with the snippet?
#do i need this at all?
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
    get_protocol_test_script_reference(parsed_snippet)
    # add assert that checks output == idk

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
    with pytest.raises(ProtocolError): #-- maybe the error type will change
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
    with pytest.raises(ProtocolError): #-- maybe the error type will change
        get_protocol_test_script_reference(parsed_snippet)

def test_get_protocol_test_script_reference_with_test_ca1ses() -> None:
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
    result = get_protocol_test_script_reference(parsed_snippet)
    assert not result, 'Expected to get an empty list'
