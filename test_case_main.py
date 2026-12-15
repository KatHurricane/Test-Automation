# import pytest
from main import read_xml_file, get_protocol_test_script_reference


def test_xml_file() -> None:
    read_xml_file('task/DVeP_P0264_067_R3_Requalification_Automated 1.xml')

def test_none_value() -> None:
    # def get_protocol_test_script_reference
    # https_links if None?
    # wait maybe https_path is None? 
    pass