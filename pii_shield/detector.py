import logging
import re
from collections.abc import Iterator
from dataclasses import dataclass

from presidio_analyzer import EntityRecognizer
from presidio_analyzer.nlp_engine import NerModelConfiguration, NlpArtifacts, SpacyNlpEngine
from presidio_analyzer.predefined_recognizers import SpacyRecognizer

from pii_shield.names import NOT_NAMES, ORDINARY_WORDS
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
        self._nlp = SpacyNlpEngine(
            models=[{"lang_code": "en", "model_name": spacy_model}],
            ner_model_configuration=NerModelConfiguration(
                model_to_presidio_entity_mapping={"PERSON": "PERSON"}
            ),
        )
        self._nlp.load()
        assert self._nlp.nlp  # noqa: S101  Set by load().
        # Name recognition does not use the other stages, which take most of the time.
        self._nlp.nlp["en"].select_pipes(enable="ner")
        self._structured: list[EntityRecognizer] = [
            AadhaarRecognizer(),
            PanRecognizer(),
            IndianPhoneRecognizer(),
            UpiRecognizer(),
            AnyEmailRecognizer(),
        ]
        self._names: list[EntityRecognizer] = [
            NameCueRecognizer(),
            NameListRecognizer(),
            SpacyRecognizer(supported_entities=["PERSON"]),
        ]
        self.detect("Warm up: Asha Rao")

    def detect(self, text: str, names: bool = True, label: str = "") -> list[Span]:
        return self.detect_all([(text, names, label)])[0]

    def detect_all(self, items: list[tuple[str, bool, str]]) -> list[list[Span]]:
        """Find PII in many strings, given as (text, names, label). `names=False` skips
        the name search, for identifier fields. `label` is the JSON key of the value,
        used as a cue. The language model runs in batches, as one call per string is slow."""
        folded = [(*fold(text), f"{label}: " if label else "") for text, _, label in items]
        inputs = [prefix + text for text, _, prefix in folded]
        searched = [
            index
            for index, (_, names, _) in enumerate(items)
            if names and folded[index][0] and not folded[index][0].isspace()
        ]
        batch = self._nlp.process_batch([inputs[index] for index in searched], "en", batch_size=64)
        artifacts = dict(zip(searched, (result[1] for result in batch), strict=True))
        return [
            self._spans(text, ranges, prefix, artifacts.get(index))
            for index, (text, ranges, prefix) in enumerate(folded)
        ]

    def _spans(
        self,
        folded: str,
        ranges: list[tuple[int, int]] | None,
        prefix: str,
        artifacts: NlpArtifacts | None,
    ) -> list[Span]:
        recognizers = self._structured + (self._names if artifacts else [])
        spans: list[Span] = []
        for recognizer in recognizers:
            entity = recognizer.supported_entities[0]
            for result in recognizer.analyze(prefix + folded, [entity], artifacts):  # type: ignore[arg-type]
                start, end = max(0, result.start - len(prefix)), result.end - len(prefix)
                if end <= start:
                    continue
                span = Span(entity, start, end)
                if entity != "PERSON":
                    spans.append(span)
                    continue
                for name in _names_in(span, folded):
                    words = folded[name.start : name.end].split()
                    if not isinstance(recognizer, SpacyRecognizer) or not ORDINARY_WORDS.issuperset(
                        words
                    ):
                        spans.append(name)
        spans = _without_overlaps(spans, folded)
        if ranges is None:
            return spans
        return [Span(s.entity, ranges[s.start][0], ranges[s.end - 1][1]) for s in spans]
