import pytest

from eval.real_llm_check import ALL, NAME, PAN, RECORD, problems


def test_restored_reply_passes() -> None:
    assert problems(RECORD, ALL) == []


@pytest.mark.parametrize("token", ["<PAN_1>", "PAN_1", "[Pan 1]", r"PAN\_1", "&lt;PAN_1&gt;"])
def test_unrestored_placeholder_fails(token: str) -> None:
    found = problems(f"{NAME}, {token}", [NAME, PAN])
    assert found[0] == f"missing {PAN}"
    assert found[1].startswith("left as ")
