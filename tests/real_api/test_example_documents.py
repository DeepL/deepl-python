# Copyright 2026 DeepL SE (https://www.deepl.com)
# Use of this source code is governed by an MIT
# license that can be found in the LICENSE file.

from .client import make_deepl_client
from .helpers import (
    JOB_TIMEOUT_S,
    delete_stale_example_documents,
    get_unique_name,
    retry_while_quota_exceeded,
)


def test_sends_example_document_requests_from_import_to_delete(tmp_path):
    client = make_deepl_client()
    name = get_unique_name("example-document")
    path = tmp_path / "newsletter.txt"
    path.write_text(
        "Liebe Mitglieder,\n\nwir freuen uns, euch zum Sommerfest "
        "einzuladen. Bitte meldet euch bis Freitag an.\n",
        encoding="utf-8",
    )
    example_document_id = None

    try:
        job = retry_while_quota_exceeded(
            lambda: client.import_example_document_from_filepath(
                path, display_name=name, timeout_s=JOB_TIMEOUT_S
            ),
            lambda: delete_stale_example_documents(client),
        )
        example_document_id = job.example_document_id
        assert job.done
        assert example_document_id

        fetched = client.get_example_document(example_document_id)
        assert fetched.example_document_id == example_document_id
        assert fetched.name == name

        assert _is_listed(client, example_document_id)
    finally:
        if example_document_id is not None:
            client.delete_example_document(example_document_id)


def _is_listed(client, example_document_id):
    for page in range(20):
        documents = client.list_example_documents(page=page, page_size=100)
        if example_document_id in [
            document.example_document_id for document in documents
        ]:
            return True
        if not documents:
            return False
    return False
