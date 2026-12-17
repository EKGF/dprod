"""Check the actual GraphArch draft after assembly, before publication."""
import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = Counter()
        self.names = set()
        self.fragments = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids[attributes["id"]] += 1
        if tag == "a" and attributes.get("name"):
            self.names.add(attributes["name"])
        href = attributes.get("href")
        if href and href.startswith("#") and len(href) > 1:
            self.fragments.add(href[1:])


def check_specification(bundle):
    html = (bundle / "specification/index.html").read_text(encoding="utf-8")
    anchors = Anchors()
    anchors.feed(html)
    anchors.close()
    duplicates = sorted(key for key, count in anchors.ids.items() if count > 1)
    if duplicates:
        raise ValueError(f"duplicate specification ids: {duplicates}")
    dangling = anchors.fragments - anchors.ids.keys() - anchors.names
    if dangling:
        raise ValueError(f"missing specification anchors: {sorted(dangling)}")
    if not anchors.fragments or "USE OF SPECIFICATION" not in html:
        raise ValueError("missing specification links or legal preamble")
    # Cover both the model and terms that have no dedicated node shape.
    for term in (
        "DataOffer", "DataContract", "EvaluationContext", "Schedule", "ScheduleFormat",
        "deadline", "subjectOfDuty", "objectOfDuty", "dutyState", "operandSource",
        "operandProperty", "not", "schedule", "OperandSource", "requestSource",
        "stateSource", "contextSource", "currentAgent", "PosixCrontabScheduleFormat",
        "Rfc5545ScheduleFormat", "DataContractLifecycleStatus", "DutyStateScheme",
        "Pending", "Published", "DataProductLifecycleStatus", "Ideation", "Design",
        "Build", "Deploy", "Consume", "Retire",
    ):
        if f">dprod:{term}<" not in html:
            raise ValueError(f"missing vocabulary term dprod:{term} in specification")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    check_specification(parser.parse_args().bundle)
