import pytest

from pii_shield.names import CAPITALIZED_NAMES, NAMES, ORDINARY_WORDS
from pii_shield.recognizers import NameListRecognizer

# Synthetic numbers: 234123412346 and 987654321096 pass the Verhoeff check.


def found(detector, text, names=False):
    return [(s.entity, text[s.start : s.end]) for s in detector.detect(text, names)]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Aadhaar 234123412346", ("AADHAAR", "234123412346")),
        ("no. 2341 2341 2346 ok", ("AADHAAR", "2341 2341 2346")),
        ("2341-2341-2346", ("AADHAAR", "2341-2341-2346")),
        ("2341\u00a02341\u20132346", ("AADHAAR", "2341\u00a02341\u20132346")),
        ("२३४१ २३४१ २३४६", ("AADHAAR", "२३४१ २३४१ २३४६")),
        ("id_234123412346", ("AADHAAR", "234123412346")),
        ("my aadhaar is 1234 5678 9012", ("AADHAAR", "1234 5678 9012")),
        ("आधार 234123412345", ("AADHAAR", "234123412345")),
        ("PAN ABCPE1234F", ("PAN", "ABCPE1234F")),
        ("abcpe1234f", ("PAN", "abcpe1234f")),
        ("my pan is ABCDE1234F", ("PAN", "ABCDE1234F")),
        ("call 9876543210", ("PHONE", "9876543210")),
        ("+91 98765 43210", ("PHONE", "+91 98765 43210")),
        ("+91-9876543210", ("PHONE", "+91-9876543210")),
        ("(+91) 98765-43210", ("PHONE", "(+91) 98765-43210")),
        ("09876543210", ("PHONE", "09876543210")),
        ("987 654 3210", ("PHONE", "987 654 3210")),
        ("ravi.k@okaxis.", ("UPI", "ravi.k@okaxis")),
        ("9876543210@ybl", ("UPI", "9876543210@ybl")),
        ("pay asha@newbank now", ("UPI", "asha@newbank")),
        ("mail ravi.k@example.co.in.", ("EMAIL", "ravi.k@example.co.in")),
        ("ravi@corp.local", ("EMAIL", "ravi@corp.local")),
    ],
)
def test_finds_structured_pii(detector, text, expected):
    assert found(detector, text) == [expected]


@pytest.mark.parametrize(
    "text",
    [
        "Order 234123412345 shipped",  # 12 digits, checksum fails, no Aadhaar wording
        "epoch 1766650000 or 1766650000123",
        "Updated 2026-12-25 10:30:00",
        "Compare 2021, 2022, 2023 and 2024",
        "Total 7,65,432.00 of 98,765,432",
        "IFSC HDFC0001234, PIN 560001",
        "import @types/node and react@latest",
        "server 192.168.10.255 v1.2.3",
        "txn 550e8400-e29b-41d4-a716-446655440000",
    ],
)
def test_ignores_lookalikes(detector, text):
    assert found(detector, text) == []


@pytest.mark.parametrize(
    ("text", "name"),
    [
        ("Please email Priya Sharma about the loan.", "Priya Sharma"),
        ("mera naam rahul hai", "rahul"),
        ("Customer name: venkatesh iyer", "venkatesh iyer"),
        ("मेरा नाम सुनीता है", "सुनीता"),
        ("My name is Thangjam.", "Thangjam"),
        ("complaint from joginder, house 14", "joginder"),
        ("17,Jatin Malhotra,8527012345", "Jatin Malhotra"),
        ("A. Fernandes; P. Shetty; M. Kamat", "P. Shetty"),
        ("NAME ON CARD JATIN B MISTRYWALA", "JATIN B MISTRYWALA"),
        ("[12/11, 9:14] Quillon: done", "Quillon"),
        ("New maid: Zubeida", "Zubeida"),
        ("Ask Mr Pendharkar", "Pendharkar"),
        ("मैं मीना कुमारी बोल रही हूँ", "मीना कुमारी"),
    ],
)
def test_finds_names(detector, text, name):
    assert ("PERSON", name) in found(detector, text, names=True)


@pytest.mark.parametrize(
    "text",
    [
        "kal ka order abhi tak nahi aaya, kya status hai?",
        "Enter the OTP and UPI PIN",
        "Lakshmi Bank branch near Ganesh Temple",
        "Order from Rajesh Electronics, Krishna Nagar",
        "prem aur asha se jeena chahiye",
    ],
)
def test_ignores_words_that_only_look_like_names(detector, text):
    assert found(detector, text, names=True) == []


def test_business_words_hide_a_name_only_when_capitalized():
    def names(text):
        return [text[r.start : r.end] for r in NameListRecognizer().analyze(text, ["PERSON"])]

    assert names("ramesh hospital mein hai") == ["ramesh"]
    assert names("Ramesh Hospital is closed") == []


def test_no_detected_character_is_lost_when_spans_overlap():
    from pii_shield.detector import Span, _without_overlaps

    text = "Ravi 9876543210 Kumar"
    spans = [Span("PERSON", 0, len(text)), Span("PHONE", 5, 15)]
    assert _without_overlaps(spans, text) == [
        Span("PERSON", 0, 4),
        Span("PHONE", 5, 15),
        Span("PERSON", 16, 21),
    ]


@pytest.mark.parametrize(
    ("text", "name"),
    [
        ("कल हरप्रीत आएगी", "हरप्रीत"),  # Only the Latin spelling is listed.
        ("यह फ़ाइल पुत्र ओंकारनाथ की है", "ओंकारनाथ"),
        ("roll|student|marks\n03|zilpha tenn|81", "zilpha tenn"),
        ("id,Customer Name,city\n4,Quenby Orr,Pune", "Quenby Orr"),
        ('{"payer":"zilpha tenn","amount":20}', "zilpha tenn"),
        ("Please review.\n\nRegards,\nQuenby", "Quenby"),
        ("meri beti Quenby ko fever hai", "Quenby"),
        ("hi i am pooja salunkhe", "pooja salunkhe"),
        ("Call Pradipp today", "Pradipp"),
        ("कल विजय आएगा", "विजय"),
        ("vikas ko call karo", "vikas"),
    ],
)
def test_finds_names_from_their_setting_or_sound(detector, text, name):
    assert any(name in value for _, value in found(detector, text, names=True))


@pytest.mark.parametrize(
    "text",
    [
        "Refresh the page. Remainder is zero.",
        "id,file name,size\n4,quarterly summary,20",
        "मंदिर में खाना राज्य सरकार देती है",
        "Kal subah jaldi uthna hai, alarm laga dena.",
        "ab raat ko ek hi goli leni hai",
        "She will miss school today",
    ],
)
def test_new_name_rules_ignore_ordinary_words(detector, text):
    assert found(detector, text, names=True) == []


def test_hinglish_rule_keeps_names(detector):
    text = "Zilpha Tenn ki shaadi hai, zilpha ko bola tha"
    assert found(detector, text, names=True)[0] == ("PERSON", "Zilpha Tenn")
    assert "shaadi" not in str(found(detector, text, names=True))
    assert found(detector, "ezhilarasi ko phone karna hai", names=True) == [
        ("PERSON", "ezhilarasi")
    ]
    assert found(detector, "my grandmother kuttiyamma keeps forgetting her tablets", names=True)


def test_business_upi_handle(detector):
    text = "Ravi ko bolo ravi-electricals@okbizaxis galat hai"
    assert ("UPI", "ravi-electricals@okbizaxis") in found(detector, text)


def test_ordinary_words_are_never_listed_names():
    assert ORDINARY_WORDS.isdisjoint(NAMES | CAPITALIZED_NAMES)
    assert {"shaadi", "raat", "likhna"} <= ORDINARY_WORDS
