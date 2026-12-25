"""Recognizers for Indian identifiers. They expect text from `fold`."""

import re
import unicodedata
from collections.abc import Iterator
from itertools import accumulate

from presidio_analyzer import EntityRecognizer, RecognizerResult
from presidio_analyzer.nlp_engine import NlpArtifacts
from presidio_analyzer.predefined_recognizers import InAadhaarRecognizer

from pii_shield.names import (
    CAPITALIZED_NAMES,
    DEVANAGARI_NAMES,
    DEVANAGARI_WORDS,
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
    # Any grouping: used only after "+91" or next to phone wording.
    _any_grouping = r"[6-9](?:[ \-]?\d){9}"
    strong = re.compile(
        rf"(?<!\d)(?=((?:\(?(?:\+|00)?91{_GAP}(?:0{_GAP})?|\(?0{_GAP})?(?:{_number})"
        rf"|\+91[ \-]?{_any_grouping})(?!\d))"
    )
    weak = re.compile(rf"(?<!\d)(?=({_any_grouping})(?!\d))")
    cue = re.compile(
        r"(?<![a-z])(?:tele)?(?:phone|mob(?:ile)?|call|whatsapp|contact)|फोन|फ़ोन|मोबाइल",
        re.IGNORECASE,
    )


# Handles issued by banks and payment apps.
UPI_HANDLES = (
    "abfspay airtel airtelpaymentsbank allbank amazonpay apl aubank axisb axisbank axisgo axl "
    "barodampay bandhan boi bpunity cbin cboi centralbank cmsidfc cnrb csbpay dbs dcb dlb "
    "equitas federal fbl fam finobank freecharge goaxb hdfcbank hdfcbankjd hsbc ibl icici "
    "idbi idfcbank idfcfirst ikwik indianbank indus indusind iob jio jiopay jupiteraxis "
    "kaypay kbl kotak kvb mahb mairtel naviaxis obc okaxis okbizaxis okbizicici "
    "okhdfcbank okicici oksbi paytm payzapp pingpay pnb postbank postpaid pthdfc ptaxis ptsbi "
    "ptyes rajgovhdfcbank rapl rbl "
    "sbi sc shriramhdfcbank sib slice superyes tapicici timecosmos trans uboi ucobank "
    "unionbank unionbankofindia upi utbi waaxis wahdfcbank waicici wasbi yapl ybl yes yesbank "
    "yespay yesg "
).split()


class UpiRecognizer(IdRecognizer):
    entity = "UPI"
    # An email such as a@icici.com also matches up to "icici", but the longer match wins.
    _end = r"(?![^\W_])"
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
    "|recipient|beneficiary|payee|payer|passenger|guest|assignee|beti|beta|behen|bhai|dost|padosi"
    "|pati|patni|mummy|papa|chacha|chachi|mama|mami|mausi|bua|dada|dadi|nana|nani"
)
_DEVANAGARI = r"[\u0900-\u0963\u0970-\u097f]+"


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
            r"\b(?:mr|mrs|ms|dr|shri|shree|sri|smt|kumari|adv|prof|er"
            r"|miss(?! (?:school|class|work|you|me|it|him|her|this|that|any)\b))\b\.?[ ]"
            rf"({_FULL})",
            re.IGNORECASE,
        ),
        re.compile(
            rf"\b({_WORD})[ ](?:ji|bhai|bhaiya|didi|sahab|saab|garu|anna|aunty|uncle"
            r"|chacha|chachi|akka|amma|babu|madam|sir|tai|dada|ben|bhau)\b",
            re.IGNORECASE,
        ),
        re.compile(rf"\b(?:i am|i'm|main|{_ROLES})[ :,]+({_CAPITALIZED})", re.IGNORECASE),
        # Chat exports: "[12/11, 9:14] Divya: hi" and "12/11/26, 9:14 - Divya: hi".
        re.compile(r"(?m)^.{0,30}\d(?:[ ]?[APap][Mm])?(?:\]| -) ([^\W\d_][\w .']{1,40}):"),
        # Initials, as in "P. Shetty" and "K. R. Meenakshi".
        re.compile(r"(?<![A-Za-z0-9.])((?:[A-Z]\.[ ]?){1,3}[A-Z][a-z]{2,})"),
        # Greetings and signatures.
        re.compile(rf"\b(?:hi|hello|hey|dear|namaste|cc)[ ]({_CAPITALIZED})(?=[ ]?[,!:\n])", re.I),
        re.compile(
            r"\b(?:regards|thanks|thank you|sincerely|faithfully|cheers|signed|by)[,.]?[ ]?\r?\n\s*"
            rf"({_CAPITALIZED})",
            re.IGNORECASE,
        ),
        # "Meera, please call" and "Meera, can you call" at the start of a line.
        re.compile(r"(?m)^([A-Z][a-z]{2,}),[ ](?:please|pls|kindly|can you|could you|will you)\b"),
        # A quoted value, as in `"payer":"asha rao"`. One word must have a capital.
        re.compile(
            rf"\b(?:{_ROLES}|customer|user|member|owner|holder|author|sender|receiver|doctor|agent)"
            r"(?:_?name)?[\"']?[ ]?[:=][ ]?[\"']"
            r"((?-i:[A-Z][a-z]+)|[^\W\d_][^\W\d_.']*(?:[ ][^\W\d_][^\W\d_.']*\.?){1,3})[\"']",
            re.IGNORECASE,
        ),
        re.compile(
            r"(?:श्री|श्रीमती|सुश्री|डॉ\.?|पुत्र|पुत्री|पत्नी|भवदीय,?|प्रार्थी|खाताधारक:?|नाव)\s+"
            rf"({_DEVANAGARI}(?:[ ]{_DEVANAGARI})?)"
        ),
        re.compile(
            rf"(?<![\u0900-\u097f])({_DEVANAGARI})[ ]"
            rf"(?:जी|दीदी|भैया|भाई|साहब|आंटी|अंकल|मैडम|सर)(?!{_DEVANAGARI})"
        ),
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
        ] + [RecognizerResult("PERSON", start, end, 0.6) for start, end in _name_cells(text)]


_NAME_COLUMN = re.compile(
    rf"\b(?:names?|naam|{_ROLES}|customer|member|owner|holder|sender|receiver|doctor|agent)\b"
    r"|(?<=[a-z])(?-i:Name)\b",
    re.IGNORECASE,
)
_NOT_NAME_COLUMN = re.compile(
    r"id|no|num|number|code|type|phone|mobile|email|age|status|count|bank|branch|company|product"
    r"|item|file|city|date|address|aadhaar|pan|upi|host|user ?name",
    re.IGNORECASE,
)


def _name_cells(text: str) -> Iterator[tuple[int, int]]:
    """Find the cells under a heading such as "name" or "patient" in a delimited table."""
    delimiter, width, columns = "", 0, list[int]()
    offset = 0
    for line in text.splitlines(keepends=True):
        cells = line.rstrip().split(delimiter) if delimiter else []
        if not columns or len(cells) != width:
            delimiter = max(",|;\t", key=line.count)
            cells = line.rstrip().split(delimiter)
            width = len(cells)
            headings = [re.sub(r"[_\W]+", " ", cell).strip() for cell in cells]
            columns = [
                index
                for index, heading in enumerate(headings)
                if len(heading) <= 30
                and _NAME_COLUMN.search(heading)
                and not any(_NOT_NAME_COLUMN.fullmatch(word) for word in heading.split())
            ]
            if width < 2 or max(map(len, headings)) > 30:
                columns = []
        else:
            starts = list(accumulate((len(cell) + 1 for cell in cells), initial=offset))
            for index in columns:
                cell = cells[index]
                value = cell.strip(" \"'")
                if len(value) > 1 and len(value) <= 60 and re.fullmatch(r"[^\d@:/\\=]+", value):
                    start = starts[index] + cell.index(value)
                    yield start, start + len(value)
        offset += len(line)


# Endings of many Indian names, such as Pendharkar, Daruwalla and Sukhwinder.
_NAME_ENDING = re.compile(
    r"(?!(?:bangla|pra|kedar|badri|amar)(?:desh|nath)$|refresh$|pandas$|lambdas$)"
    r"(?!.*(?:rem[ai]+nder|cylinder|finder|binder|grinder|hinder|tinder)$)"
    r"[a-z]{3,}(?:kar|walla?|wala|appa|amma|nathan|swamy|m[ou]o?rthy|jeet|preet|inder|endran?"
    r"|esh|bhai|ben|nath|ullah|uddin|lingam|mohan|kumar|kumari|reddy|singh|das|dev|raj)"
)


_SOUND_RULES = [
    (re.compile(pattern), sound)
    for pattern, sound in (
        ("ph", "f"),
        ("sh", "s"),
        ("c(?!h)|q", "k"),
        ("(?<=[bcdgjkpt])h", ""),
        ("x", "ks"),
        ("ee|y", "i"),
        ("oo", "u"),
        ("ou", "au"),
        ("w", "v"),
        ("z", "j"),
        ("m(?=[bp])", "n"),
        (r"(.)\1+", r"\1"),
    )
]


def _sound(word: str) -> str:
    """Reduce spelling variants, such as Pooja and Puja, to one form."""
    for pattern, sound in _SOUND_RULES:
        word = pattern.sub(sound, word)
    return word


_SOUNDS = frozenset(sound for name in NAMES if len(sound := _sound(name)) >= 4)

_CONSONANTS = dict(
    zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ", "kkggnccjjnttddnttddnpfbbmirlvssshl", strict=True)
)
_VOWELS = dict(
    zip(
        "अआइईउऊऋएऐओऔािीुूृेैोौॉॅऑ",
        "a a i i u u ri e ai o au a i i u u ri e ai o au o e o".split(),
        strict=True,
    )
)


def _without_short_a(sound: str) -> set[str]:
    """The sound with each choice of non-initial "a" left out."""
    forms = {sound[:1]}
    for char in sound[1:]:
        forms = {form + char for form in forms} | (forms if char == "a" else set())
    return {_sound(form) for form in forms}


_DEVANAGARI_NOT_ALONE = DEVANAGARI_WORDS | NOT_NAMES

# Devanagari does not write the short "a", so राकेश reads as "rakes" but रमेश as "rmes".
_WRITTEN_SOUNDS = frozenset(
    form for sound in _SOUNDS for form in _without_short_a(sound) if len(form) >= 4
)


def _written_sounds(word: str) -> set[str]:
    """The Latin sound of a Devanagari word as written, with either reading of a nasal dot."""
    letters = [
        _CONSONANTS.get(char) or _VOWELS.get(char) or ("N" if char in "ंँ" else "")
        for char in unicodedata.normalize("NFD", word)
    ]
    sound = "".join(letters)
    return {_sound(sound.replace("N", nasal)) for nasal in "nm"}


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
        if "\u0900" <= word[0] <= "\u097f":
            return word not in _DEVANAGARI_NOT_ALONE and (
                word in DEVANAGARI_NAMES or not _WRITTEN_SOUNDS.isdisjoint(_written_sounds(word))
            )
        return lower in NAMES or (
            word[0].isupper()
            and (
                lower in CAPITALIZED_NAMES
                or _NAME_ENDING.fullmatch(lower) is not None
                or (len(word) >= 5 and lower not in NOT_NAMES and _sound(lower) in _SOUNDS)
            )
        )

    @classmethod
    def _joins_a_name(cls, word: str) -> bool:
        """True for words that are names only beside one, as in "pooja salunkhe"."""
        return cls._is_name(word) or word.lower() in CAPITALIZED_NAMES or word in DEVANAGARI_WORDS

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
                if not (self._joins_a_name(before) or self._is_initial(before)):
                    break
                first -= 1
            capitalized = words[index][0][0].isupper()
            shouted = len(words[index][0]) > 1 and words[index][0].isupper()
            following = ""
            while last + 1 < len(words) and adjacent(last):
                following = words[last + 1][0]
                lower = following.lower()
                if self._is_business(following) or not (
                    self._joins_a_name(following)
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
