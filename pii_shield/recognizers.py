"""Recognizers for Indian identifiers. They expect text from `fold`."""

import re
import unicodedata

from presidio_analyzer import EntityRecognizer, RecognizerResult
from presidio_analyzer.nlp_engine import NlpArtifacts
from presidio_analyzer.predefined_recognizers import InAadhaarRecognizer

from pii_shield.names import (
    CAPITALIZED_NAMES,
    DEVANAGARI_NAMES,
    NAMES,
    NOT_A_PERSON_AFTER,
    NOT_NAMES,
)

# Characters written as escapes: JSON inside a string, or a URL.
_ESCAPE = re.compile(r"\\{1,8}(?:u([0-9a-fA-F]{4})|n|t|r(?=\\{1,8}n))|%(20|2[bB]|40)")


def _fold_char(char: str) -> str:
    if char.isascii():
        return char
    match unicodedata.category(char):
        case "Nd":
            return str(unicodedata.decimal(char))
        case "Pd":
            return "-"
        case "Zs" | "Zl" | "Zp" | "Cs":
            return " "
        case "Cf":  # Invisible, such as a zero-width space.
            return ""
    return {"\u2212": "-", "\uff20": "@", "\uff0e": ".", "\uff0b": "+"}.get(char, char)


def fold(text: str) -> tuple[str, list[tuple[int, int]] | None]:
    """Return a plain view of the text for matching, so that Devanagari digits,
    invisible characters and escapes cannot hide PII. The list gives the original
    range of each character; None means the text did not change."""
    if text.isascii() and "\\" not in text and "%" not in text:
        return text, None
    chars: list[str] = []
    ranges: list[tuple[int, int]] = []

    def add(char: str, start: int, end: int) -> None:
        if folded := _fold_char(char):
            chars.append(folded)
            ranges.append((start, end))

    position = 0
    for escape in _ESCAPE.finditer(text):
        for index in range(position, escape.start()):
            add(text[index], index, index + 1)
        code = escape[1] or escape[2]
        add(chr(int(code, 16)) if code else "\n", *escape.span())
        position = escape.end()
    for index in range(position, len(text)):
        add(text[index], index, index + 1)
    return "".join(chars), ranges


class IdRecognizer(EntityRecognizer):
    """Presidio looks recognizers up by class name, so subclasses must not reuse
    one of its names.

    Matches `strong` anywhere, and `weak` only when `cue` appears close by.

    Patterns capture inside a lookahead, `(?=(...))`, where an earlier number could
    otherwise use up the first digits of a real one.
    """

    entity: str
    strong: re.Pattern[str]
    weak: re.Pattern[str] | None = None
    cue: re.Pattern[str] | None = None
    before = 60
    after = 30

    def __init__(self) -> None:
        super().__init__(supported_entities=[self.entity], supported_language="en")

    def load(self) -> None:
        """Nothing to load."""

    def is_valid(self, value: str) -> bool:
        return True

    def _has_context(self, text: str, start: int, end: int) -> bool:
        if self.cue is None:
            return False
        nearby = text[max(0, start - self.before) : start] + "\n" + text[end : end + self.after]
        return self.cue.search(nearby) is not None

    def analyze(
        self, text: str, entities: list[str], nlp_artifacts: NlpArtifacts | None = None
    ) -> list[RecognizerResult]:
        spans = [
            (*match.span(1), 1.0) for match in self.strong.finditer(text) if self.is_valid(match[1])
        ]
        if self.weak is not None:
            certain = {index for start, end, _ in spans for index in range(start, end)}
            for match in self.weak.finditer(text):
                start, end = match.span(1)
                if certain.isdisjoint(range(start, end)) and self._has_context(text, start, end):
                    spans.append((start, end, 0.6))
        return [RecognizerResult(self.entity, start, end, score) for start, end, score in spans]


# Between groups of digits. A comma counts only without a space, so that lists of
# numbers such as "2021, 2022, 2023" are left alone.
_SEP = r"(?:[\s\-.:/_()]{1,3}|,)"
_GAP = rf"{_SEP}?"


class AadhaarRecognizer(IdRecognizer):
    entity = "AADHAAR"
    strong = re.compile(
        rf"(?<!\d)(?=([2-9](?:\d{{3}}{_GAP}\d{{4}}{_GAP}\d{{4}}"
        r"|\d{5}[ \-]\d{6}"
        r"|\d{2}(?:[ \-]\d{3}){3}|(?:[ \-]\d){11}))(?!\d))"
    )
    # Any grouping, any first digit: used only next to Aadhaar wording.
    weak = re.compile(rf"(?<!\d)(?=(\d(?:{_GAP}\d){{11}})(?!\d))")
    cue = re.compile(r"a+dh+a+r|(?<![a-z])uid(?:ai)?(?![a-z])|आधार", re.IGNORECASE)

    def is_valid(self, value: str) -> bool:
        return InAadhaarRecognizer._is_verhoeff_number(int(re.sub(r"\D", "", value)))


class PanRecognizer(IdRecognizer):
    entity = "PAN"
    strong = re.compile(
        r"(?<![A-Z0-9])(?:PAN)?([A-Z]{3}[ABCFGHJLPT][A-Z][ -]{0,3}\d{4}[ -]{0,3}[A-Z])(?![A-Z0-9])",
        re.IGNORECASE,
    )
    weak = re.compile(r"(?<![A-Z0-9])([A-Z]{5}[ -]?\d{4}[ -]?[A-Z])(?![A-Z0-9])", re.IGNORECASE)
    cue = re.compile(r"(?<![a-z])pan(?![a-z])|permanent account|पैन", re.IGNORECASE)


def _groups(*sizes: int) -> str:
    """A 10-digit number starting 6-9, split into groups of these sizes."""
    first, *rest = sizes
    return rf"[6-9]\d{{{first - 1}}}" + "".join(rf"{_SEP}\d{{{size}}}" for size in rest)


class IndianPhoneRecognizer(IdRecognizer):
    entity = "PHONE"
    _number = "|".join(
        [
            r"[6-9]\d{9}",
            *(
                _groups(*sizes)
                for sizes in (
                    (5, 5),
                    (3, 3, 4),
                    (4, 3, 3),
                    (2, 4, 4),
                    (4, 6),
                    (3, 7),
                    (5, 3, 2),
                    (5, 2, 3),
                    (2, 2, 2, 2, 2),
                )
            ),
            r"[6-9](?:[ \-]\d){9}",
        ]
    )
    strong = re.compile(
        rf"(?<!\d)(?=((?:\(?(?:\+|00)?91{_GAP}(?:0{_GAP})?|\(?0{_GAP})?(?:{_number}))(?!\d))"
    )


# Handles issued by banks and payment apps.
UPI_HANDLES = (
    "abfspay airtel airtelpaymentsbank allbank amazonpay apl aubank axisb axisbank axisgo axl "
    "barodampay bandhan boi bpunity cbin cboi centralbank cmsidfc cnrb csbpay dbs dcb dlb "
    "equitas federal fbl fam finobank freecharge goaxb hdfcbank hdfcbankjd hsbc ibl icici "
    "idbi idfcbank idfcfirst ikwik indianbank indus indusind iob jio jiopay jupiteraxis "
    "kaypay kbl kotak kvb mahb mairtel naviaxis obc okaxis okhdfcbank okicici oksbi paytm "
    "payzapp pingpay pnb postbank postpaid pthdfc ptaxis ptsbi ptyes rajgovhdfcbank rapl rbl "
    "sbi sc shriramhdfcbank sib slice superyes tapicici timecosmos trans uboi ucobank "
    "unionbank unionbankofindia upi utbi waaxis wahdfcbank waicici wasbi yapl ybl yes yesbank "
    "yespay yesg "
).split()


class UpiRecognizer(IdRecognizer):
    entity = "UPI"
    # Not followed by ".word", which would make it an email address.
    _end = r"(?![^\W_]|[.\-_]\w)"
    strong = re.compile(rf"([\w.\-]{{2,256}}@(?:{'|'.join(UPI_HANDLES)})){_end}", re.IGNORECASE)
    weak = re.compile(rf"([\w.\-]{{2,256}}@[A-Za-z][A-Za-z0-9]{{1,30}}){_end}")
    cue = re.compile(
        r"(?<![a-z])(?:upi|vpa|bhim|gpay|phonepe|paytm|pay|paid|payment|collect)(?![a-z])",
        re.IGNORECASE,
    )


class AnyEmailRecognizer(IdRecognizer):
    """Presidio's own version fetches a domain list from the internet and skips
    internal domains such as `ravi@corp.local`."""

    entity = "EMAIL"
    strong = re.compile(r"([\w%+][\w.%+\-']{0,255}@(?:[\w\-]{1,63}\.){1,8}[^\W\d_]{2,24})")


_STOP = (
    r"(?!(?:hai|hain|is|and|aur|or|not|the|a|an|my|mera|meri|ka|ki|ke|ko|se|ne|from|with|for|in|on|at"
    r"|to|of|number|no|id|please|pls|kya|nahi|nahin|hu|hoon|field|type|null|none|string|true|false)\b)"
)
_WORD = rf"{_STOP}[^\W\d_][^\W\d_'.]*"
_FULL = rf"{_WORD}\.?(?:[ ]{_WORD}\.?){{0,2}}"


# One to three capitalized words or initials.
_CAPITALIZED = r"(?-i:[A-Z](?:[a-z']+|\.)(?:[ ]?[A-Z](?:[a-z']+|\.|\b)){0,2})"
_ROLES = (
    "driver|maid|cook|tenant|landlord|landlady|student|teacher|tutor|client|patient|employee"
    "|colleague|friend|neighbou?r|brother|sister|wife|husband|son|daughter|mother|father|uncle"
    "|aunt|nominee|applicant|candidate|proprietor|guarantor|witness|complainant|contact person"
)


class NameCueRecognizer(EntityRecognizer):
    """Finds names the statistical model misses, from the words that introduce them."""

    cues = (
        re.compile(
            r"\b(?:my name is|name is|name's|mera naam|meraa naam|naam hai|this is|myself)[ :]+"
            rf"({_FULL})",
            re.IGNORECASE,
        ),
        re.compile(
            r"(?:(?<![a-z])(?:name|naam)|(?<=[a-z])(?-i:Name))\"?[ ]?[:=][ ]?\"?"
            rf"({_FULL})",
            re.IGNORECASE,
        ),
        re.compile(
            rf"\b(?:mr|mrs|ms|miss|dr|shri|shree|sri|smt|kumari|adv|prof|er)\b\.?[ ]({_FULL})",
            re.IGNORECASE,
        ),
        re.compile(rf"\b({_WORD})[ ](?:ji|bhai|bhaiya|didi|sahab|saab|garu|anna)\b", re.IGNORECASE),
        re.compile(rf"\b(?:i am|i'm|main|{_ROLES})[ :,]+({_CAPITALIZED})", re.IGNORECASE),
        # Chat exports: "[12/11, 9:14] Divya: hi" and "12/11/26, 9:14 - Divya: hi".
        re.compile(r"(?m)^.{0,30}\d(?:[ ]?[APap][Mm])?(?:\]| -) ([^\W\d_][\w .']{1,40}):"),
        # Initials, as in "P. Shetty" and "K. R. Meenakshi".
        re.compile(r"(?<![A-Za-z0-9.])((?:[A-Z]\.[ ]?){1,3}[A-Z][a-z]{2,})"),
        re.compile(r"मैं[ ]+([\u0900-\u097f]+(?:[ ][\u0900-\u097f]+)?)[ ]+(?:बोल|हूँ|हूं)"),
        re.compile(r"(?:मेरा नाम|नाम)[ :]+([\u0900-\u097f]+(?:[ ](?!है|हूँ|और)[\u0900-\u097f]+)?)"),
    )

    def __init__(self) -> None:
        super().__init__(supported_entities=["PERSON"], supported_language="en")

    def load(self) -> None:
        """Nothing to load."""

    def analyze(
        self, text: str, entities: list[str], nlp_artifacts: NlpArtifacts | None = None
    ) -> list[RecognizerResult]:
        return [
            RecognizerResult("PERSON", match.start(1), match.end(1), 0.6)
            for cue in self.cues
            for match in cue.finditer(text)
        ]


# Endings of many Indian names, such as Pendharkar, Daruwalla and Sukhwinder.
_NAME_ENDING = re.compile(
    r"(?!(?:bangla|pra|kedar|badri|amar)(?:desh|nath)$)"
    r"[a-z]{3,}(?:kar|walla?|wala|appa|amma|nathan|swamy|m[ou]o?rthy|jeet|preet|inder|endran?"
    r"|esh|bhai|ben|nath|ullah|uddin|lingam|mohan|kumar|kumari|reddy|singh|das|dev|raj)"
)


class NameListRecognizer(EntityRecognizer):
    """Finds names from a list, with the initials and surnames next to them."""

    _word = re.compile(r"[\u0900-\u097f]+|[^\W\d_]+")

    def __init__(self) -> None:
        super().__init__(supported_entities=["PERSON"], supported_language="en")

    def load(self) -> None:
        """Nothing to load."""

    @staticmethod
    def _is_name(word: str) -> bool:
        lower = word.lower()
        return (
            lower in NAMES
            or word in DEVANAGARI_NAMES
            or (word[0].isupper() and lower in CAPITALIZED_NAMES)
            or (word[0].isupper() and _NAME_ENDING.fullmatch(lower) is not None)
        )

    @staticmethod
    def _is_business(word: str) -> bool:
        """True for "Hospital" but not "hospital", as in "ramesh hospital mein hai"."""
        return word[:1].isupper() and word.lower() in NOT_A_PERSON_AFTER

    @staticmethod
    def _is_initial(word: str) -> bool:
        return len(word) == 1 and word.isupper()

    def analyze(
        self, text: str, entities: list[str], nlp_artifacts: NlpArtifacts | None = None
    ) -> list[RecognizerResult]:
        words = [(match[0], match.start(), match.end()) for match in self._word.finditer(text)]

        def adjacent(left: int) -> bool:
            gap = text[words[left][2] : words[left + 1][1]]
            return gap in (" ", ".", ". ", "'")

        results = []
        index = 0
        while index < len(words):
            if not self._is_name(words[index][0]):
                index += 1
                continue
            first = last = index
            while first > 0 and adjacent(first - 1):
                before = words[first - 1][0]
                if not (self._is_name(before) or self._is_initial(before)):
                    break
                first -= 1
            capitalized = words[index][0][0].isupper()
            shouted = len(words[index][0]) > 1 and words[index][0].isupper()
            following = ""
            while last + 1 < len(words) and adjacent(last):
                following = words[last + 1][0]
                lower = following.lower()
                if self._is_business(following) or not (
                    self._is_name(following)
                    or self._is_initial(following)
                    or (capitalized and following.istitle() and lower not in NOT_NAMES)
                    or (shouted and following.isupper() and lower not in NOT_NAMES)
                ):
                    break
                last += 1
                following = ""
            if not self._is_business(following):
                results.append(RecognizerResult("PERSON", words[first][1], words[last][2], 0.6))
            index = last + 1
        return results
