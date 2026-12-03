"""Fail only when E2E introduces a failure outside the versioned baseline."""
import json
import sys
import xml.etree.ElementTree as ET


def main():
    report_path, baseline_path = sys.argv[1:3]
    root = ET.parse(report_path).getroot()
    failed = set()
    for case in root.iter("testcase"):
        if case.find("failure") is not None or case.find("error") is not None:
            failed.add(f"{case.attrib.get('classname', '')}::{case.attrib.get('name', '')}")
    baseline = set(json.loads(open(baseline_path, encoding="utf-8").read())["expected_failed_tests"])
    baseline = {value if value.startswith("tests.") else f"tests.{value}" for value in baseline}
    new_failures = sorted(failed - baseline)
    resolved = sorted(baseline - failed)
    print(f"falhas atuais: {len(failed)}")
    print(f"baseline: {len(baseline)}")
    print(f"falhas novas fora do baseline: {new_failures}")
    print(f"testes resolvidos; remova do baseline neste commit: {resolved}")
    if new_failures or resolved:
        raise SystemExit("baseline desatualizado: atualize-o removendo testes resolvidos e investigando falhas novas")


if __name__ == "__main__":
    main()
