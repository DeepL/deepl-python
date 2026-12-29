# Copyright 2026 DeepL SE (https://www.deepl.com)
# Use of this source code is governed by an MIT
# license that can be found in the LICENSE file.

"""Checks the real-API suite's retry on HTTP 456 without requests or
waiting."""

import datetime

import deepl
import pytest

from ..real_api.helpers import is_stale, retry_while_quota_exceeded


def _failing(error, failures):
    """Returns a create function that raises error failures times, then
    returns "created", and the list of its calls."""
    calls = []

    def create():
        calls.append(None)
        if len(calls) <= failures:
            raise error
        return "created"

    return create, calls


def test_retries_until_the_quota_is_available():
    create, calls = _failing(deepl.QuotaExceededException("Quota"), 2)
    delays = []
    clean_ups = []

    result = retry_while_quota_exceeded(
        create, lambda: clean_ups.append(len(calls)), sleep=delays.append
    )

    assert result == "created"
    assert len(calls) == 3
    assert clean_ups == [1]
    assert len(delays) == 2
    assert all(10 <= delay <= 30 for delay in delays)


def test_retries_an_example_document_import_that_created_no_job():
    error = deepl.ExampleDocumentJobException("import failed")
    error.__cause__ = deepl.QuotaExceededException("Quota")
    create, calls = _failing(error, 1)

    assert retry_while_quota_exceeded(create, sleep=lambda s: None)
    assert len(calls) == 2


def test_gives_up_after_the_limit_and_keeps_the_error():
    quota_error = deepl.QuotaExceededException("Quota")
    create, calls = _failing(quota_error, 1000)
    delays = []

    with pytest.raises(AssertionError, match="quota as exceeded") as info:
        retry_while_quota_exceeded(create, sleep=delays.append)

    assert info.value.__cause__ is quota_error
    assert len(calls) == len(delays) + 1
    assert 150 <= sum(delays) <= 180


def test_a_failing_clean_up_does_not_hide_the_quota_error():
    create, calls = _failing(deepl.QuotaExceededException("Quota"), 1000)

    def clean_up():
        raise deepl.DeepLException("list failed")

    with pytest.raises(AssertionError, match="quota as exceeded"):
        retry_while_quota_exceeded(create, clean_up, sleep=lambda s: None)


@pytest.mark.parametrize(
    "error",
    [
        deepl.AuthorizationException("Forbidden"),
        deepl.ExampleDocumentJobException("import failed", job_id="job-id"),
    ],
)
def test_does_not_retry_other_errors(error):
    error.__cause__ = deepl.QuotaExceededException("Quota")
    create, calls = _failing(error, 1)
    delays = []

    with pytest.raises(type(error)):
        retry_while_quota_exceeded(create, sleep=delays.append)

    assert len(calls) == 1
    assert delays == []


@pytest.mark.parametrize(
    "name, age_minutes, stale",
    [
        ("sdktest-python-202612281054-abc123-example-document", 61, True),
        ("sdktest-python-202612281054-abc123-example-document", 59, False),
        ("sdktest-java-202612281054-abc123-example-document", 600, False),
        ("customer document", 600, False),
    ],
)
def test_only_old_items_with_our_prefix_are_stale(name, age_minutes, stale):
    now = datetime.datetime(2026, 12, 29, 12, tzinfo=datetime.timezone.utc)
    created = now - datetime.timedelta(minutes=age_minutes)

    assert is_stale(name, created, now) == stale
    assert not is_stale(name, None, now)
