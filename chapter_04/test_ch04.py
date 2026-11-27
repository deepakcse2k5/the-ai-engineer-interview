import json

from extract import OrderRequest, extract

GOOD = json.dumps({"order_number": "KS-204511", "request_type": "return", "amount": 39.5})


def scripted(*replies):
    """A fake model that returns the given replies in order and records what it was sent."""
    sent = []

    def call_model(messages):
        sent.append(list(messages))
        return replies[len(sent) - 1]

    return call_model, sent


def test_valid_first_time():
    call, sent = scripted(GOOD)
    assert extract("I want to return KS-204511", call) == OrderRequest(
        order_number="KS-204511", request_type="return", amount=39.5
    )
    assert len(sent) == 1


def test_retries_once_with_the_error():
    call, sent = scripted('{"order_number": "204511", "request_type": "return"}', GOOD)
    assert extract("return 204511 please", call).order_number == "KS-204511"
    assert "Invalid" in sent[1][-1]["content"]


def test_gives_up_after_two_bad_replies():
    call, _ = scripted("not json", '{"request_type": "refund"}')
    assert extract("help", call) is None
