import logging
import re
from collections.abc import Iterator
from dataclasses import dataclass

from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.nlp_engine import NerModelConfiguration, SpacyNlpEngine
from presidio_analyzer.predefined_recognizers import SpacyRecognizer

from pii_shield.names import NOT_NAMES
from pii_shield.recognizers import (
    AadhaarRecognizer,
    AnyEmailRecognizer,
    IndianPhoneRecognizer,
    NameCueRecognizer,
    NameListRecognizer,
    PanRecognizer,
    UpiRecognizer,
    fold,
)

# Not `\w+`, which would cut the vowel signs off Indian scripts.
WORD = re.compile(r"[^\s!-/:-@\[-`{-~]+")

NAME_PART = re.compile(r"[^\n\r\t\"<>{}|\\:;,\[\]]+")


@dataclass(frozen=True)
class Span:
    entity: str
    start: int
    end: int


def _is_not_a_name(word: str, is_first: bool) -> bool:
    # "De" or "Do" inside a name is a surname, but "de" and a leading "Dear" are not.
    return word.lower() in NOT_NAMES and (is_first or not word.istitle())


def _names_in(span: Span, text: str) -> Iterator[Span]:
    """Split a name at line breaks, punctuation and words that are never names.
    Line breaks and quotes would also break JSON when restored."""
    for part in NAME_PART.finditer(text, span.start, span.end):
        run: list[tuple[int, int]] = []
        for word in [*WORD.finditer(text, *part.span()), None]:
            if word and not _is_not_a_name(word[0], is_first=not run):
                run.append(word.span())
                continue
            if any(char.isalpha() for start, end in run for char in text[start:end]):
                yield Span(span.entity, run[0][0], run[-1][1])
            run = []


def _without_overlaps(spans: list[Span], text: str) -> list[Span]:
    """Give each character to one span: structured types first, then the longest.
    What is left of a losing span is kept, so no detected text is dropped."""
    ranked = sorted(spans, key=lambda s: (s.entity == "PERSON", s.start - s.end, s.start))
    taken = [False] * len(text)
    kept: list[Span] = []
    for span in ranked:
        position = span.start
        while position < span.end:
            if taken[position]:
                position += 1
                continue
            stop = position
            while stop < span.end and not taken[stop]:
                stop += 1
            piece = text[position:stop]
            start = position + len(piece) - len(piece.lstrip())
            end = position + len(piece.rstrip())
            if any(char.isalnum() for char in piece):
                kept.append(Span(span.entity, start, end))
                taken[start:end] = [True] * (end - start)
            position = stop
    return sorted(kept, key=lambda s: s.start)


class Detector:
    def __init__(self, spacy_model: str) -> None:
        # Presidio logs a warning for each entity it has no mapping for.
        logging.getLogger("presidio-analyzer").setLevel(logging.ERROR)
        nlp_engine = SpacyNlpEngine(
            models=[{"lang_code": "en", "model_name": spacy_model}],
            ner_model_configuration=NerModelConfiguration(
                model_to_presidio_entity_mapping={"PERSON": "PERSON"}
            ),
        )
        self._structured = [
            AadhaarRecognizer(),
            PanRecognizer(),
            IndianPhoneRecognizer(),
            UpiRecognizer(),
            AnyEmailRecognizer(),
        ]
        registry = RecognizerRegistry(
            recognizers=[
                NameCueRecognizer(),
                NameListRecognizer(),
                SpacyRecognizer(supported_entities=["PERSON"]),
            ]
        )
        self._engine = AnalyzerEngine(registry=registry, nlp_engine=nlp_engine)
        self.detect("Warm up: Asha Rao")

    def detect(self, text: str, names: bool = True, label: str = "") -> list[Span]:
        """Find PII. `names=False` skips the language model, for identifier fields.
        `label` is the JSON key of the value, used as a cue."""
        folded, ranges = fold(text)
        if not folded or folded.isspace():
            return []
        prefix = f"{label}: " if label else ""
        # Called directly: the engine compares every result with every other, which
        # is slow for a long list of phone numbers.
        results = [
            result
            for recognizer in self._structured
            for result in recognizer.analyze(prefix + folded, [recognizer.entity])
        ]
        if names:
            results += self._engine.analyze(prefix + folded, language="en", entities=["PERSON"])
        spans: list[Span] = []
        for result in results:
            start, end = max(0, result.start - len(prefix)), result.end - len(prefix)
            if end <= start:
                continue
            span = Span(result.entity_type, start, end)
            spans.extend(_names_in(span, folded) if span.entity == "PERSON" else [span])
        spans = _without_overlaps(spans, folded)
        if ranges is None:
            return spans
        return [Span(s.entity, ranges[s.start][0], ranges[s.end - 1][1]) for s in spans]
