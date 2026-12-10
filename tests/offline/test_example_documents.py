# Copyright 2026 DeepL SE (https://www.deepl.com)
# Use of this source code is governed by an MIT
# license that can be found in the LICENSE file.

import datetime

import deepl
import pytest
from deepl.api_data import (
    ExampleDocumentImport,
    ExampleDocumentInfo,
    ExampleDocumentJob,
)

from .client import failures_after_sending, make_deepl_client, url
from .matchers import bodyless_request, json_request, storage_request

NOW = datetime.datetime(2026, 11, 19, tzinfo=datetime.timezone.utc)
UPLOAD_URL = "https://storage.example.com/ed/upload?signature=abc"
DOCUMENT_JSON = {
    "example_document_id": "32f1815a-be0b-4ed8-9e73-d375f0131295",
    "name": "Member newsletter",
    "source_language": "de",
    "creation_time": "2026-11-19T09:38:46.107Z",
}
DOCUMENT_ID = DOCUMENT_JSON["example_document_id"]
IMPORT_JSON = {
    "job_id": "job-1",
    "upload_url": UPLOAD_URL,
    "expires_at": "2026-11-19T09:52:09.410Z",
}
CONTENT = "Liebe Mitglieder, willkommen zum Newsletter."


def job_json(status, **result):
    return {
        "job_id": "job-1",
        "product": "example_document",
        "operation": "import",
        "creation_time": "2026-11-19T09:37:09.355Z",
        "updated_time": "2026-11-19T09:38:46.107Z",
        "source_file": {"content_type": "text/plain", "content_length": 1070},
        "parameters": {"display_name": "Member newsletter"},
        "results": [{"status": status, **result}],
    }


def reply_with_job(mocked, status, **result):
    mocked.get(
        url("v3/example_documents/jobs/job-1"),
        json=job_json(status, **result),
        match=bodyless_request(),
    )


@pytest.mark.parametrize(
    "kwargs, body",
    [
        (
            {},
            {"source_file": {"file_name": "a.txt", "content_length": 10}},
        ),
        (
            {"content_type": "text/plain", "display_name": "Name"},
            {
                "source_file": {
                    "file_name": "a.txt",
                    "content_length": 10,
                    "content_type": "text/plain",
                },
                "parameters": {"display_name": "Name"},
            },
        ),
    ],
)
def test_sends_file_description_when_creating_import(mocked, kwargs, body):
    mocked.post(
        url("v3/example_documents/import"),
        status=202,
        json=IMPORT_JSON,
        match=json_request(body),
    )

    created = make_deepl_client().create_example_document_import(
        "a.txt", 10, **kwargs
    )

    assert isinstance(created, ExampleDocumentImport)
    assert created.job_id == "job-1"
    assert created.upload_url == UPLOAD_URL
    assert created.expires_at == datetime.datetime(
        2026, 11, 19, 9, 52, 9, 410000, tzinfo=datetime.timezone.utc
    )


def test_raises_for_invalid_arguments_before_any_request(mocked):
    client = make_deepl_client()

    with pytest.raises(ValueError, match="file_name must not be empty"):
        client.create_example_document_import("", 10)
    with pytest.raises(ValueError, match="greater than 0"):
        client.create_example_document_import("a.txt", 0)
    with pytest.raises(ValueError, match="example_document must not"):
        client.get_example_document("")
    with pytest.raises(ValueError, match="example_document must not"):
        client.delete_example_document("")
    with pytest.raises(ValueError, match="job must not be empty"):
        client.get_example_document_job("")
    assert len(mocked.calls) == 0


def test_sends_no_query_when_listing_without_arguments(mocked):
    mocked.get(
        url("v3/example_documents"),
        json={"example_documents": [], "total_count": 0},
        match=bodyless_request(),
    )

    assert make_deepl_client().list_example_documents() == []
    assert "?" not in mocked.calls[0].request.url


def test_sends_page_and_page_size_when_listing(mocked):
    mocked.get(
        url("v3/example_documents"),
        json={"example_documents": []},
        match=bodyless_request({"page": "2", "page_size": "25"}),
    )

    make_deepl_client().list_example_documents(page=2, page_size=25)


def test_parses_example_document_list(mocked):
    mocked.get(
        url("v3/example_documents"),
        json={
            "example_documents": [
                DOCUMENT_JSON,
                {
                    "example_document_id": "ed-2",
                    "name": "Annual report 2025",
                    "source_language": "en",
                    "creation_time": "2026-10-15T09:40:40.922Z",
                    "unknown_field": 1,
                },
            ],
            "total_count": 2,
        },
    )

    first, second = make_deepl_client().list_example_documents()

    assert isinstance(first, ExampleDocumentInfo)
    assert first.example_document_id == DOCUMENT_ID
    assert first.name == "Member newsletter"
    assert first.source_language == "de"
    assert first.creation_time == datetime.datetime(
        2026, 11, 19, 9, 38, 46, 107000, tzinfo=datetime.timezone.utc
    )
    assert second.name == "Annual report 2025"


@pytest.mark.parametrize(
    "document", [DOCUMENT_ID, ExampleDocumentInfo.from_json(DOCUMENT_JSON)]
)
def test_sends_get_when_getting_example_document(mocked, document):
    mocked.get(
        url(f"v3/example_documents/{DOCUMENT_ID}"),
        json=DOCUMENT_JSON,
        match=bodyless_request(),
    )

    fetched = make_deepl_client().get_example_document(document)

    assert fetched.example_document_id == DOCUMENT_ID


@pytest.mark.parametrize(
    "document", [DOCUMENT_ID, ExampleDocumentInfo.from_json(DOCUMENT_JSON)]
)
def test_sends_delete_when_deleting_example_document(mocked, document):
    mocked.delete(
        url(f"v3/example_documents/{DOCUMENT_ID}"),
        status=204,
        match=bodyless_request(),
    )

    assert make_deepl_client().delete_example_document(document) is None


def test_parses_completed_job(mocked):
    reply_with_job(
        mocked,
        "completed",
        example_document_id=DOCUMENT_ID,
        skipped_chunk_count=3,
    )

    job = make_deepl_client().get_example_document_job("job-1")

    assert isinstance(job, ExampleDocumentJob)
    assert job.status is deepl.ExampleDocumentJobStatus.COMPLETED
    assert job.done and job.ok
    assert job.example_document_id == DOCUMENT_ID
    assert job.result.example_document_id == DOCUMENT_ID
    assert job.result.skipped_chunk_count == 3
    assert job.product == "example_document"
    assert job.display_name == "Member newsletter"
    assert job.source_content_type == "text/plain"
    assert job.source_content_length == 1070


def test_parses_failed_job(mocked):
    reply_with_job(
        mocked,
        "failed",
        error={"message": "The uploaded document could not be read."},
    )

    job = make_deepl_client().get_example_document_job(
        ExampleDocumentJob("job-1", "import", [], NOW, NOW)
    )

    assert job.status is deepl.ExampleDocumentJobStatus.FAILED
    assert job.result.error_message == (
        "The uploaded document could not be read."
    )
    assert not job.ok
    assert not job.done
    assert job.example_document_id is None


def test_keeps_unknown_job_status_as_string(mocked):
    reply_with_job(mocked, "paused")

    job = make_deepl_client().get_example_document_job("job-1")

    assert type(job.status) is str
    assert job.status == "paused"
    assert job.ok and not job.done


def test_polls_job_until_it_is_done(mocked, no_sleep):
    reply_with_job(
        mocked,
        "awaiting_input",
        status_metadata={"required_action": "Waiting for upload"},
    )
    reply_with_job(mocked, "completed", example_document_id=DOCUMENT_ID)

    job = make_deepl_client().wait_until_example_document_job_done("job-1")

    assert job.example_document_id == DOCUMENT_ID
    assert len(mocked.calls) == 2


def test_imports_file_by_creating_job_uploading_and_waiting(mocked, tmp_path):
    path = tmp_path / "newsletter.txt"
    path.write_text(CONTENT)
    mocked.post(
        url("v3/example_documents/import"),
        status=202,
        json=IMPORT_JSON,
        match=json_request(
            {
                "source_file": {
                    "file_name": "newsletter.txt",
                    "content_length": path.stat().st_size,
                },
                "parameters": {"display_name": "Name"},
            }
        ),
    )
    mocked.put(
        UPLOAD_URL, match=storage_request("application/octet-stream", CONTENT)
    )
    reply_with_job(mocked, "completed", example_document_id=DOCUMENT_ID)

    job = make_deepl_client().import_example_document_from_filepath(
        path, display_name="Name"
    )

    assert job.example_document_id == DOCUMENT_ID


def test_imports_file_with_declared_content_type(mocked, tmp_path):
    path = tmp_path / "newsletter.txt"
    path.write_text(CONTENT)
    mocked.post(
        url("v3/example_documents/import"),
        status=202,
        json=IMPORT_JSON,
        match=json_request(
            {
                "source_file": {
                    "file_name": "newsletter.txt",
                    "content_length": path.stat().st_size,
                    "content_type": "text/plain",
                },
            }
        ),
    )
    mocked.put(UPLOAD_URL, match=storage_request("text/plain", CONTENT))
    reply_with_job(mocked, "completed", example_document_id=DOCUMENT_ID)

    make_deepl_client().import_example_document_from_filepath(
        path, content_type="text/plain"
    )


def test_raises_when_imported_file_does_not_exist(mocked, tmp_path):
    with pytest.raises(ValueError, match="file does not exist"):
        make_deepl_client().import_example_document_from_filepath(
            tmp_path / "missing.txt"
        )
    assert len(mocked.calls) == 0


def test_raises_for_unreadable_import_file_before_creating_job(
    mocked, tmp_path
):
    # A directory exists but cannot be opened as a file.
    with pytest.raises(deepl.ExampleDocumentJobException) as exc_info:
        make_deepl_client().import_example_document_from_filepath(tmp_path)

    assert isinstance(exc_info.value.__cause__, OSError)
    assert exc_info.value.job_id is None
    assert exc_info.value.job is None
    assert len(mocked.calls) == 0


def test_raises_for_empty_import_file_before_creating_job(mocked, tmp_path):
    path = tmp_path / "empty.txt"
    path.write_bytes(b"")

    with pytest.raises(deepl.ExampleDocumentJobException) as exc_info:
        make_deepl_client().import_example_document_from_filepath(path)

    assert isinstance(exc_info.value.__cause__, ValueError)
    assert exc_info.value.job_id is None
    assert len(mocked.calls) == 0


def test_raises_with_error_message_when_import_job_fails(mocked, tmp_path):
    path = tmp_path / "newsletter.txt"
    path.write_text(CONTENT)
    mocked.post(url("v3/example_documents/import"), json=IMPORT_JSON)
    mocked.put(UPLOAD_URL)
    reply_with_job(mocked, "failed", error={"message": "unreadable"})

    with pytest.raises(
        deepl.ExampleDocumentJobException,
        match="Error occurred while importing example document: unreadable",
    ) as exc_info:
        make_deepl_client().import_example_document_from_filepath(path)

    assert exc_info.value.job_id == "job-1"
    assert exc_info.value.job.status == "failed"
    assert isinstance(exc_info.value.__cause__, deepl.DeepLException)


def test_wraps_failed_import_upload_with_job_id(mocked, no_retries, tmp_path):
    path = tmp_path / "newsletter.txt"
    path.write_text(CONTENT)
    mocked.post(url("v3/example_documents/import"), json=IMPORT_JSON)
    mocked.put(UPLOAD_URL, status=403, body="expired")

    with pytest.raises(deepl.ExampleDocumentJobException) as exc_info:
        make_deepl_client().import_example_document_from_filepath(path)

    assert exc_info.value.job_id == "job-1"
    assert exc_info.value.job is None
    assert exc_info.value.http_status_code == 403


def test_wraps_failed_job_creation_without_job_id(
    mocked, no_retries, tmp_path
):
    path = tmp_path / "newsletter.txt"
    path.write_text(CONTENT)
    mocked.post(
        url("v3/example_documents/import"),
        status=456,
        json={"message": "Example document limit reached"},
    )

    with pytest.raises(deepl.ExampleDocumentJobException) as exc_info:
        make_deepl_client().import_example_document_from_filepath(path)

    assert exc_info.value.job_id is None
    assert exc_info.value.http_status_code == 456
    assert isinstance(exc_info.value.__cause__, deepl.QuotaExceededException)


def test_raises_with_unknown_error_when_expired_job_has_no_message(
    mocked, tmp_path
):
    path = tmp_path / "newsletter.txt"
    path.write_text(CONTENT)
    mocked.post(url("v3/example_documents/import"), json=IMPORT_JSON)
    mocked.put(UPLOAD_URL)
    reply_with_job(mocked, "expired")

    with pytest.raises(
        deepl.ExampleDocumentJobException, match="unknown error"
    ):
        make_deepl_client().import_example_document_from_filepath(path)


def test_raises_with_timeout_when_waiting_for_import_exceeds_it(
    mocked, tmp_path
):
    path = tmp_path / "newsletter.txt"
    path.write_text(CONTENT)
    mocked.post(url("v3/example_documents/import"), json=IMPORT_JSON)
    mocked.put(UPLOAD_URL)
    reply_with_job(mocked, "processing")

    # A negative timeout is exceeded on the first check without any sleep.
    with pytest.raises(
        deepl.ExampleDocumentJobException,
        match="Manual timeout of -1s.*example document job",
    ) as exc_info:
        make_deepl_client().import_example_document_from_filepath(
            path, timeout_s=-1
        )

    assert exc_info.value.job.status == "processing"


@pytest.mark.parametrize("failure, should_retry", failures_after_sending())
def test_import_is_not_retried_after_possible_processing(
    mocked, failure, should_retry
):
    mocked.post(url("v3/example_documents/import"), **failure)

    with pytest.raises(deepl.DeepLException) as exc_info:
        make_deepl_client().create_example_document_import("a.txt", 10)

    assert len(mocked.calls) == 1
    assert exc_info.value.should_retry is should_retry
