# Copyright 2022 DeepL SE (https://www.deepl.com)
# Use of this source code is governed by an MIT
# license that can be found in the LICENSE file.

import datetime
import random
import string
import time
from typing import Any, Callable, Iterable, List, Optional, TypeVar

import deepl

# Identifies the resources created by this test process.
_RUN_ID = "{}-{}".format(
    datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d%H%M"),
    "".join(random.choices(string.ascii_lowercase + string.digits, k=6)),
)

# Prefix of the names of all resources created by this suite.
_NAME_PREFIX = "sdktest-python-"

# Age after which no running test still uses a resource of this suite.
STALE_AGE = datetime.timedelta(hours=1)

# Longest total wait while the API reports the quota as exceeded.
QUOTA_RETRY_LIMIT_S = 180

# A job is done within about a minute; the document polling interval is 5 s.
JOB_TIMEOUT_S = 180

T = TypeVar("T")


def get_unique_name(label: str) -> str:
    """Returns a resource name that no other run uses and that shows who
    created the resource: sdktest-python-<yyyymmddHHMM>-<rand6>-<label>."""
    return f"{_NAME_PREFIX}{_RUN_ID}-{label}"


def get_when_visible(get_resource: Callable[[], T]) -> T:
    """Calls get_resource until the API finds a resource that was just
    created: it can be briefly invisible."""
    for _ in range(9):
        try:
            return get_resource()
        except deepl.NotFoundException:
            time.sleep(1)
    return get_resource()


def retry_while_quota_exceeded(
    create: Callable[[], T],
    clean_up: Optional[Callable[[], None]] = None,
    *,
    limit_s: float = QUOTA_RETRY_LIMIT_S,
    sleep: Callable[[float], Any] = time.sleep,
) -> T:
    """Calls create, retrying after a random 10-30 s while the API answers
    HTTP 456 (quota exceeded), for at most limit_s of waiting in total.

    The client library pipelines share one test account with a limit on the
    number of stored example documents and translation memories, so
    overlapping runs can briefly reach it. A lasting quota error still fails.
    create must not have created anything when it fails with HTTP 456.
    clean_up runs once before the first retry, to delete items that earlier
    runs left behind; it is best effort and its failure is ignored.
    """
    waited = 0.0
    attempt = 1
    while True:
        try:
            return create()
        except deepl.DeepLException as error:
            if not _is_quota_exceeded(error):
                raise
            delay = random.uniform(10, 30)
            if waited + delay > limit_s:
                raise AssertionError(
                    "The API still reported the quota as exceeded after "
                    f"{attempt} attempts over {waited:.0f} s: {error}"
                ) from error
            if attempt == 1 and clean_up is not None:
                try:
                    clean_up()
                except Exception:
                    pass  # Best effort: the retry decides the outcome.
            sleep(delay)
            waited += delay
            attempt += 1


def _is_quota_exceeded(error: Exception) -> bool:
    """Whether error is HTTP 456, directly or as the cause of an example
    document import that created no job."""
    if isinstance(error, deepl.QuotaExceededException):
        return True
    return (
        isinstance(error, deepl.ExampleDocumentJobException)
        and error.job_id is None
        and isinstance(error.__cause__, deepl.QuotaExceededException)
    )


def is_stale(
    name: str,
    creation_time: Optional[datetime.datetime],
    now: datetime.datetime,
) -> bool:
    """Whether this suite left the resource behind: its name has the suite's
    prefix and it is older than STALE_AGE, so no running test uses it."""
    return (
        name.startswith(_NAME_PREFIX)
        and creation_time is not None
        and now - creation_time > STALE_AGE
    )


def delete_stale_example_documents(client: deepl.DeepLClient) -> None:
    _delete_stale(
        lambda page: client.list_example_documents(page=page, page_size=25),
        lambda document: document.example_document_id,
        client.delete_example_document,
    )


def delete_stale_translation_memories(client: deepl.DeepLClient) -> None:
    _delete_stale(
        lambda page: client.list_translation_memories(page=page, page_size=25),
        lambda memory: memory.translation_memory_id,
        client.delete_translation_memory,
    )


def _delete_stale(
    list_page: Callable[[int], Iterable[Any]],
    get_id: Callable[[Any], str],
    delete: Callable[[str], Any],
) -> None:
    now = datetime.datetime.now(datetime.timezone.utc)
    stale: List[str] = []
    for page in range(40):
        items = list(list_page(page))
        if not items:
            break
        stale += [
            get_id(item)
            for item in items
            if is_stale(item.name, item.creation_time, now)
        ]
    for item_id in stale:
        try:
            delete(item_id)
        except deepl.NotFoundException:
            pass  # Another run deleted it first.
