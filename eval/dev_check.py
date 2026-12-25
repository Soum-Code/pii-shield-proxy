"""Score the tuning set, printing every miss and false alarm. Usage: dev_check.py [model]"""

import json
import sys
from pathlib import Path

from eval.scoring import load, score
from pii_shield.config import Settings
from pii_shield.detector import Detector

if __name__ == "__main__":
    detector = Detector(sys.argv[1] if len(sys.argv) > 1 else Settings().spacy_model)
    result = score(
        load(Path(__file__).with_name("dev.jsonl")),
        lambda text: [(s.entity, s.start, s.end) for s in detector.detect(text)],
    )
    print(json.dumps(result, indent=1, ensure_ascii=True))
