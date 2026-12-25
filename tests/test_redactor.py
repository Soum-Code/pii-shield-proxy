import json
import time

import pytest

from pii_shield.redactor import StreamRestorer, _original, redact, restore

MAPPING = {"<PERSON_1>": 'Asha "A" Rao', "<PHONE_1>": "9876543210", "<PHONE_10>": "9876543211"}


def test_same_value_gets_the_same_placeholder(detector):
    payload = {"messages": [{"content": "9876543210 or 9876543211, prefer 9876543210"}]}
    redacted, mapping = redact(payload, detector)
    assert redacted["messages"][0]["content"] == "<PHONE_1> or <PHONE_2>, prefer <PHONE_1>"
    assert restore(redacted, mapping) == payload


def test_scans_every_part_of_the_body(detector):
    arguments = json.dumps({"to": "ravi\u0040example.com", "9876543210": 1}).replace("@", "\\u0040")
    payload = {
        "user": "ravi@example.com",
        "metadata": {"ravi@example.com": ["ABCPE1234F"]},
        "messages": [
            {"role": "system", "content": [{"type": "text", "text": "Aadhaar 234123412346"}]},
            {"tool_calls": [{"id": "call_9876543210", "function": {"arguments": arguments}}]},
        ],
        "phone": 9876543210,
    }
    sent = json.dumps(redact(payload, detector)[0])
    for secret in ("ravi", "ABCPE1234F", "234123412346", "9876543210"):
        assert secret not in sent


def test_seed_stays_a_number(detector):
    assert redact({"seed": 9876543210}, detector) == ({"seed": 9876543210}, {})


def test_name_missed_in_one_message_is_still_redacted(detector):
    payload = {"messages": [{"content": "My name is Thangjam."}, {"content": "thx, Thangjam;42"}]}
    assert "Thangjam" not in json.dumps(redact(payload, detector)[0])


def test_typed_placeholder_is_not_restored(detector):
    payload = {"messages": [{"content": "Explain <PHONE_1>. Call 9876543210."}]}
    redacted, mapping = redact(payload, detector)
    assert redacted["messages"][0]["content"] == "Explain <PHONE_1>. Call <PHONE_2>."
    assert restore(redacted, mapping) == payload


def test_restored_tool_arguments_stay_valid_json():
    reply = {"function": {"arguments": '{"name": "<PERSON_1>"}'}}
    assert json.loads(restore(reply, MAPPING)["function"]["arguments"]) == {"name": 'Asha "A" Rao'}


def chunk(delta, index=0, finish=None):
    return {"id": "x", "choices": [{"index": index, "delta": delta, "finish_reason": finish}]}


def run(chunks):
    restorer = StreamRestorer(MAPPING)
    out = [c for one in chunks for c in restorer.feed(one)]
    return out + restorer.finish()


def joined(chunks, index=0):
    return "".join(
        choice["delta"].get("content", "")
        for c in chunks
        for choice in c["choices"]
        if choice["index"] == index
    )


@pytest.mark.parametrize("size", range(1, 14))
def test_stream_restores_across_any_split(size):
    text = "Hi <PERSON_1>, a < b, <PHONE_10> not <PHONE_1> <PHONE_9> <PHONE_"
    pieces = [chunk({"content": text[i : i + size]}) for i in range(0, len(text), size)]
    expected = 'Hi Asha "A" Rao, a < b, 9876543211 not 9876543210 <PHONE_9> <PHONE_'
    assert joined(run([*pieces, chunk({}, finish="stop")])) == expected
    assert joined(run(pieces)) == expected


def test_held_text_is_sent_before_the_finish_reason():
    out = run([chunk({"content": "a <PHO"}), chunk({"content": "NE"}, finish="length")])
    assert joined(out) == "a <PHONE"
    assert [c["choices"][0]["finish_reason"] for c in out][-1] == "length"
    assert all(c["choices"][0]["finish_reason"] is None for c in out[:-1])


def test_choices_and_tool_calls_do_not_share_buffers():
    def call(index, text):
        return chunk({"tool_calls": [{"index": index, "function": {"arguments": text}}]})

    out = run([call(0, '"<PER'), call(1, '"<PHO'), call(0, 'SON_1>"'), call(1, 'NE_1>"')])
    seen = {0: "", 1: ""}
    for c in out:
        for tool in c["choices"][0]["delta"]["tool_calls"]:
            seen[tool["index"]] += tool["function"]["arguments"]
    assert json.loads(seen[0]) == 'Asha "A" Rao'
    assert json.loads(seen[1]) == "9876543210"

    out = run(
        [
            chunk({"content": "<PER"}, 0),
            chunk({"content": "<PHO"}, 1),
            chunk({"content": "SON_1>"}, 0),
            chunk({"content": "NE_1>"}, 1),
        ]
    )
    assert (joined(out, 0), joined(out, 1)) == ('Asha "A" Rao', "9876543210")


A = "2341 2341 2346"


@pytest.mark.parametrize(
    ("text", "secrets"),
    [
        # A number in front must not use up the first digits.
        (f"Room 4021: {A}", ["2341"]),
        (f"In 2024 {A}", ["2341"]),
        (f"Aadhaar for flat 4021: {A}", ["2341", "2346"]),
        ("Ext 80001 98765 43210", ["98765", "43210"]),
        # JSON inside a string.
        (r'{"p": "PAN:\nABCPE1234F"}', ["ABCPE1234F"]),
        (r'{"p": "+91\u00a098765\u00a043210"}', ["98765", "43210"]),
        (r'{"p": "ravi\u0040example.com"}', ["ravi"]),
        (r'{"p": "{\"q\": \"ravi\\u0040example.com\"}"}', ["ravi"]),
        # Line breaks, invisible characters, URL encoding.
        ("2341 2341\n2346", ["2341", "2346"]),
        ("98765\t43210", ["98765", "43210"]),
        ("ABCPE\u200b1234F", ["ABCPE", "1234F"]),
        ("ravi.k@\u200bexample.com", ["ravi"]),
        ("98765\u221243210", ["98765", "43210"]),
        ("?email=ravi.k%40example.com&p=%2B91%2098765%2043210", ["ravi", "98765", "43210"]),
        # Other groupings.
        ("98-7654-3210", ["7654", "3210"]),
        ("98765 432 10", ["98765", "432"]),
        ("+91 (98765) 43210", ["98765", "43210"]),
        ("9 8 7 6 5 4 3 2 1 0", ["9 8", "1 0"]),
        ("234123 412346", ["234123", "412346"]),
        ("234 123 412 346", ["234", "346"]),
        ("2341_2341_2346", ["2341", "2346"]),
        ("2 3 4 1 2 3 4 1 2 3 4 6", ["2 3", "4 6"]),
        ("PANABCPE1234F", ["ABCPE"]),
        ("ABCPE  1234F", ["ABCPE", "1234F"]),
        ("send to ravi@ybl- now", ["ravi"]),
        ("d'souza@example.com", ["d'", "souza"]),
        (f"{'a' * 70}@example.com", ["a"]),
    ],
)
def test_red_team_text_does_not_leak(detector, text, secrets):
    payload = {"messages": [{"role": "tool", "content": text}]}
    redacted, mapping = redact(payload, detector)
    sent = redacted["messages"][0]["content"].replace("email", "")
    assert [s for s in secrets if s in sent] == []
    # Escaped letters come back decoded, and line breaks inside numbers as spaces.
    restored = restore(redacted, mapping)["messages"][0]["content"]
    assert _original(restored) == _original(text)


@pytest.mark.parametrize(
    "arguments",
    [
        {"name": "rahul sharma"},
        {"customerName": "rahul sharma"},
        {"aadhaar": "234567890123"},
        {"aadhaar_no": 234567890123},
        {"pan_number": "ABCDE1234F"},
        {"upi": "ravi@newbank"},
    ],
)
def test_the_key_of_a_value_is_used_as_a_cue(detector, arguments):
    function = {"name": "save", "arguments": json.dumps(arguments)}
    redacted, mapping = redact({"messages": [{"tool_calls": [{"function": function}]}]}, detector)
    sent = redacted["messages"][0]["tool_calls"][0]["function"]
    (value,) = json.loads(sent["arguments"]).values()
    assert value in mapping
    assert sent["name"] == "save"


def test_full_name_in_a_message_name_or_key_is_redacted(detector):
    payload = {
        "metadata": {"Priya Sharma": "x"},
        "messages": [{"role": "user", "name": "Priya Sharma", "content": "I am Priya Sharma"}],
    }
    redacted, _ = redact(payload, detector)
    assert "Priya" not in json.dumps(redacted)
    assert redacted["messages"][0]["name"] == "PERSON_1"


def test_tool_definitions_are_left_alone(detector):
    schema = {"type": "object", "properties": {"name": {"type": "string"}}, "maximum": 9999999999}
    function = {"name": "get_customer", "description": "Look up a customer.", "parameters": schema}
    payload = {
        "tools": [{"type": "function", "function": function}],
        "tool_choice": {"type": "function", "function": {"name": "get_customer"}},
        "temperature": 0.5,
    }
    assert redact(payload, detector) == (payload, {})


def test_restored_names_never_contain_line_breaks_or_quotes(detector):
    text = 'Customer: Rahul\nSharma called. Ask "Priya Sharma" and Rahul "Bunty" Sharma.'
    _, mapping = redact({"messages": [{"content": text}]}, detector)
    assert mapping
    assert not any(char in value for value in mapping.values() for char in '\n"')


def test_empty_finish_reason_does_not_end_the_choice():
    out = run([chunk({"content": "<PHO"}, finish=""), chunk({"content": "NE_1>"}, finish="")])
    assert joined(out) == "9876543210"


@pytest.mark.parametrize(
    "unit", ["a", "9", "9 ", "\\", "a@", "a.", "(+91(", f"{A} ", "9876543210,"]
)
def test_hostile_input_is_not_slow(detector, unit):
    started = time.perf_counter()
    detector.detect(unit * (100_000 // len(unit)), names=False)
    assert time.perf_counter() - started < 15


def send(detector, **body):
    redacted, mapping = redact({"messages": [], **body}, detector)
    return json.dumps(redacted, ensure_ascii=False), mapping


@pytest.mark.parametrize(
    "text",
    ["Send to q8842x@okaxis-GPay", "q8842x@okaxis_1", "UPI q8842x@okaxis.2 items"],
)
def test_upi_id_joined_to_other_text_is_redacted(detector, text):
    assert "q8842x" not in send(detector, user=text)[0]


@pytest.mark.parametrize(
    "text",
    [
        "phone 9876 5432 10",
        "phone 98 765 43210",
        "phone 987 65 43210",
        "+91 987 6543 210",
        "+91-98-76543210",
    ],
)
def test_phone_in_an_unusual_grouping_is_redacted(detector, text):
    assert list(send(detector, user=text)[1].values()) == [text.removeprefix("phone ")]


def test_many_short_strings_are_not_slow(detector):
    started = time.perf_counter()
    send(detector, metadata=[f"item {i}" for i in range(4000)])
    assert time.perf_counter() - started < 8


def test_batched_strings_keep_their_own_names(detector):
    texts = ["Call Priya Sharma", "ok", "", "Rahul Verma is here", " "]
    assert detector.detect_all([(text, True, "") for text in texts]) == [
        detector.detect(text) for text in texts
    ]


def test_escaped_name_is_restored_as_text(detector):
    content = json.dumps({"name": "सुनीता शर्मा"})
    messages = [{"role": "tool", "content": content}, {"role": "user", "content": "सुनीता शर्मा"}]
    sent, mapping = send(detector, messages=messages)
    assert mapping == {"<PERSON_1>": "सुनीता शर्मा"}
    assert "u0938" not in sent
    assert "सुनीता" not in sent


def test_names_used_as_keys_are_redacted(detector):
    assert "Priya" not in send(detector, metadata={"Priya Sharma": 5000})[0]


def test_custom_and_legacy_function_names_are_left_alone(detector):
    body = {
        "tools": [{"type": "custom", "custom": {"name": "lookup"}}],
        "functions": [{"name": "get_weather"}],
        "function_call": {"name": "get_weather"},
    }
    assert send(detector, **body)[1] == {}
    # The same keys in ordinary data hold ordinary names.
    assert "Priya" not in send(detector, metadata={"custom": {"name": "Priya"}})[0]


def test_streamed_custom_tool_input_is_restored():
    restorer = StreamRestorer(MAPPING)
    text = ""
    for part in ("call <PHO", "NE_1>"):
        delta = {"tool_calls": [{"index": 0, "custom": {"input": part}}]}
        for chunk in restorer.feed({"choices": [{"index": 0, "delta": delta}]}):
            text += chunk["choices"][0]["delta"]["tool_calls"][0]["custom"]["input"]
    assert text == "call 9876543210"


def test_restored_numbers_never_break_json(detector):
    _, mapping = send(detector, user="Customer phone is 98765\n43210")
    assert json.loads(restore('{"phone":"<PHONE_1>"}', mapping)) == {"phone": "98765 43210"}
