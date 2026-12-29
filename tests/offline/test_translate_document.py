# Copyright 2022 DeepL SE (https://www.deepl.com)
# Use of this source code is governed by an MIT
# license that can be found in the LICENSE file.

import email.parser
import io
import json

import deepl
import pytest

from .client import (
    StreamedBody,
    failures_after_sending,
    make_deepl_client,
    url,
)
from .matchers import json_request, multipart_request

HANDLE = deepl.DocumentHandle("doc-1", "key-1")
KEY_BODY = {"document_key": "key-1"}
BINARY_CONTENT = bytes(range(256)) * 4


def reply_with_handle(mocked, files, data=None):
    mocked.post(
        url("v2/document"),
        json={"document_id": "doc-1", "document_key": "key-1"},
        match=multipart_request(files, data),
    )


def sent_form_fields(mocked):
    """Returns the (name, value) form fields of the document upload, without
    the file."""
    request = next(
        c.request for c in mocked.calls if c.request.url == url("v2/document")
    )
    head = f"Content-Type: {request.headers['Content-Type']}\r\n\r\n"
    message = email.parser.BytesParser().parsebytes(
        head.encode() + request.body
    )
    return [
        (
            part.get_param("name", header="content-disposition"),
            part.get_payload(decode=True).decode("utf-8"),
        )
        for part in message.get_payload()
        if part.get_filename() is None
    ]


def reply_with_any_handle(mocked):
    mocked.post(
        url("v2/document"),
        json={"document_id": "doc-1", "document_key": "key-1"},
    )


def reply_with_status(mocked, status, **fields):
    mocked.post(
        url("v2/document/doc-1"),
        json={"document_id": "doc-1", "status": status, **fields},
        match=json_request(KEY_BODY),
    )


def reply_with_result(mocked, content=b"translated", status=200):
    mocked.post(
        url("v2/document/doc-1/result"),
        body=content,
        status=status,
        match=json_request(KEY_BODY),
    )


def test_sends_file_object_as_multipart(mocked, tmp_path):
    path = tmp_path / "document.txt"
    path.write_text("hello")
    reply_with_handle(
        mocked, {"file": ("document.txt", b"hello")}, {"target_lang": "DE"}
    )

    with open(path, "rb") as input_file:
        make_deepl_client().translate_document_upload(
            input_file, target_lang="de"
        )


@pytest.mark.parametrize("content", [b"hello", "hello"])
def test_sends_string_and_bytes_content_with_filename(mocked, content):
    reply_with_handle(
        mocked, {"file": ("a.txt", content)}, {"target_lang": "DE"}
    )

    make_deepl_client().translate_document_upload(
        content, target_lang="DE", filename="a.txt"
    )


@pytest.mark.parametrize("named_file", [True, False])
def test_sends_given_filename_with_file_object(mocked, tmp_path, named_file):
    if named_file:
        path = tmp_path / "document.txt"
        path.write_bytes(b"hello")
        input_document = open(path, "rb")
    else:
        input_document = io.BytesIO(b"hello")
    reply_with_handle(
        mocked, {"file": ("a.docx", b"hello")}, {"target_lang": "DE"}
    )

    with input_document:
        make_deepl_client().translate_document_upload(
            input_document, target_lang="DE", filename="a.docx"
        )


def test_sends_binary_file_content_unchanged(mocked):
    reply_with_handle(
        mocked, {"file": ("a.docx", BINARY_CONTENT)}, {"target_lang": "DE"}
    )

    make_deepl_client().translate_document_upload(
        BINARY_CONTENT, target_lang="DE", filename="a.docx"
    )


def test_raises_when_uploading_content_without_filename():
    with pytest.raises(ValueError, match="filename is required"):
        make_deepl_client().translate_document_upload(
            b"hello", target_lang="DE"
        )


@pytest.mark.parametrize(
    "body",
    [
        [{"document_id": "doc-1", "document_key": "key-1"}],
        {"document_id": "doc-1"},
        {"document_key": "key-1"},
        {"document_id": "", "document_key": "key-1"},
    ],
)
def test_raises_when_upload_response_lacks_document_handle(mocked, body):
    mocked.post(url("v2/document"), json=body)

    with pytest.raises(deepl.DeepLException, match="document_id"):
        make_deepl_client().translate_document_upload(
            b"hello", target_lang="DE", filename="a.txt"
        )


def test_accepts_source_and_target_lang_positionally_on_upload(mocked):
    reply_with_handle(
        mocked,
        {"file": ("a.txt", b"hello")},
        {"target_lang": "DE", "source_lang": "EN"},
    )

    make_deepl_client().translate_document_upload(
        b"hello", "en", "de", filename="a.txt"
    )


def test_accepts_source_and_target_lang_positionally(mocked):
    reply_with_handle(
        mocked,
        {"file": ("a.txt", b"hello")},
        {"target_lang": "DE", "source_lang": "EN"},
    )
    reply_with_status(mocked, "done")
    reply_with_result(mocked)

    make_deepl_client().translate_document(
        b"hello", io.BytesIO(), "EN", "DE", filename="a.txt"
    )


def test_accepts_source_and_target_lang_positionally_from_filepath(
    mocked, tmp_path
):
    input_path = tmp_path / "input.txt"
    input_path.write_text("hello")
    reply_with_handle(
        mocked,
        {"file": ("input.txt", b"hello")},
        {"target_lang": "DE"},
    )
    reply_with_status(mocked, "done")
    reply_with_result(mocked)

    make_deepl_client().translate_document_from_filepath(
        input_path, tmp_path / "output.txt", None, "DE"
    )


def test_upload_raises_when_target_lang_is_missing():
    with pytest.raises(
        TypeError,
        match=r"^translate_document_upload\(\) missing required argument: "
        r"'target_lang'$",
    ):
        make_deepl_client().translate_document_upload(b"x", filename="a.txt")


@pytest.mark.parametrize(
    "method, call",
    [
        (
            "translate_document",
            lambda t, tmp: t.translate_document(b"x", io.BytesIO(), "EN"),
        ),
        (
            "translate_document_from_filepath",
            lambda t, tmp: t.translate_document_from_filepath(
                tmp / "in.txt", tmp / "out.txt", source_lang="EN"
            ),
        ),
    ],
)
def test_wraps_missing_target_lang_in_document_exception(
    method, call, tmp_path
):
    (tmp_path / "in.txt").write_text("hello")

    with pytest.raises(deepl.DocumentTranslationException) as exc_info:
        call(make_deepl_client(), tmp_path)

    assert exc_info.value.document_handle is None
    assert isinstance(exc_info.value.__cause__, TypeError)
    assert str(exc_info.value) == (
        f"{method}() missing required argument: 'target_lang'"
    )
    assert not (tmp_path / "out.txt").exists()


def test_wraps_upload_argument_error_in_document_exception(no_retries):
    with pytest.raises(deepl.DocumentTranslationException) as exc_info:
        make_deepl_client().translate_document(
            io.BytesIO(b"x"),
            io.BytesIO(),
            target_lang="DE",
            filename="a.txt",
            glossary="g",
            glossary_ids=["h"],
        )

    assert exc_info.value.document_handle is None
    assert isinstance(exc_info.value.__cause__, ValueError)


def test_raises_before_any_request_when_output_file_exists(tmp_path):
    input_path = tmp_path / "input.txt"
    input_path.write_text("hello")
    output_path = tmp_path / "output.txt"
    output_path.write_text("keep me")

    with pytest.raises(
        deepl.DocumentTranslationException, match="already exists"
    ) as exc_info:
        make_deepl_client().translate_document_from_filepath(
            input_path, output_path, target_lang="DE"
        )

    assert exc_info.value.document_handle is None
    assert output_path.read_text() == "keep me"


def test_sends_all_options_as_form_fields(mocked):
    reply_with_handle(
        mocked,
        {"file": ("a.txt", b"hello")},
        {
            "target_lang": "EN-US",
            "source_lang": "DE",
            "formality": "prefer_more",
            "glossary_ids": "g1,g2",
            "style_id": "style-1",
            "style_profile_id": "sp-1",
            "translation_memory_id": "tm-1",
            "translation_memory_threshold": 80,
            "output_format": "pdf",
            "extra": "value",
        },
    )

    make_deepl_client().translate_document_upload(
        b"hello",
        filename="a.txt",
        source_lang="de",
        target_lang="en-us",
        formality=deepl.Formality.PREFER_MORE,
        glossary_ids=["g1", "g2"],
        style_rule="style-1",
        style_profile="sp-1",
        translation_memory="tm-1",
        translation_memory_threshold=80,
        output_format="pdf",
        extra_body_parameters={"extra": "value"},
    )


def test_sends_empty_output_format(mocked):
    reply_with_handle(
        mocked,
        {"file": ("a.txt", b"hello")},
        {"target_lang": "DE", "output_format": ""},
    )

    make_deepl_client().translate_document_upload(
        b"hello", filename="a.txt", target_lang="DE", output_format=""
    )


@pytest.mark.parametrize(
    "profile",
    [
        "sp-1",
        deepl.StyleProfile.from_json(
            {
                "style_profile_id": "sp-1",
                "name": "profile",
                "creation_time": "2026-10-26T16:27:10Z",
                "updated_time": "2026-10-26T16:27:10Z",
            }
        ),
    ],
)
def test_sends_style_profile_id_as_form_field(mocked, profile):
    reply_with_handle(
        mocked,
        {"file": ("a.txt", b"hello")},
        {"target_lang": "DE", "style_profile_id": "sp-1"},
    )

    make_deepl_client().translate_document_upload(
        b"hello", filename="a.txt", target_lang="DE", style_profile=profile
    )


@pytest.mark.parametrize(
    "enable_watermark, expected", [(True, "true"), (False, "false")]
)
def test_sends_enable_watermark_with_output_format(
    mocked, enable_watermark, expected
):
    reply_with_handle(
        mocked,
        {"file": ("a.docx", BINARY_CONTENT)},
        {
            "target_lang": "DE",
            "output_format": "pdf",
            "enable_watermark": expected,
        },
    )

    make_deepl_client().translate_document_upload(
        BINARY_CONTENT,
        filename="a.docx",
        target_lang="DE",
        output_format="pdf",
        enable_watermark=enable_watermark,
    )


def test_omits_enable_watermark_when_unset(mocked):
    reply_with_handle(
        mocked, {"file": ("a.docx", BINARY_CONTENT)}, {"target_lang": "DE"}
    )

    make_deepl_client().translate_document_upload(
        BINARY_CONTENT, filename="a.docx", target_lang="DE"
    )


def test_sends_enable_watermark_when_translating_from_filepath(
    mocked, tmp_path
):
    input_path = tmp_path / "input.docx"
    input_path.write_bytes(BINARY_CONTENT)
    output_path = tmp_path / "output.docx"
    reply_with_handle(
        mocked,
        {"file": ("input.docx", BINARY_CONTENT)},
        {
            "target_lang": "DE",
            "enable_watermark": "true",
        },
    )
    reply_with_status(mocked, "done")
    reply_with_result(mocked)

    make_deepl_client().translate_document_from_filepath(
        input_path, output_path, target_lang="DE", enable_watermark=True
    )


def test_sends_glossary_id_as_form_field(mocked):
    reply_with_handle(
        mocked,
        {"file": ("a.txt", b"hello")},
        {"target_lang": "DE", "source_lang": "EN", "glossary_id": "g1"},
    )

    make_deepl_client().translate_document_upload(
        b"hello",
        filename="a.txt",
        source_lang="EN",
        target_lang="DE",
        glossary="g1",
    )


def test_sends_extra_body_parameters_over_form_fields(mocked):
    reply_with_handle(
        mocked, {"file": ("a.txt", b"hello")}, {"target_lang": "FR"}
    )

    make_deepl_client().translate_document_upload(
        b"hello",
        filename="a.txt",
        target_lang="DE",
        extra_body_parameters={"target_lang": "FR"},
    )


def test_raises_when_uploading_with_invalid_glossary_options():
    with pytest.raises(ValueError, match="source_lang is required"):
        make_deepl_client().translate_document_upload(
            b"hello", filename="a.txt", target_lang="DE", glossary_ids=["g"]
        )


INSTRUCTIONS = ['Address the reader as "Sie", höflich', "Be brief"]


def assert_sends_ids_and_instructions(fields):
    names = [name for name, _ in fields]
    assert names.count("translation_memory_ids") == 1
    assert names.count("custom_instructions") == 1
    values = dict(fields)
    assert values["translation_memory_ids"] == "tm-1,tm-2"
    assert json.loads(values["custom_instructions"]) == INSTRUCTIONS


def test_sends_translation_memory_ids_and_custom_instructions(mocked):
    reply_with_any_handle(mocked)

    make_deepl_client().translate_document_upload(
        b"hello",
        filename="a.txt",
        target_lang="DE",
        translation_memory_ids=[
            "tm-1",
            deepl.TranslationMemoryInfo("tm-2", "tm", "en", ["de"], 0),
        ],
        custom_instructions=INSTRUCTIONS,
    )

    assert_sends_ids_and_instructions(sent_form_fields(mocked))


def test_sends_translation_memory_ids_and_custom_instructions_when_translating_from_filepath(  # noqa: E501
    mocked, tmp_path
):
    input_path = tmp_path / "input.txt"
    input_path.write_text("hello")
    reply_with_any_handle(mocked)
    reply_with_status(mocked, "done")
    reply_with_result(mocked)

    make_deepl_client().translate_document_from_filepath(
        input_path,
        tmp_path / "output.txt",
        target_lang="DE",
        translation_memory_ids=["tm-1", "tm-2"],
        custom_instructions=INSTRUCTIONS,
    )

    assert_sends_ids_and_instructions(sent_form_fields(mocked))


def test_sends_threshold_with_only_translation_memory_ids(mocked):
    reply_with_handle(
        mocked,
        {"file": ("a.txt", b"hello")},
        {
            "target_lang": "DE",
            "translation_memory_ids": "tm-1,tm-2",
            "translation_memory_threshold": 90,
        },
    )

    make_deepl_client().translate_document_upload(
        b"hello",
        filename="a.txt",
        target_lang="DE",
        translation_memory_ids=["tm-1", "tm-2"],
        translation_memory_threshold=90,
    )


def test_omits_empty_translation_memory_ids_and_custom_instructions(mocked):
    reply_with_handle(
        mocked, {"file": ("a.txt", b"hello")}, {"target_lang": "DE"}
    )

    make_deepl_client().translate_document_upload(
        b"hello",
        filename="a.txt",
        target_lang="DE",
        translation_memory_ids=[],
        custom_instructions=[],
    )


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"translation_memory_ids": "tm-1"}, "translation_memory_ids"),
        ({"custom_instructions": "Be brief"}, "custom_instructions"),
        ({"custom_instructions": ["ok", 1]}, "custom_instructions"),
    ],
)
def test_rejects_str_or_non_str_entries_for_list_parameters(kwargs, match):
    with pytest.raises(TypeError, match=match):
        make_deepl_client().translate_document_upload(
            b"hello", filename="a.txt", target_lang="DE", **kwargs
        )


@pytest.mark.parametrize("translation_memory_ids", [None, []])
def test_rejects_threshold_with_empty_translation_memory_ids(
    translation_memory_ids,
):
    with pytest.raises(
        ValueError,
        match="requires translation_memory or a non-empty"
        " translation_memory_ids",
    ):
        make_deepl_client().translate_document_upload(
            b"hello",
            filename="a.txt",
            target_lang="DE",
            translation_memory_ids=translation_memory_ids,
            translation_memory_threshold=90,
        )


@pytest.mark.parametrize(
    "fields, status",
    [
        ({"seconds_remaining": 7}, deepl.DocumentStatus.Status.QUEUED),
        ({"billed_characters": 5}, deepl.DocumentStatus.Status.DONE),
        ({"error_message": "bad file"}, deepl.DocumentStatus.Status.ERROR),
    ],
)
def test_parses_document_status(mocked, fields, status):
    reply_with_status(mocked, status.value, **fields)

    result = make_deepl_client().translate_document_get_status(HANDLE)

    assert result.status == status
    assert result.ok == (status != deepl.DocumentStatus.Status.ERROR)
    assert result.done == (status == deepl.DocumentStatus.Status.DONE)
    assert str(result) == status.value


def test_parses_document_id_from_status_response(mocked):
    mocked.post(
        url("v2/document/doc-1"),
        json={"document_id": "doc-from-api", "status": "queued"},
        match=json_request(KEY_BODY),
    )

    result = make_deepl_client().translate_document_get_status(HANDLE)

    assert result.document_id == "doc-from-api"


@pytest.mark.parametrize("document_id", [None, 5])
def test_falls_back_to_handle_document_id(mocked, document_id):
    mocked.post(
        url("v2/document/doc-1"),
        json={"document_id": document_id, "status": "queued"},
        match=json_request(KEY_BODY),
    )

    result = make_deepl_client().translate_document_get_status(HANDLE)

    assert result.document_id == "doc-1"
    assert result.status == deepl.DocumentStatus.Status.QUEUED


def test_keeps_unknown_document_status_as_string(mocked):
    reply_with_status(mocked, "postprocessing")

    result = make_deepl_client().translate_document_get_status(HANDLE)

    assert result.status == "postprocessing"
    assert str(result) == "postprocessing"
    assert result.ok
    assert not result.done


def test_keeps_polling_while_document_status_is_unknown(mocked, no_sleep):
    reply_with_status(mocked, "postprocessing")
    reply_with_status(mocked, "done")

    status = make_deepl_client().translate_document_wait_until_done(HANDLE)

    assert status.done


def test_url_encodes_document_id_in_status_and_download_paths(mocked):
    handle = deepl.DocumentHandle("doc/1 ?", "key-1")
    mocked.post(
        url("v2/document/doc%2F1%20%3F"),
        json={"document_id": "doc/1 ?", "status": "done"},
        match=json_request(KEY_BODY),
    )
    mocked.post(
        url("v2/document/doc%2F1%20%3F/result"),
        body=b"translated",
        match=json_request(KEY_BODY),
    )
    translator = make_deepl_client()

    translator.translate_document_get_status(handle)
    translator.translate_document_download(handle, io.BytesIO())


def test_raises_when_document_status_is_empty(mocked):
    mocked.post(
        url("v2/document/doc-1"), json={}, match=json_request(KEY_BODY)
    )

    with pytest.raises(
        deepl.DocumentTranslationException, match="empty response"
    ) as exc_info:
        make_deepl_client().translate_document_get_status(HANDLE)

    assert exc_info.value.document_handle is HANDLE


def test_polls_status_until_document_is_done(mocked):
    reply_with_status(mocked, "translating", seconds_remaining=1)
    reply_with_status(mocked, "done", billed_characters=3)

    status = make_deepl_client().translate_document_wait_until_done(HANDLE)

    assert status.done


def test_raises_with_error_message_when_waited_document_fails(mocked):
    reply_with_status(mocked, "error", error_message="bad file")

    with pytest.raises(deepl.DeepLException, match="bad file") as exc_info:
        make_deepl_client().translate_document_wait_until_done(HANDLE)

    assert not isinstance(exc_info.value, deepl.DocumentTranslationException)


def test_raises_when_waiting_exceeds_timeout(mocked):
    reply_with_status(mocked, "translating")

    # A negative timeout is exceeded on the first check without any sleep.
    with pytest.raises(deepl.DeepLException, match="Manual timeout of -1s"):
        make_deepl_client().translate_document_wait_until_done(
            HANDLE, timeout_s=-1
        )


def test_raises_when_document_is_done_after_timeout(mocked, monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(deepl.deepl_client.time, "time", lambda: now[0])

    def reply_late(request):
        now[0] += 2
        return 200, {}, json.dumps({"document_id": "doc-1", "status": "done"})

    mocked.add_callback("POST", url("v2/document/doc-1"), callback=reply_late)
    client = make_deepl_client()

    with pytest.raises(deepl.DeepLException, match="Manual timeout of 1s"):
        client.translate_document_wait_until_done(HANDLE, timeout_s=1)

    assert client.translate_document_wait_until_done(HANDLE, timeout_s=3).done


def test_translates_document_through_upload_status_and_download(mocked):
    reply_with_handle(
        mocked,
        {"file": ("a.txt", b"hello")},
        {"target_lang": "DE"},
    )
    reply_with_status(mocked, "done", billed_characters=5)
    reply_with_result(mocked, b"translated")
    output = io.BytesIO()

    make_deepl_client().translate_document(
        b"hello",
        output,
        target_lang="DE",
        filename="a.txt",
    )

    assert output.getvalue() == b"translated"


def test_raises_with_handle_when_document_translation_fails(mocked):
    reply_with_handle(
        mocked,
        {"file": ("a.txt", b"hello")},
        {"target_lang": "DE"},
    )
    reply_with_status(mocked, "error", error_message="bad file")

    with pytest.raises(
        deepl.DocumentTranslationException, match="bad file"
    ) as exc_info:
        make_deepl_client().translate_document(
            b"hello",
            io.BytesIO(),
            target_lang="DE",
            filename="a.txt",
        )

    assert exc_info.value.document_handle.document_id == "doc-1"


@pytest.mark.parametrize("from_filepath", [False, True])
def test_wraps_upload_failure_without_handle(mocked, tmp_path, from_filepath):
    mocked.post(url("v2/document"), status=456, json={"message": "limit"})
    translator = make_deepl_client()

    with pytest.raises(deepl.DocumentTranslationException) as exc_info:
        if from_filepath:
            input_path = tmp_path / "a.txt"
            input_path.write_text("hello")
            translator.translate_document_from_filepath(
                input_path, tmp_path / "out.txt", target_lang="DE"
            )
        else:
            translator.translate_document(
                b"hello", io.BytesIO(), target_lang="DE", filename="a.txt"
            )

    assert exc_info.value.document_handle is None
    assert exc_info.value.http_status_code == 456
    assert isinstance(exc_info.value.__cause__, deepl.QuotaExceededException)


def test_raises_with_handle_when_document_status_fails(mocked):
    reply_with_handle(
        mocked,
        {"file": ("a.txt", b"hello")},
        {"target_lang": "DE"},
    )
    mocked.post(
        url("v2/document/doc-1"),
        status=456,
        json={"message": "limit"},
        match=json_request(KEY_BODY),
    )

    with pytest.raises(deepl.DocumentTranslationException) as exc_info:
        make_deepl_client().translate_document(
            b"hello",
            io.BytesIO(),
            target_lang="DE",
            filename="a.txt",
        )

    assert "Quota for this billing period has been exceeded" in str(
        exc_info.value
    )
    assert exc_info.value.document_handle.document_key == "key-1"


def test_raises_when_downloading_document_that_is_not_ready(
    mocked, no_retries
):
    reply_with_result(mocked, b"", status=503)

    with pytest.raises(deepl.DocumentNotReadyException) as exc_info:
        make_deepl_client().translate_document_download(HANDLE, io.BytesIO())

    assert exc_info.value.should_retry
    assert exc_info.value.http_status_code == 503


def test_requires_output_file_when_downloading_document():
    with pytest.raises(TypeError, match="output_file"):
        make_deepl_client().translate_document_download(HANDLE)


def test_writes_download_into_file_object_in_chunks(mocked):
    reply_with_result(mocked, BINARY_CONTENT)
    output = io.BytesIO()

    result = make_deepl_client().translate_document_download(
        HANDLE, output, chunk_size=64
    )

    assert result is None
    assert output.getvalue() == BINARY_CONTENT


def test_streams_download_without_reading_the_whole_document(mocked):
    body = StreamedBody(BINARY_CONTENT)
    reply_with_result(mocked, body)
    output = io.BytesIO()

    make_deepl_client().translate_document_download(
        HANDLE, output, chunk_size=4
    )

    assert output.getvalue() == BINARY_CONTENT
    assert all(size == 4 for size in body.read_sizes)


@pytest.mark.parametrize("fail_after", [0, 4])
def test_raises_connection_exception_when_download_connection_breaks(
    mocked, fail_after
):
    reply_with_result(mocked, StreamedBody(BINARY_CONTENT, fail_after))

    with pytest.raises(
        deepl.ConnectionException, match="reset by peer"
    ) as exc_info:
        make_deepl_client().translate_document_download(
            HANDLE, io.BytesIO(), chunk_size=4
        )

    assert exc_info.value.should_retry is True


def test_retries_upload_when_rate_limited(mocked):
    mocked.post(url("v2/document"), status=429)
    reply_with_handle(
        mocked, {"file": ("a.txt", b"hello")}, {"target_lang": "DE"}
    )

    make_deepl_client().translate_document_upload(
        b"hello", filename="a.txt", target_lang="DE"
    )


def test_translates_document_between_file_paths(mocked, tmp_path):
    input_path = tmp_path / "input.txt"
    input_path.write_text("hello")
    output_path = tmp_path / "output.txt"
    reply_with_handle(
        mocked,
        {"file": ("input.txt", b"hello")},
        {"target_lang": "DE", "source_lang": "EN"},
    )
    reply_with_status(mocked, "done", billed_characters=5)
    reply_with_result(mocked, b"translated")

    make_deepl_client().translate_document_from_filepath(
        input_path, output_path, source_lang="EN", target_lang="DE"
    )

    assert output_path.read_bytes() == b"translated"


def test_sends_output_format_from_different_output_extension(mocked, tmp_path):
    input_path = tmp_path / "input.docx"
    input_path.write_bytes(BINARY_CONTENT)
    output_path = tmp_path / "output.PDF"
    reply_with_handle(
        mocked,
        {"file": ("input.docx", BINARY_CONTENT)},
        {"target_lang": "DE", "output_format": "pdf"},
    )
    reply_with_status(mocked, "done")
    reply_with_result(mocked, b"%PDF")

    make_deepl_client().translate_document_from_filepath(
        input_path, output_path, target_lang="DE"
    )


def test_sends_no_output_format_for_output_path_without_extension(
    mocked, tmp_path
):
    input_path = tmp_path / "input.docx"
    input_path.write_bytes(BINARY_CONTENT)
    output_path = tmp_path / "output"
    reply_with_handle(
        mocked,
        {"file": ("input.docx", BINARY_CONTENT)},
        {"target_lang": "DE"},
    )
    reply_with_status(mocked, "done")
    reply_with_result(mocked, BINARY_CONTENT)

    make_deepl_client().translate_document_from_filepath(
        input_path, output_path, target_lang="DE"
    )


def test_removes_output_file_when_document_translation_fails(mocked, tmp_path):
    input_path = tmp_path / "input.txt"
    input_path.write_text("hello")
    output_path = tmp_path / "output.txt"
    reply_with_handle(
        mocked,
        {"file": ("input.txt", b"hello")},
        {"target_lang": "DE"},
    )
    reply_with_status(mocked, "error", error_message="bad file")

    with pytest.raises(deepl.DocumentTranslationException):
        make_deepl_client().translate_document_from_filepath(
            input_path, output_path, target_lang="DE"
        )

    assert not output_path.exists()


def test_sends_glossary_style_and_memory_when_translating_from_filepath(
    mocked, tmp_path
):
    input_path = tmp_path / "input.txt"
    input_path.write_text("hello")
    output_path = tmp_path / "output.txt"
    reply_with_handle(
        mocked,
        {"file": ("input.txt", b"hello")},
        {
            "target_lang": "DE",
            "source_lang": "EN",
            "formality": "less",
            "glossary_ids": "g1,g2",
            "style_id": "style-1",
            "translation_memory_id": "tm-1",
            "extra": "1",
        },
    )
    reply_with_status(mocked, "done")
    reply_with_result(mocked)

    make_deepl_client().translate_document_from_filepath(
        input_path,
        output_path,
        source_lang="EN",
        target_lang="DE",
        formality="less",
        glossary_ids=["g1", "g2"],
        style_rule="style-1",
        translation_memory="tm-1",
        extra_body_parameters={"extra": "1"},
    )


@pytest.mark.parametrize(
    "status, body, error, message",
    [
        (400, {"message": "bad key"}, deepl.DeepLException, "bad key"),
        (404, {"message": "gone"}, deepl.NotFoundException, "gone"),
        (456, {"message": "limit"}, deepl.QuotaExceededException, "limit"),
        (409, {"message": "conflict"}, deepl.DeepLException, "conflict"),
        (300, {"message": "choices"}, deepl.DeepLException, "choices"),
    ],
)
def test_raises_with_api_message_when_document_download_fails(
    mocked, status, body, error, message
):
    mocked.post(
        url("v2/document/doc-1/result"),
        status=status,
        json=body,
        match=json_request(KEY_BODY),
    )

    with pytest.raises(error, match=message) as exc_info:
        make_deepl_client().translate_document_download(HANDLE, io.BytesIO())

    assert exc_info.value.http_status_code == status


def test_copies_status_code_and_retry_flag_into_document_exception(
    mocked, no_retries
):
    reply_with_handle(
        mocked, {"file": ("a.txt", b"hello")}, {"target_lang": "DE"}
    )
    mocked.post(url("v2/document/doc-1"), status=500, body="")

    with pytest.raises(deepl.DocumentTranslationException) as exc_info:
        make_deepl_client().translate_document(
            b"hello", io.BytesIO(), target_lang="DE", filename="a.txt"
        )

    assert exc_info.value.http_status_code == 500
    assert exc_info.value.should_retry


def test_raises_value_error_before_any_request_when_input_file_is_missing(
    mocked, tmp_path
):
    with pytest.raises(ValueError, match="file does not exist"):
        make_deepl_client().translate_document_from_filepath(
            tmp_path / "missing.txt", tmp_path / "out.txt", target_lang="DE"
        )

    assert len(mocked.calls) == 0
    assert not (tmp_path / "out.txt").exists()


@pytest.mark.parametrize("bad", ["input", "output"])
def test_wraps_os_error_when_file_cannot_be_opened(tmp_path, bad):
    input_path = tmp_path / "input.txt"
    input_path.write_text("hello")
    output_path = tmp_path / "output.txt"
    directory = tmp_path / "dir.txt"
    directory.mkdir()
    if bad == "input":
        input_path = directory
    else:
        output_path = tmp_path / "missing" / "output.txt"

    with pytest.raises(deepl.DocumentTranslationException) as exc_info:
        make_deepl_client().translate_document_from_filepath(
            input_path, output_path, target_lang="DE"
        )

    assert exc_info.value.document_handle is None
    assert isinstance(exc_info.value.__cause__, OSError)


def test_cuts_last_status_poll_sleep_to_timeout(mocked, monkeypatch):
    clock = [1000.0]
    sleeps = []

    def sleep(secs):
        sleeps.append(secs)
        clock[0] += secs

    monkeypatch.setattr(deepl.deepl_client.time, "time", lambda: clock[0])
    monkeypatch.setattr(deepl.deepl_client.time, "sleep", sleep)
    reply_with_status(mocked, "translating")
    reply_with_status(mocked, "translating")
    reply_with_status(mocked, "translating")

    with pytest.raises(deepl.DeepLException, match="Manual timeout of 7s"):
        make_deepl_client().translate_document_wait_until_done(
            HANDLE, timeout_s=7
        )

    assert sleeps == [5.0, 2.0]


@pytest.mark.parametrize("failure, should_retry", failures_after_sending())
def test_upload_is_not_retried_after_possible_processing(
    mocked, failure, should_retry
):
    mocked.post(url("v2/document"), **failure)

    with pytest.raises(deepl.DeepLException) as exc_info:
        make_deepl_client().translate_document_upload(
            b"hello", filename="a.txt", target_lang="DE"
        )

    assert len(mocked.calls) == 1
    assert exc_info.value.should_retry is should_retry


def test_failed_upload_is_not_marked_retryable_in_document_exception(mocked):
    mocked.post(url("v2/document"), status=500, body="")

    with pytest.raises(deepl.DocumentTranslationException) as exc_info:
        make_deepl_client().translate_document(
            b"hello", io.BytesIO(), target_lang="DE", filename="a.txt"
        )

    assert exc_info.value.http_status_code == 500
    assert exc_info.value.should_retry is False


@pytest.mark.parametrize(
    "source_lang, target_lang, match",
    [("", "DE", "source_lang"), (None, "", "target_lang")],
)
def test_upload_raises_for_empty_language_code(
    no_retries, source_lang, target_lang, match
):
    with pytest.raises(ValueError, match=f"{match} must not be empty"):
        make_deepl_client().translate_document_upload(
            io.BytesIO(b"x"),
            filename="a.txt",
            source_lang=source_lang,
            target_lang=target_lang,
        )
