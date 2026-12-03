"""Fail only when E2E introduces a failure outside the versioned baseline."""
import json
import sys
import xml.etree.ElementTree as ET


def base_name(name):
    return name.split("[")[0]


def main():
    report_path, baseline_path = sys.argv[1:3]
    root = ET.parse(report_path).getroot()
    failed = set()
    for case in root.iter("testcase"):
        if case.find("failure") is not None or case.find("error") is not None:
            failed.add(base_name(case.attrib.get("name", "")))
    baseline = set(json.loads(open(baseline_path, encoding="utf-8").read())["expected_failed_tests"])
    new_failures = sorted(failed - baseline)
    resolved = sorted(baseline - failed)
    print(f"falhas atuais: {len(failed)}")
    print(f"baseline: {len(baseline)}")
    print(f"falhas novas fora do baseline: {new_failures}")
    print(f"testes resolvidos; remova do baseline neste commit: {resolved}")
    if new_failures:
        raise SystemExit("E2E introduziu falhas fora do baseline")


if __name__ == "__main__":
    main()
