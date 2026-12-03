"""Rebuild the baseline from a JUnit report after an intentional slice delivery."""
import json
import sys
import xml.etree.ElementTree as ET

report, output = sys.argv[1:3]
root = ET.parse(report).getroot()
failed = sorted({f"{case.attrib.get('classname', '')}::{case.attrib.get('name', '')}" for case in root.iter('testcase') if case.find('failure') is not None or case.find('error') is not None})
json.dump({"version": 3, "description": "Nodeids completos; remova os casos resolvidos no commit da correção.", "expected_failed_tests": failed}, open(output, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f"baseline regenerado com {len(failed)} falhas: {output}")
