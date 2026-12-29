# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Fixed
- `translate_document_wait_until_done()` raises `DeepLException` when the
  document is reported as done only after `timeout_s` has passed. It returned
  the status before.

## [2.2.1] - 2026-12-28
### Security
- On Python 3.10 and later, `requests` 2.33.0 or later is now required, which
  fixes CVE-2026-25645. On Python 3.9 the minimum stays at 2.32.5, because no
  `requests` release with the fix supports Python 3.9.

## [2.2.0] - 2026-12-23
### Added
- `translate_document()`, `translate_document_from_filepath()` and
  `translate_document_upload()` accept `translation_memory_ids`, a list of
  translation memory IDs or `TranslationMemoryInfo` objects sent as one
  comma-separated `translation_memory_ids` field, and `custom_instructions`,
  a list of strings sent as one `custom_instructions` field holding a JSON
  array. Empty lists are not sent. `translation_memory_threshold` can be used
  with a non-empty `translation_memory_ids` instead of `translation_memory`.

## [2.1.0] - 2026-12-11
### Added
- `translate_text()` accepts `show_translation_memory_matches`, sent as the
  `show_translation_memory_matches` request option.
  `TextResultCustomizations.translation_memory_matches` holds the returned
  list of `TranslationMemoryMatch` (`translation_memory_id`, `segment_id`,
  `match_score`, `text_ranges` as `TextRange` with `start` and `end`).
- `translate_text()` accepts `customizations`, a `TranslationCustomizations`
  object with `glossary_ids`, `style_rule`, `custom_instructions`,
  `translation_memories` (`TranslationMemoryCustomization`),
  `example_document_ids` and `on_no_match` (`OnNoMatch`), sent as the
  `customizations` request object. Combining it with `glossary`,
  `glossary_ids`, `style_rule`, `style_profile`, `translation_memory`,
  `translation_memory_threshold` or `custom_instructions` raises
  `CustomizationsConflictException` (a `ValueError`) before any request.
- `TextResult.customizations` (`TextResultCustomizations`) holds the
  per-text `customizations` response object: `glossary_ids`,
  `skipped_translation_memories` (`SkippedTranslationMemory`) and
  `translation_memory_search_capped`. It is `None` when the response does not
  contain it.
- Example documents: `DeepLClient.list_example_documents()`,
  `get_example_document()`, `delete_example_document()`,
  `create_example_document_import()`, `upload_example_document_file()`,
  `import_example_document_from_filepath()`, `get_example_document_job()` and
  `wait_until_example_document_job_done()`, with the types
  `ExampleDocumentInfo`, `ExampleDocumentImport`, `ExampleDocumentJob`,
  `ExampleDocumentJobResult` and `ExampleDocumentJobStatus`, and
  `ExampleDocumentJobException`.
- `TranslationCustomizations.example_document_ids` accepts
  `ExampleDocumentInfo` objects as well as IDs.
- `DeepLAdminClient.get_language_pair_usage_analytics()` retrieves usage
  statistics per source and target language pair, optionally grouped by API key
  (`LanguagePairUsageGroupBy`) and aggregated by day, with the types
  `LanguagePairUsageReport` and `LanguagePairUsage`.

### Deprecated
- The `translate_text()` options `glossary`, `glossary_ids`, `style_rule`,
  `translation_memory`, `translation_memory_threshold` and
  `custom_instructions` are deprecated, use `customizations` instead. They
  keep working and emit a `DeprecationWarning`; they will be removed in the
  next major version. `translate_document()` and its options are unchanged.

## [2.0.1] - 2026-12-07
### Fixed
- The package metadata and the README link to the DeepL GitHub organization,
  `github.com/DeepL`, instead of the former `github.com/DeepLcom`.

## [2.0.0] - 2026-11-24
### Changed
- Added the migration guide [Upgrading to 2.0.0](upgrading_to_v2.md), which
  lists the breaking changes since 1.33.0 with before and after examples.
- **Breaking:** `Usage.Detail` is constructed as `Usage.Detail(count, limit)`; the former
  `(json, prefix)` constructor is removed.
- The library is tested with Python 3.9 to 3.15. Python 3.9 remains the
  minimum supported version.
- **Breaking:** `translate_document_download()` and `download_translation_memory_export()`
  require `output_file` and return `None`. They no longer return the
  streaming `requests.Response`; pass a file-like object opened in binary mode
  to receive the downloaded file.
- **Breaking:** The `dictionaries` argument of `create_multilingual_glossary()`, the
  `dictionary` argument of `update_multilingual_glossary_dictionary()` and
  `replace_multilingual_glossary_dictionary()`, the `csv` argument of the
  `*_from_csv()` multilingual glossary functions, the `glossary` argument of
  `get_multilingual_glossary()` and the `content` argument of
  `upload_translation_memory_file()` are required in their type annotations;
  they are no longer `Optional`. Pass a value instead of `None`.
- **Breaking:** The `max_retries` and `timeout_s` options of `DeepLClient` and
  `DeepLAdminClient` default to `5` and `10.0` for each client instead of
  `None`. Clients no longer read any module-level setting; pass the options
  to every client that needs other values.
- **Breaking:** `DeepLClient` no longer extends `Translator`; it extends no public class.
  All functions of `Translator` are now defined on `DeepLClient` with the same
  arguments and behaviour. Code that checks `isinstance(client,
  deepl.Translator)` or annotates clients as `Translator` must use
  `DeepLClient`.
- **Breaking:** `StyleRuleInfo.configured_rules` returns the configured rules as the API
  sends them: a `dict` mapping category names to dicts of rule names and
  values, the same shape `create_style_rule()` and
  `update_style_rule_configured_rules()` take. Categories the library does
  not know are kept, and an empty `{}` from the API is returned as `{}`
  instead of `None`; `None` still means the response omitted the field.
  Replace attribute access such as `rule.configured_rules.numbers` with
  `rule.configured_rules.get("numbers", {})`.
- **Breaking:** `translate_document()` and `translate_document_from_filepath()` raise
  `DocumentTranslationException` with `document_handle` `None` when the upload
  fails, copying `http_status_code` and `should_retry`; the original
  exception (for example `QuotaExceededException`) is its `__cause__`.
  Catch `DocumentTranslationException` instead of the upload exception.
- **Breaking:** `translate_document_from_filepath()` raises `ValueError` instead of
  `FileNotFoundError` if the input file does not exist, and
  `DocumentTranslationException` with `document_handle` `None` instead of the
  `OSError` of `open()` if the input or output file cannot be opened.
  Catch `ValueError` and `DocumentTranslationException` instead.
- **Breaking:** `translate_document_wait_until_done()` raises `DeepLException` with the
  API's error message when the translation fails, instead of returning the
  `DocumentStatus` with `ok` `False`. Catch `DeepLException` instead of
  checking `status.ok`.
- **Breaking:** `wait_until_translation_memory_job_done()` raises `DeepLException` with the
  API's error message when the job fails or expires, instead of returning
  the job with `ok` `False`. Catch `DeepLException` instead of checking
  `job.ok`.
- **Breaking:** `TranslationMemoryJob.done` and `TranslationMemoryJobResult.done` are
  `True` only for a completed job, as `DocumentStatus.done`; a failed or
  expired job is no longer done. Use `ok` to detect failure.
- **Breaking:** `import_translation_memory_from_filepath()` and
  `export_translation_memory_to_filepath()` no longer raise `OSError`,
  `FileNotFoundError`, `IsADirectoryError` or `PermissionError`; see the
  `TranslationMemoryJobException` entry below.
- **Breaking:** `TranslationMemoryJob.creation_time` and `updated_time` are typed
  `datetime.datetime`, no longer `Optional`; they are required constructor
  arguments, placed after `results`. A job response without them raises
  `DeepLException`. Code that constructs a `TranslationMemoryJob` must pass
  both.
- **Breaking:** `StyleRuleInfo.custom_instructions` is typed
  `Optional[List[CustomInstruction]]` and returns `None` when the response
  omits the field (for example `get_all_style_rules()` without
  `detailed=True`), instead of `[]`. An empty list from the API is returned
  as `[]`. Check for `None` before iterating.
- **Breaking:** `Usage.character` and `Usage.api_key_character` return `None` when the
  response does not contain both the count and the limit of that usage type,
  instead of a `Usage.Detail` whose missing `count` or `limit` is `None`.
  `Usage.Detail.count` and `limit` are typed `int`. Replace
  `usage.character.valid` with `usage.character is not None`.
- **Breaking:** `delete_multilingual_glossary_dictionary()` takes
  `(glossary, source_lang, target_lang)`; the `dictionary` argument is
  keyword-only. Replace `delete_multilingual_glossary_dictionary(glossary,
  dictionary)` with `delete_multilingual_glossary_dictionary(glossary,
  dictionary=dictionary)` or pass the language pair.
- **Breaking:** `MultilingualGlossaryDictionaryEntries.entries` read from the API (by
  `get_multilingual_glossary_dictionary_entries()`) is a `dict` of source to
  target terms, as its type annotation says, instead of the TSV string the
  API returns. Remove calls of `convert_tsv_to_dict()` on it.
- **Breaking:** `update_multilingual_glossary_dictionary()` and
  `replace_multilingual_glossary_dictionary()` no longer check `dictionary`
  for `None`. `None` raises Python's own `AttributeError`, still before any
  request, instead of `TypeError: ... missing required argument:
  dictionary`. Pass a dictionary, not `None`.
- **Breaking:** a connection that breaks off while a streamed response body
  is read (`translate_document_download()`,
  `download_translation_memory_export()` and the error body of a streamed
  request) raises `ConnectionException` with `should_retry` `True` instead of
  `False`. The download is still not retried automatically, because part of
  the file may already be written to `output_file`. If you retry, truncate or
  reopen `output_file` first.
- **Breaking:** functions that create a resource are only retried when the
  request was not sent: after HTTP 429 or a network failure while connecting,
  before any request byte is written, such as a DNS resolution failure, a
  refused connection, a connect timeout, or a reset or timeout in the TLS or
  proxy handshake. They are no longer retried after HTTP 5xx, a read timeout, a
  reset connection or a response body cut off mid-read, which could create the
  resource twice. This applies to `create_glossary()`,
  `create_glossary_from_csv()`, `create_multilingual_glossary()`,
  `create_multilingual_glossary_from_csv()`, `create_spoken_terms()`,
  `create_style_rule()`, `create_style_rule_custom_instruction()`,
  `create_style_profile()`, `create_translation_memory_import()`,
  `create_translation_memory_export()`, the document upload of
  `translate_document_upload()`, `translate_document()` and
  `translate_document_from_filepath()`, and the job creation of
  `import_translation_memory_from_filepath()` and
  `export_translation_memory_to_filepath()`. The error raised after the first
  failure is described in the next entry. If you retry yourself, check for a
  duplicate resource first.
- **Breaking:** the exception raised by a function that creates a resource (the
  functions listed above and `DeepLAdminClient.create_developer_key()`) has
  `should_retry` `True` only after HTTP 429, a network failure while connecting
  (see the previous entry) or a response body cut off mid-read. After HTTP 5xx,
  a read timeout, a reset connection or a broken pipe it is `False` instead of
  `True`, because repeating the request could create a duplicate.
  `DocumentTranslationException` from a failed document upload copies this
  value. If you retry yourself, check for a duplicate resource first.
- **Breaking:** a failure to connect to the proxy (a DNS resolution failure, a
  refused connection or a connect timeout) is retried and raises
  `ConnectionException` with `should_retry` `True`, like the same failure
  without a proxy. Before, every proxy failure raised `ConnectionException`
  with `should_retry` `False` at once. An error answer from the proxy (a status
  other than 2xx in reply to `CONNECT`, such as 407) and a TLS failure with an
  `https://` proxy are still not retried.
  `DeepLAdminClient.create_developer_key()` is now also retried after a failure
  to connect to the proxy and after a reset or timeout in the proxy tunnel or
  the TLS handshake, before the request is written; the other functions that
  create a resource retry them from this release on. Pass `max_retries=0` to
  fail at once.
- **Breaking:** `translate_text()`, `rephrase_text()` and `correct_text()`
  raise `ValueError` if a list of texts contains an empty string, before any
  request is sent. Before, only a single empty string was rejected. Remove
  empty strings from the list before the call.
- **Breaking:** `translate_text()`, `rephrase_text()` and `correct_text()` no
  longer check the type of `text`. A value that is neither a string nor
  iterable raises Python's own `TypeError` from `list()` (for example "'int'
  object is not iterable"), still before any request, instead of
  `TypeError: text parameter must be a string or an iterable of strings`. Pass
  a string or a list of strings, and do not match the error message.
- **Breaking:** `translate_text()`, `translate_document_upload()` and the
  document functions that call it raise `ValueError` if `target_lang` or a
  given `source_lang` is an empty string, before any request is sent. Pass a
  language code, or `None` as `source_lang` to detect the language.
- **Breaking:** `translate_text()`, `translate_document_upload()` and the
  document functions that call it raise `ValueError` if `glossary`, an entry
  of `glossary_ids`, `style_rule`, `style_profile` or `translation_memory` is
  an empty string or an object with an empty ID, before any request is sent.
  Before, the empty ID was sent to the API. Pass `None` to use no glossary,
  style rule, style profile or translation memory.
- **Breaking:** the multilingual glossary functions
  (`create_multilingual_glossary()`, `update_multilingual_glossary()`, the
  dictionary update, replace, get-entries and delete functions and their
  `*_from_csv()` variants), the spoken terms functions
  (`create_spoken_terms()`, `update_spoken_terms()`,
  `replace_spoken_terms_list()`, `get_spoken_terms_entries()`,
  `delete_spoken_terms_list()`) and the custom instruction functions of style
  rules (`create_style_rule()`, `create_style_rule_custom_instruction()`,
  `update_style_rule_custom_instruction()`) raise `ValueError` before any
  request if a required language of the multilingual glossary or spoken terms
  functions is empty, or a custom instruction's `source_language` is an empty
  string. Before, the empty value was sent. Pass a language code, or `None` to
  leave `source_language` unset.
- **Breaking:** `rephrase_text()` and `correct_text()` raise `ValueError` if
  `target_lang` is an empty string, before any request is sent, instead of
  leaving it out of the request. To keep the input language, pass `None` or
  omit `target_lang`.
- **Breaking:** `translate_document()` and `translate_document_from_filepath()`
  raise `DocumentTranslationException` with `document_handle` `None` for
  invalid arguments, including a missing `target_lang`, with the `ValueError`
  or `TypeError` as its `__cause__`, instead of raising it unwrapped. A missing
  input file of `translate_document_from_filepath()` raises `ValueError`
  unwrapped, not `DocumentTranslationException`. Catch
  `DocumentTranslationException` and read the error from its `__cause__`.
- **Breaking:** `translate_document_from_filepath()` raises
  `DocumentTranslationException` with `document_handle` `None` before any
  request if `output_path` already exists, instead of overwriting the file.
  Delete the file first to replace it.
- **Breaking:** `translate_document_upload()` and `translate_document()` send
  the given `filename` as the upload's file name for a file object too.
  Before, `filename` was used only for `str` or `bytes` content, and a file
  object was sent under its own name, or as `file` if it had none. The API
  detects the input format from the file name's extension. Without
  `filename`, a file object is still sent under its own name. Omit `filename`
  to keep the file object's name.
- **Breaking:** `import_translation_memory_from_filepath()` and
  `export_translation_memory_to_filepath()` raise the new
  `TranslationMemoryJobException` (a `DeepLException` subclass) for every
  failure except a missing input file, which still raises `ValueError`. The
  underlying exception (for example `QuotaExceededException`, or the
  `DeepLException` of a failed job) is its `__cause__`; it copies
  `http_status_code` and `should_retry`, and carries `job_id` once the job was
  created and `job`, the last job status retrieved. Catch
  `TranslationMemoryJobException` (or `DeepLException`) instead of the
  underlying exception.
- **Breaking:** `export_translation_memory_to_filepath()` raises
  `TranslationMemoryJobException` before creating the export job if
  `output_path` already exists, instead of overwriting the file. Delete the
  file first to replace it.
- **Breaking:** `download_translation_memory_export()` raises
  `DeepLException` instead of `ValueError` if the job has no download URL.
  Catch `DeepLException` instead of `ValueError`.
- **Breaking:** `create_multilingual_glossary()` raises `ValueError` if
  `dictionaries` is empty, before any request is sent. Pass at least one
  dictionary.
- **Breaking:** `get_spoken_terms()`, `update_spoken_terms()`,
  `delete_spoken_terms()`, `get_spoken_terms_entries()`,
  `replace_spoken_terms_list()` and `delete_spoken_terms_list()` raise
  `ValueError` if `spoken_terms` is an empty ID or a `SpokenTerms` without an
  ID, before any request is sent. Pass the ID of the spoken terms list or a
  `SpokenTerms` read from the API.
- **Breaking:** `CustomInstruction.id` is typed `str`, no longer
  `Optional[str]`, and is a required keyword-only constructor argument. A
  custom instruction response without `id` raises `DeepLException`.
  `CustomInstruction` is only returned by the API, which always sets `id`;
  code that builds `CustomInstruction` objects must pass `id=`.
- **Breaking:** The `DeepLClient` and `DeepLAdminClient` constructors raise `ValueError` if
  a `proxy` URL has no host or a scheme other than `http`, `https`, `socks4`,
  `socks4a`, `socks5` or `socks5h`, instead of failing on the first request.
  A proxy URL without a scheme is still used as an `http://` URL.
  Catch `ValueError` from the constructor, or pass a valid proxy URL.
- **Breaking:** the `DeepLClient` and `DeepLAdminClient` constructors no
  longer check the type of `proxy`. A value that is neither a string nor a
  dictionary raises Python's own error (`AttributeError` for a list) instead
  of `ValueError`. Pass the proxy as a string or a dictionary.
- **Breaking:** The `DeepLClient` and `DeepLAdminClient` constructors raise `ValueError` if
  `server_url` is not an absolute `http` or `https` URL with a host, instead
  of failing on the first request with `DeepLException`. Catch `ValueError`
  from the constructor, or pass a valid server URL.
- **Breaking:** `update_multilingual_glossary_dictionary_from_csv()` and
  `replace_multilingual_glossary_dictionary_from_csv()` raise `ValueError` if
  the CSV content is empty, before any request is sent, as the variants
  taking a dictionary do. Before, an empty dictionary was sent. Pass CSV
  content with at least one entry.
- **Breaking:** `create_glossary_from_csv()` and the multilingual glossary
  `*_from_csv()` functions no longer check the type of what a file-like
  `csv_data` / `csv` returns from `read()`. `create_glossary_from_csv()` sends
  it as the entries, and the multilingual functions pass it to the CSV
  parser, which raises Python's own `TypeError` for a non-iterable. Before, a
  result that was neither `str` nor `bytes` raised
  `ValueError: Entries of the glossary are invalid`. Make `read()` return
  `str` or `bytes`.
- **Breaking:** `DeepLClient.rephrase_text()` sends `writing_style` and
  `tone` whenever they are not `None`, an empty string included, as every
  other option; an empty string was silently dropped before. Migration: pass
  `None` to leave them unset.
- **Breaking:** `send_platform_info=None` sends the platform information in
  the User-Agent, as when the option is omitted; it sent only the library
  version before. Migration: pass `False` to opt out.
- **Breaking:** `DeepLClient.translate_document_upload()` and
  `translate_document()` send `output_format` whenever it is not `None`, an
  empty string included, as every other option; an empty string was silently
  dropped before. Migration: pass `None` to leave it unset.

### Removed
- **Breaking:** Removed `Usage.any_limit_reached`; use `Usage.any_character_limit_reached`,
  which is `True` if `character` or `api_key_character` has reached its limit.
  Like before, the speech minutes are not considered.
- **Breaking:** Removed `Usage.document` and `Usage.team_document`; the API no longer
  returns document usage. `document_*` and `team_document_*` fields in a usage
  response are ignored. Remove code that reads them.
- **Breaking:** Removed `Usage.Detail.valid`. Absent usage types are now `None`; check
  `detail is not None` instead.
- **Breaking:** Removed the `ConfiguredRules` class of `deepl.api_data`.
  `StyleRuleInfo.configured_rules` now returns a plain `dict`; code that
  imported or constructed `ConfiguredRules` must use a `dict` instead.
- **Breaking:** Removed the deprecated `Translator` class; use `DeepLClient`, which
  supports all of its functions with the same constructor arguments. Replace
  `deepl.Translator(...)` with `deepl.DeepLClient(...)`.
- **Breaking:** Removed the module `deepl.translator`. Import the classes it provided from
  `deepl` instead: the exceptions (`AuthorizationException`,
  `DocumentNotReadyException`, `QuotaExceededException`,
  `TooManyRequestsException`, ...) from `deepl` or
  `deepl.exceptions`, and the result and option types (`TextResult`,
  `DocumentHandle`, `Usage`, `Formality`, ...) from `deepl` or
  `deepl.api_data`.
- **Breaking:** Removed the public module `deepl.http_client`; it is now the internal
  `deepl._http_client`. Code that used `HttpClient`, `read_response_text()` or
  `iter_response_content()` from it must use the client classes instead.
- **Breaking:** Removed the module-level settings `deepl.http_client.max_network_retries`,
  `deepl.http_client.min_connection_timeout` and
  `deepl.http_client.user_agent`. Use the `max_retries` and `timeout_s` client
  options, and a `User-Agent` entry in the `headers` client option.
- **Breaking:** Removed the language code constants of `Language` (`Language.GERMAN`,
  `Language.ENGLISH_AMERICAN`, ...). Pass language codes as strings, for
  example `"de"`, or use the codes returned by `get_source_languages()` and
  `get_target_languages()`.
- **Breaking:** Removed `translate_text_with_glossary()`. Call `translate_text()` with the
  `glossary` argument and the glossary's `source_lang` and `target_lang`; for
  an `EN` glossary pass `target_lang="EN-GB"` or `"EN-US"`.
- **Breaking:** Removed `get_multilingual_glossary_entries()`. Use
  `get_multilingual_glossary_dictionary_entries()`, which returns the
  `MultilingualGlossaryDictionaryEntries` directly instead of a
  `MultilingualGlossaryDictionaryEntriesResponse`.
- **Breaking:** Removed the deprecated keyword names of the multilingual glossary
  functions: use `dictionaries` instead of `glossary_dicts`, `dictionary`
  instead of `glossary_dict`, `csv` instead of `csv_data` and `glossary`
  instead of `glossary_id`.
- **Breaking:** Removed the `input_file` keyword of `upload_translation_memory_file()`; use
  `content`.
- **Breaking:** Removed the `style` keyword of `rephrase_text()`; use `writing_style`.
- **Breaking:** Removed the `skip_language_check` argument of `DeepLClient()`, and the
  `skip_cache` argument of `get_source_languages()` and
  `get_target_languages()`. Both had no effect; delete them from calls.
- **Breaking:** Removed `auth_key_is_free_account()`; use `is_free_account_auth_key()`,
  which also ignores leading and trailing whitespace of the key.
- **Breaking:** Removed `Usage.Detail.limit_exceeded` and `Usage.any_limit_exceeded`; use
  `limit_reached` and `any_character_limit_reached`.
- **Breaking:** Removed `SplitSentences.DEFAULT`; use `SplitSentences.ALL`, which it was an
  alias of.
- **Breaking:** Removed `DocumentTranslationException.document_request`; use
  `document_handle`.
- **Breaking:** Removed `DocumentStatus.Status.DOWNLOADED`, which is not a status the API
  returns. A `downloaded` status from the API would be kept as the string
  `"downloaded"`, like any status this version does not know. Remove
  comparisons with it.
- **Breaking:** Removed `TranslationMemoryJobResult.STATUS_DOWNLOADED`, which is not a job
  status the API returns. A `downloaded` status from the API is kept as the
  string `"downloaded"` and no longer counts as done, so
  `wait_until_translation_memory_job_done()` keeps polling on it. Remove
  comparisons with it.
- **Breaking:** Removed the deprecated `GlossaryNotFoundException`. Every
  glossary function raises `NotFoundException` for HTTP 404, with the message
  `Not found` instead of `Glossary not found`, and
  `get_multilingual_glossary_dictionary_entries()` raises `NotFoundException`
  if the glossary has no dictionary for the language pair. Catch
  `NotFoundException` instead.
- **Breaking:** Removed `MultilingualGlossaryDictionaryEntriesResponse`, the
  return type of the removed `get_multilingual_glossary_entries()`.
  `get_multilingual_glossary_dictionary_entries()` returns the
  `MultilingualGlossaryDictionaryEntries` directly.

### Fixed
- The `deepl` package exports all public types of `deepl.api_data`, among
  them `WritingStyle`, `WritingTone`, `WriteResult`, `CustomInstruction`,
  `StyleRuleInfo`, the translation memory types and `LanguageResourceName`,
  `LanguageInclude` and `LanguageSupport`. Before, `deepl.WritingStyle` raised
  `AttributeError`, and `ModelType` was missing from `__all__`.
- `timeout_s` of `translate_document()`, `translate_document_from_filepath()`,
  `translate_document_wait_until_done()`,
  `wait_until_translation_memory_job_done()`,
  `import_translation_memory_from_filepath()` and
  `export_translation_memory_to_filepath()` is annotated `Optional[float]`,
  like the client's `timeout_s`. A float was already accepted at runtime.
- `DeepLClient.upload_translation_memory_file(content_type=None)` uploads
  with `application/xml` instead of failing with `DeepLException`.
- `close()`, `set_app_info()` and `server_url` of `DeepLClient` and
  `DeepLAdminClient` have type annotations: `close()` returns `None`,
  `set_app_info()` returns the client's own type and `server_url` is a `str`.
  Before, calling `close()` failed `mypy --strict` with `no-untyped-call`, and
  `set_app_info()` and `server_url` were typed `Any`.
- `create_multilingual_glossary()`, `update_multilingual_glossary()`,
  `update_multilingual_glossary_dictionary()` and
  `replace_multilingual_glossary_dictionary()` accept a dictionary read from
  the API, and a `MultilingualGlossaryDictionaryEntries` whose `entries` is a
  TSV string, which is trimmed and validated like a `dict`; they no longer
  raise `AttributeError`. `create_multilingual_glossary()`,
  `update_multilingual_glossary_dictionary()` and
  `replace_multilingual_glossary_dictionary()` raise `ValueError` if the TSV
  string holds no entries.

## [1.33.0] - 2026-11-02
TL;DR: new APIs in this release: the Admin API, spoken terms and style profiles.
Translation memories, style rules and multilingual glossaries gained many options and fixes.
Read Changed and Deprecated before upgrading; no public API is removed in this release.

### Added
- Added the `headers` option to the `Translator`, `DeepLClient` and
  `DeepLAdminClient` constructors: extra HTTP headers sent with every request
  to the DeepL API. A header replaces the library's header of the same name,
  including `User-Agent` and `Authorization`; `Content-Type`,
  `Content-Length`, `Transfer-Encoding`, `Host` and an `Accept` the library
  sets for a call keep the library's value. Translation memory storage URLs
  get only the `User-Agent`.
- Added the `app_info` option, an `AppInfo(app_name, app_version)`, to the
  `Translator`, `DeepLClient` and `DeepLAdminClient` constructors, the same as
  calling `set_app_info()`.
- Added `NotFoundException`, raised for HTTP 404 on every endpoint.
  `GlossaryNotFoundException` is now its subclass.
- Added `is_free_account_auth_key()`, which replaces `auth_key_is_free_account()`.
- Added the `extra_body_parameters` option to `create_style_rule()`,
  `update_style_rule_name()`, `update_style_rule_configured_rules()`,
  `create_style_rule_custom_instruction()` and
  `update_style_rule_custom_instruction()`.
- `get_style_rule_custom_instruction()`,
  `update_style_rule_custom_instruction()` and
  `delete_style_rule_custom_instruction()` accept a `CustomInstruction` object
  as `instruction_id`, as well as an ID string.
- Added the `max_retries` and `timeout_s` options to the `Translator`,
  `DeepLClient` and `DeepLAdminClient` constructors, to set the maximum number
  of retries and the minimum per-attempt timeout in seconds for each client.
- Added the `style_profile` option to `translate_text()` and the document
  translation functions (`translate_document()`,
  `translate_document_from_filepath()`, `translate_document_upload()`) to
  translate with a style profile, as a style profile ID or `StyleProfile`
  object. The CLI accepts it as `--style-profile-id`.
- Added the `DeepLAdminClient` class for the Admin API. It must be created with
  an admin API key and supports managing developer keys
  (`create_developer_key()`, `list_developer_keys()`,
  `deactivate_developer_key()`, `rename_developer_key()`,
  `set_developer_key_usage_limits()`) and retrieving usage analytics
  (`get_usage_analytics()`, `get_custom_tag_usage_analytics()`) with
  the result types `DeveloperKey`, `DeveloperKeyUsageLimits`,
  `AdminUsageReport`, `AdminUsageBreakdown`, `KeyUsage`, `CustomTagUsageReport`,
  `CustomTagUsage` and `CustomTagUsageBreakdown`, and the request options
  `DeveloperKeyUsageLimitsUpdate`, `AdminUsageGroupBy` and
  `CustomTagUsageAggregateBy`.
  The developer key methods that send a request body accept
  `extra_body_parameters`.
  `create_developer_key()` is retried only when the request was not sent:
  after HTTP 429, a DNS resolution failure, a refused connection or a connect
  timeout. `AdminUsageReport.total_usage`,
  `AdminUsageBreakdown.speech_to_speech_minutes` and
  `CustomTagUsageBreakdown.speech_to_speech_minutes` are `None` when the
  report does not contain them, and a response without `usage_report` or
  `custom_tag_usage_report` raises `DeepLException`.
- Added `get_languages_for_resource()` method to the `DeepLClient` class to
  retrieve the languages supported by a resource, with per-feature support
  information, via the `/v3/languages` endpoint. Resources are given as
  `LanguageResourceName` values or strings; results are `LanguageSupport`
  objects. Malformed responses raise `DeepLException`.
- Added `get_language_resources()` method to the `DeepLClient` class to
  retrieve the API resources and their features via the
  `/v3/languages/resources` endpoint. Results are returned as
  `LanguageResource` and `ResourceFeature` objects; `needs_source_support`
  and `needs_target_support` are `False` when the API omits them.
- Added `Language` constants for the target variants `de-CH`, `de-DE`,
  `es-ES`, `fr-CA`, and `fr-FR`.
- Added the `enable_watermark` option to `translate_document()`,
  `translate_document_upload()` and `translate_document_from_filepath()`. Set
  it to `True` to add a "Translated by DeepL" watermark to `docx` and `pdf`
  output.
- Added the API Pro usage fields to `Usage`: `api_key_character`,
  `speech_to_text_minutes` and `speech_to_speech_minutes` (as
  `Optional[Usage.Detail]`), `start_time` and `end_time` (the billing period),
  and `products`, a list of `Usage.Product` objects with per-product usage.
  They are `None` when the response does not contain them; `products` entries
  that are not JSON objects are skipped.
- Added the Spoken Terms API (`/v3/spoken-terms`) to the `DeepLClient` class:
  `create_spoken_terms()`, `list_spoken_terms()`, `get_spoken_terms()`,
  `update_spoken_terms()`, `get_spoken_terms_entries()`,
  `replace_spoken_terms_list()`, `delete_spoken_terms()` and
  `delete_spoken_terms_list()`, with the `SpokenTerms`, `SpokenTermsList` and
  `SpokenTermsEntries` types. `create_spoken_terms()`, `update_spoken_terms()`
  and `replace_spoken_terms_list()` accept `extra_body_parameters`. Collection
  IDs are URL-encoded in the request path, terms are stripped of leading and
  trailing whitespace before they are validated and sent, and a malformed
  response raises `DeepLException`.
- Added the style profile API (`/v3/style_profiles`) to the `DeepLClient`
  class: `list_style_profiles()`, `create_style_profile()`,
  `get_style_profile()`, `update_style_profile()` and
  `delete_style_profile()`, with the `StyleProfile` type. The `glossary_ids`,
  `style_rule_ids` and `translation_memory_ids` options of
  `create_style_profile()` and `update_style_profile()` accept IDs or
  `GlossaryInfo`, `MultilingualGlossaryInfo`, `StyleRuleInfo` and
  `TranslationMemoryInfo` objects, and both functions accept
  `extra_body_parameters`. A style profile response that is not a JSON object,
  or lacks a valid `style_profile_id`, `name`, `creation_time` or
  `updated_time`, raises `DeepLException`.
- Added the `TagHandlingMode` (`HTML`, `XML`) and `TagHandlingVersion` (`V1`,
  `V2`) enums. The `tag_handling` and `tag_handling_version` options of
  `translate_text()` accept them as well as strings.
- Added `tag_handling_version` to `TextResult`: the tag handling version the
  API used, or `None` when the response does not contain it.
- `translate_text()` accepts `source_lang` and `target_lang` positionally after
  the text, for example `translate_text("Hello", None, "DE")`. Keyword use is
  unchanged; omitting `target_lang` still raises `TypeError`.
- Added the `document_id` property to `DocumentStatus`, read from the status
  response of `translate_document_get_status()` (falling back to the handle's
  document ID).
- `translate_document()`, `translate_document_from_filepath()` and
  `translate_document_upload()` now also accept `source_lang` and
  `target_lang` as positional arguments after the input (and output)
  arguments, for example `translate_document_upload(file, "EN", "DE")`.
  Keyword use is unchanged.
- Added the `writing_style` and `extra_body_parameters` options to
  `rephrase_text()`, and the `extra_body_parameters` option to
  `correct_text()`. `writing_style` and `tone` accept a `WritingStyle` or
  `WritingTone` member or a string.
- Added `update_multilingual_glossary()` to the `DeepLClient` class to rename a
  multilingual glossary and/or merge dictionaries into it in one request,
  sending only the options that are set.
- Added `get_multilingual_glossary_dictionary_entries()` to the `DeepLClient`
  class, returning the `MultilingualGlossaryDictionaryEntries` of one dictionary
  and raising `GlossaryNotFoundException` if the glossary has none for the
  language pair.
- Added the `extra_body_parameters` option to `create_multilingual_glossary()`,
  `create_multilingual_glossary_from_csv()`,
  `update_multilingual_glossary_name()`,
  `update_multilingual_glossary_dictionary()`,
  `update_multilingual_glossary_dictionary_from_csv()`,
  `replace_multilingual_glossary_dictionary()` and
  `replace_multilingual_glossary_dictionary_from_csv()`.
- `get_multilingual_glossary()` accepts a `MultilingualGlossaryInfo` object, as
  `glossary`, besides a glossary ID.
- Added the argument names `dictionaries` (`create_multilingual_glossary()`),
  `dictionary` (`update_multilingual_glossary_dictionary()`,
  `replace_multilingual_glossary_dictionary()`), `csv` (the
  `*_multilingual_glossary*_from_csv()` functions) and `glossary`
  (`get_multilingual_glossary()`).
- `MultilingualGlossaryInfo`, `MultilingualGlossaryDictionaryInfo` and
  `MultilingualGlossaryDictionaryEntries` are exported from the `deepl` package.
- Added `MultilingualGlossaryDictionaryInfo.to_json()`.
- Added the `content_type` and `extra_body_parameters` options to
  `import_translation_memory_from_filepath()`, and the `extra_body_parameters`
  option to `create_translation_memory_import()`. `content_type` is declared
  when creating the import job and sent with the upload; extra body parameters
  are added to the request that creates the import job and replace keys of
  the same name.
- Added the `TranslationMemoryJobStatus` enum. `TranslationMemoryJob.status`
  and `TranslationMemoryJobResult.status` now return its members for the
  statuses `awaiting_input`, `processing`, `completed`, `failed` and
  `expired`, and the plain string for any other value. Members are strings
  that compare equal to the API value, so existing comparisons with strings
  and the `TranslationMemoryJobResult.STATUS_*` constants keep working.
- Added the `content` parameter name to `upload_translation_memory_file()`
  for the file content, replacing `input_file`. Positional calls are
  unaffected.
- `DocumentTranslationException` accepts `should_retry` and
  `http_status_code`. `translate_document()` and
  `translate_document_from_filepath()` copy both from the underlying
  `DeepLException`; before they were always `False` and `None`.

### Changed
- With `timeout_s`, `wait_until_translation_memory_job_done()` now cuts its
  last sleep short; previously it could run up to 5 seconds past the timeout.
- `import_translation_memory_from_filepath()` now reads the file and
  `export_translation_memory_to_filepath()` now checks the output path before
  creating the job, so these `OSError`s are raised without creating a job;
  previously the job was created first.
- `translate_text()` now accepts `glossary` and `glossary_ids` without
  `source_lang`, and DeepL uses the glossary dictionary for the detected
  language pair; previously it raised `ValueError`. Document translation with a
  glossary still requires `source_lang`.
- A path in `server_url` is now kept; previously the last path segment was
  dropped.
- HTTP 401 responses now raise `AuthorizationException`; previously
  `DeepLException`.
- Creating a `Translator` now emits a `DeprecationWarning`; previously it did
  not.
- HTTP 404 responses raise `NotFoundException` instead of `DeepLException`
  (glossary functions keep raising `GlossaryNotFoundException`, now a
  subclass of `NotFoundException`).
- The `User-Agent` platform information now ends with `python/<version>`;
  previously it also included the `requests` version.
- Target languages `EN` and `PT` are now sent to the API, which translates them
  into `EN-US` and `PT-PT`; previously they were rejected client-side.
- `get_source_languages()`, `get_target_languages()`, and
  `get_glossary_languages()` now use the `/v3/languages` endpoint
  internally instead of the deprecated `/v2/languages` and
  `/v2/glossary-language-pairs` endpoints. Public signatures and return
  types are unchanged, but the returned language lists may now include
  additional languages.
- The default `chunk_size` of `translate_document_download()` and
  `download_translation_memory_export()` is now 64 KiB instead of 1 byte, so
  downloads into `output_file` no longer write one byte per call. The written
  content is unchanged; an explicit `chunk_size` still applies.
- `DocumentStatus.status` is now typed `Union[DocumentStatus.Status, str]`: a
  status value the API returns that this version does not know is kept as a
  string instead of raising `ValueError`. Type-checked code that reads
  `status.status.value` may need an `isinstance(..., DocumentStatus.Status)`
  guard; `str(status)` returns the status string in both cases.

### Deprecated
- `Translator` is deprecated in favour of `DeepLClient`, which supports all its
  functions, and will be removed in the next major version.
- `GlossaryNotFoundException` is deprecated, catch `NotFoundException` instead.
  It will be removed in the next major version.
- `auth_key_is_free_account()` is deprecated, use `is_free_account_auth_key()`.
  Calling it emits a `DeprecationWarning`.
- The module-level setting `deepl.http_client.user_agent` is deprecated in
  favour of a `User-Agent` entry in the `headers` option, and will be removed in
  the next major version. Assigning it emits a `DeprecationWarning`.
- Calling `translate_document_download()` or
  `download_translation_memory_export()` without `output_file` now emits a
  `DeprecationWarning`. It still returns the streaming `requests.Response`; in
  the next major version `output_file` will be required and both methods will
  return `None`.
- Passing `skip_language_check` to `Translator()` or `DeepLClient()`, or
  `skip_cache` to `get_source_languages()` or `get_target_languages()`, now
  emits a `DeprecationWarning`. Both parameters have no effect and will be
  removed in the next major version. Their defaults changed from `False` to
  `None`; passing `False` explicitly also warns.
- The module-level settings `deepl.http_client.max_network_retries` and
  `deepl.http_client.min_connection_timeout` are deprecated in favour of the
  `max_retries` and `timeout_s` client options, and will be removed in the
  next major version. They still apply to clients created without these
  options. Assigning either setting emits a `DeprecationWarning`.
- The language code constants of `Language` (`Language.GERMAN`,
  `Language.ENGLISH_AMERICAN`, ...) are deprecated and will be removed in the
  next major version. Pass language codes as strings, for example `"de"`, or
  use the codes returned by `get_source_languages()` and
  `get_target_languages()`. The constants keep working and emit no warning.
- The `style` keyword of `rephrase_text()` is deprecated in favour of
  `writing_style` and emits a `DeprecationWarning`. It keeps working; if both
  are given, `writing_style` is used.
- `get_multilingual_glossary_entries()` is deprecated, use
  `get_multilingual_glossary_dictionary_entries()`.
- The argument names `glossary_dicts`, `glossary_dict`, `csv_data` and
  `glossary_id` of the multilingual glossary functions are deprecated, use
  `dictionaries`, `dictionary`, `csv` and `glossary`.
- The `input_file` keyword of `upload_translation_memory_file()` is
  deprecated in favour of `content` and will be removed in the next major
  version. Passing it emits a `DeprecationWarning`.
- `SplitSentences.DEFAULT` is deprecated, use `SplitSentences.ALL`, which it is
  an alias of.
- `translate_text_with_glossary()` is deprecated, use `translate_text()` with
  the `glossary` parameter. Calling it emits a `DeprecationWarning`.

### Fixed
- A glossary CSV row without a target term now raises a `ValueError` naming
  the row; previously a bare `IndexError` (it is still an `IndexError`).
- A connection that is reset or breaks off while a non-streamed response body
  is read is now retried like other connection failures, and raises
  `ConnectionException` with `should_retry` `True` once retries are used up.
  `create_developer_key()` is still not retried after it.
- `translate_document_download()` now streams the translated document to
  `output_file` in chunks, instead of first reading the whole document into
  memory for the debug log.
- A connection reset or timeout while `translate_document_download()` or
  `download_translation_memory_export()` reads the downloaded file now raises
  `ConnectionException`, instead of a `requests` exception.
- HTTP 3xx responses that are not followed as redirects (e.g. 300, 304, or a
  redirect without `Location`) now raise `DeepLException` with
  `http_status_code`, instead of being parsed as a successful response.
- TLS and certificate failures, and proxy failures (including a failure to
  connect to the proxy), are no longer retried and raise `ConnectionException`
  with `should_retry` `False`.
- Query string values encode a space as `%20` instead of `+`.
- Fixed errors from the pre-signed translation memory upload and download URLs
  reporting `should_retry` as false for HTTP 429 and 5xx, and dropping the
  response body of a failed download from the message.
- A failed `export_translation_memory_to_filepath()` no longer leaves a
  partially written file behind.
- `DeepLException.should_retry` is now `True` for every HTTP 5xx error. It was
  `False` for all of them except 503, although they are retried.
- An error response whose `message` or `detail` is not a string (a number,
  object or `null`) no longer raises `TypeError`; the value is included as
  JSON, `null` is left out.
- Leading and trailing whitespace in the authentication key is removed before
  it is sent and before the `:fx` check that selects the API Free server. A
  key of only whitespace is rejected with `ValueError`.
- Fixed `translate_text()` raising `TypeError` when a translation in the
  response has no `billed_characters`. `TextResult.billed_characters` is now
  `None` in that case.
- Fixed `translate_text()` raising `IndexError` when the response holds fewer
  translations than texts sent. It now raises `DeepLException`.
- Fixed `translate_document_get_status()` raising `ValueError` and
  `translate_document_wait_until_done()` stopping when the API returns a
  document status this version does not know. `DocumentStatus.status` keeps
  such a status as a string, and polling continues.
- Fixed `translate_document()` and `translate_document_from_filepath()`
  sending `formality=default` when `formality` was not set. It is now sent
  only when given.
- Fixed `translate_document_get_status()` and `translate_document_download()`
  not URL-encoding the document ID in the request path.
- Fixed `translate_document_upload()` returning an empty `DocumentHandle` when
  the response lacks `document_id` or `document_key`, and raising
  `AttributeError` when the response body is not a JSON object. Both now
  raise `DeepLException`.
- Fixed the type annotation of `DocumentStatus.error_message`, which is a
  string, not an integer.
- Fixed the style rule functions inserting the style rule ID and custom
  instruction ID into the request path without escaping them, so an ID
  containing `/`, `?` or `#` addressed a different resource.
- Fixed the style rule functions raising a raw `KeyError`, `ValueError`,
  `TypeError` or `AttributeError` on a malformed `StyleRuleInfo` or
  `CustomInstruction` response. They now raise `DeepLException`.
- Fixed the `DeprecationWarning` messages of `Usage.Detail.limit_exceeded` and
  `Usage.any_limit_exceeded`, which named the replacement instead of the
  deprecated property. They now read "limit_exceeded is deprecated, use
  limit_reached" and "any_limit_exceeded is deprecated, use any_limit_reached".
- Fixed the `Language.ENGLISH` and `Language.PORTUGUESE` comments that
  claimed they are only usable as source languages.
- Fixed `create_glossary_from_csv()` failing with "Object of type bytes is not
  JSON serializable" when the CSV data is given as bytes or as a file opened in
  binary mode.
- Fixed the `rephrase` CLI command always failing with an unexpected keyword
  argument error. `--show-detected-source` now prints the detected source
  language of each text.
- Fixed the `translate` CLI alias of the `text` command failing with
  `'action_translate'`.
- Fixed the `extra_body_parameters` documentation, which claimed that entries
  do not overwrite request fields set by the library. They do, since 1.24.0.
- Fixed `MultilingualGlossaryInfo.to_json()` raising `TypeError` when called on
  an instance.
- Fixed `rephrase_text()` and `correct_text()` failing with "Object of type
  ... is not JSON serializable" when `target_lang` is a `Language` object or
  the style or tone is a `WritingStyle` or `WritingTone` member. The value is
  now sent as its string code.
- `rephrase_text()` and `correct_text()` now raise `DeepLException` when the
  response has no `improvements` list, fewer improvements than input texts, or
  an improvement without `text`. Before, this raised `IndexError` or
  `AttributeError`, or silently returned a shorter list.
- `get_source_languages()` and `get_target_languages()` now raise
  `DeepLException` when the response is not a list (they returned an empty
  list before) or a language in it is missing its code or name (instead of a
  raw `KeyError`, `AttributeError` or `TypeError`). A null `features` field is
  treated as no features.
- Glossary IDs are URL-encoded in `/v3/glossaries` request paths, and the
  language pair in the query of `get_multilingual_glossary_entries()` and
  `delete_multilingual_glossary_dictionary()` is URL-encoded.
  `delete_multilingual_glossary_dictionary()` now also strips regional variants
  (`EN-GB` becomes `EN`), like the other multilingual glossary functions.
- A malformed multilingual glossary response raises `DeepLException` instead of
  a raw `KeyError`, `TypeError` or `ValueError`.
- `MultilingualGlossaryInfo.to_json()` returns a JSON-serialisable dictionary:
  `creation_time` as an ISO 8601 string and `dictionaries` as dictionaries.
- Fixed the translation memory functions sending translation memory and job
  IDs unencoded in the request path. IDs are now URL-encoded, so characters
  such as `/`, `?` or spaces no longer change the requested URL.
- Fixed the translation memory functions raising a raw `KeyError`,
  `TypeError` or `AttributeError` when the API returns a malformed response.
  They now raise `DeepLException`. `list_translation_memories()` also raises
  `DeepLException` for a non-JSON response instead of returning an empty list.
- Fixed `get_usage()` returning a `Usage` with every value invalid when the
  response body is not a JSON object. It now raises `DeepLException`.
- `translate_document_download()` now raises errors with the API's error
  message. Before, a 400, 404 or 456 response raised without it, and other
  statuses reported `content: <file>`.
- `translate_document_wait_until_done()` (and `translate_document()` with
  `timeout_s`) shortens its last wait to the timeout, so it no longer runs up
  to 5 seconds past `timeout_s`.

## [1.32.0] - 2026-08-12
### Added
- Added `correct_text()` method to the `DeepLClient` class for fixing
  spelling and grammar errors in text(s) via the `/v2/write/correct`
  endpoint.

## [1.31.0] - 2026-08-11
### Added
- Added support for using multiple glossaries via the `glossary_ids` parameter
  (up to 5 glossaries) in `translate_text()`, `translate_document()`,
  `translate_document_upload()`, and `translate_document_from_filepath()`.
- Added support for style rules in document translation via the `style_rule`
  parameter in `translate_document()`, `translate_document_upload()`, and
  `translate_document_from_filepath()`.
- Added support for translation memories in document translation via the
  `translation_memory` and `translation_memory_threshold` parameters in
  `translate_document()`, `translate_document_upload()`, and
  `translate_document_from_filepath()`.
- Added `--glossary-ids` CLI argument for the `text` and `document` commands,
  allowing up to 5 glossaries to be used per translation.
- Added `--style-id`, `--translation-memory-id`, and
  `--translation-memory-threshold` CLI arguments to the `document` command.
- Added support for the translation memory management APIs:
  `get_translation_memory()`, `list_translation_memory_segments()`,
  `delete_translation_memory()`, `create_translation_memory_import()`,
  `upload_translation_memory_file()`, `create_translation_memory_export()`,
  `get_translation_memory_job()`,
  `wait_until_translation_memory_job_done()`, and
  `download_translation_memory_export()`, along with the
  `import_translation_memory_from_filepath()` and
  `export_translation_memory_to_filepath()` convenience functions that create
  the job, transfer the TMX file, and wait for the job to finish. Because the
  API detects the file upload asynchronously, an import job keeps reporting
  `awaiting_input` for a while after the upload; the wait loop polls through
  that status, so pass `timeout_s` to bound the wait.
- Added the `TranslationMemorySegments`, `TranslationMemorySegment`,
  `TranslationMemoryTargetSegment`, `TranslationMemoryImport`,
  `TranslationMemoryExport`, `TranslationMemoryJob`, and
  `TranslationMemoryJobResult` types.
- Added `creation_time` and `updated_time` properties to
  `TranslationMemoryInfo`.
- Added the `translation-memory` CLI command with the `list`, `get`,
  `segments`, `import`, `export`, `job`, and `delete` subcommands.

## [1.30.0] - 2026-04-09
### Added
- Added support for translation memories in text translation via
  `translation_memory` and `translation_memory_threshold` parameters in
  `translate_text()`.
- Added `list_translation_memories()` method to the `DeepLClient` class for
  listing available translation memories.
- Added `--translation-memory-id` and `--translation-memory-threshold` CLI
  arguments.

### Fixed
- Fixed "gitlab release" CI job to explicitly set the release-cli image, avoiding issues with missing `$HOME` from the global image.

## [1.29.0] - 2026-03-26
### Added
- Added new language constants from January 2026 API release of 81 new languages.
- Added support for style rules CRUD endpoints in the `DeepLClient` class:
  `create_style_rule()`, `get_style_rule()`, `update_style_rule_name()`,
  `update_style_rule_configured_rules()`, and `delete_style_rule()`.
- Added support for style rule custom instruction CRUD endpoints in the
  `DeepLClient` class: `create_style_rule_custom_instruction()`,
  `get_style_rule_custom_instruction()`,
  `update_style_rule_custom_instruction()`, and
  `delete_style_rule_custom_instruction()`.
  Please refer to the README for usage instructions.

### Changed
- Updated formality tests to accept either formal or informal output when using default formality,
  since the default formality is automatic.

## [1.28.0] - 2026-02-05
### Changed
- Updated three tests to be less flakey and reflect new behavior regarding the model type.
- Improved `NotFoundException` error message by removing the misleading "check server_url" suggestion.

### Fixed
- Fixed a bug where translating with style rules would sometimes incorrectly result in
  a "target_lang must match style rule language" error

### Security
- Updated dependencies to fix CVE-2025-66418 and CVE-2025-66471

## [1.27.0] - 2025-12-10
### Added
- Added `tag_handling_version` parameter to `translate_text()` to specify which version
  of the tag handling algorithm to use. Options are `v1` and `v2`.
- Added an example CLI script for realtime audio translation using DeepL's Voice API.

## [1.26.0] - 2025-12-03
### Added
- Added `custom_instructions` parameter to `translate_text()` to customize translation
  behavior with up to 10 instructions (max 300 characters each). Only supported for
  target languages: `de`, `en`, `es`, `fr`, `it`, `ja`, `ko`, `zh` and their variants.
  Note: using the `custom_instructions` parameter will use the `quality_optimized` model
  type as the default. Requests combining `custom_instructions` and the
  `latency_optimized` model type will be rejected.

### Fixed
- Fixed the cleanup of multilingual glossaries in the test suite where glossaries
  were not properly deleted after the test execution

## [1.25.0] - 2025-11-12
### Added
- Added support for the `GET /v3/style_rules` endpoint in the client library, the
  implementation can be found in the `DeepLClient` class. Please refer to the
  README for usage instructions
- Added `style_id` option to `translate_text()` which allows text translation with
  style rules.

## [1.24.0] - 2025-11-04
### Changed
- `extra_body_parameters` will now overwrite already set HTTP parameters

## [1.23.0] - 2025-09-30
### Added
- Added feature to add arbitrary body parameters in `translate_text`

### Deprecated
- Dropped support for Python 3.8 and older.

### Security
- Updated `requests` minimum version to 2.32.4 to resolve security advisories
  CVE-2024-47081 and CVE-2024-35195.

## [1.22.0] - 2025-04-30
### Added
- Added support for the /v3 Glossary APIs in the client library while providing backwards
  compatability for the previous /v2 Glossary endpoints. Please refer to the README for
  usage instructions.

## [1.21.1] - 2025-03-12
### Added
- (beta) optional parameter to specify timeout for document translation calls

## [1.21.0] - 2025-01-15
### Added
- Added support for the Write API in the client library, the implementation
  can be found in the `DeepLClient` class. Please refer to the README for usage
  instructions.

### Changed
- The main functionality of the library is now also exposed via the `DeepLClient`
  class. Please change your code to use this over the `Translator` class whenever
  convenient.

## [1.20.0] - 2024-11-15
### Added
- Added `model_type` option to `translate_text()` to use models with higher
  translation quality (available for some language pairs), or better latency.
  Options are `'quality_optimized'`, `'latency_optimized'`, and  `'prefer_quality_optimized'`
- Added the `model_type_used` field to `translate_text()` response, that
  indicates the translation model used when the `model_type` option is
  specified.

## [1.19.1] - 2024-09-17
### Fixed
- Fixed typing issues, black-formatting and a test case failure.

## [1.19.0] - 2024-09-17
### Added
- Added `billed_characters` to response from `translate_text()`.

## [1.18.0] - 2024-04-26
### Added
- New language available: Arabic (`'ar'`). Add language code constants and tests.
  Arabic is currently supported only for text translation; document translation
  support for Arabic is coming soon.

  Note: older library versions also support the new language, this update only adds new code constants.
- Added a section in the readme on how to configure retry options in `http_client.py`

## [1.17.0] - 2024-02-06
### Added
- Added `output_format` parameter for document upload function, that indicates
  the file extension of the desired file format for the translated document.
- Added basic usage example of the library

### Fixed
- Fixed typechecking errors when using `mypy`'s `strict` mode
  * Thanks to [derlikh-smart](https://github.com/derlikh-smart) and [vad](https://github.com/vad)
    for the report in [#82](https://github.com/DeepL/deepl-python/issues/82)

## [1.16.1] - 2023-11-07
### Fixed
- Fixed typo in error message when no auth key is provided.
- Removed dependency on `packaging` by replacing version comparison.

## [1.16.0] - 2023-11-03
### Added
- Add optional `context` parameter for text translation, that specifies
  additional context to influence translations, that is not translated itself.

### Changed
- Added notice in Readme that starting in 2024 the library will drop support for
  Python versions that are officially end-of-life.
- DeepL API calls now send requests with JSON-encoded bodies where possible.

### Fixed
- Catch failures while constructing the user agent string.
- Added `py.typed` to the package so that our package is typed for our users.
- Fixed most type errors in the package.

## [1.15.0] - 2023-06-09
### Fixed
- Removed `CHANGELOG.md` and `SECURITY.md` from the python package. The `LICENSE` file is no longer installed, but still included in package tarball and wheel files.
  * Thanks to [TurtleWilly](https://github.com/TurtleWilly) for the report in [#66](https://github.com/DeepL/deepl-python/issues/66).
- Fix a dependency error in our CI by updating to a higher poetry version in most cases.
- Fix getUsage request to be a HTTP GET request, not POST.
- Change document translation to poll the server every 5 seconds. This should greatly reduce observed document translation processing time.

## [1.14.0] - 2023-02-21
### Added
- Add [example](examples/json) to translate JSON inputs.
- Added platform and python version information to the user-agent string that is sent with API calls, along with an opt-out.
- Added method for applications that use this library to identify themselves in API requests they make.
- Added `verify_ssl` option to `Translator` to control underlying `requests` session.
  * Thanks to [andrefloriani](https://github.com/andrefloriani) for the
    suggestion in [#60](https://github.com/DeepL/deepl-python/issues/60).

## [1.13.0] - 2023-01-26
### Added
- Add [example script](examples/mustache) to translate Mustache templates.
- Add support for storing your API Key in a keyring via the `keyring` module.
- Added a CI check for copyright headers.
- New languages available: Korean (`'ko'`) and Norwegian (bokmål) (`'nb'`). Add language code constants and tests.

  Note: older library versions also support the new languages, this update only adds new code constants.

### Fixed
- Copyright headers are updated for 2023

### Security
- Update `certifi` to resolve security advisory.
  * `certifi` is a development-only dependency; library users are unaffected.

## [1.12.0] - 2023-01-09
### Added
- State explicitly that this library supports Python 3.11.
- Added the `should_retry` and `http_status_code` properties to all exceptions
  thrown by the library.

### Fixed
- Fix `py` dependency by upgrading `pytest` version to 7.2.0 for Python 3.7+.
  For Python 3.6 tests `pytest` needs to be added manually.
- Remove unused `tox` dependency.
- Update `coverage` dependency.
- Also send options in API requests even if they are default values.

## [1.11.0] - 2022-09-26
### Added
- Add formality options `PREFER_LESS` and `PREFER_MORE`.

### Changed
- Requests resulting in `503 Service Unavailable` errors are now retried.
  Attempting to download a document before translation is completed will now
  wait and retry (up to 5 times by default), rather than raising an exception.

## [1.10.0] - 2022-09-09
### Added
- New language available: Ukrainian (`'uk'`). Add language code constant and tests.

  Note: older library versions also support new languages, this update only adds new code constant.

### Changed
- Add note and workaround to README about Poetry error on Ubuntu 22.04.
  * Pull request [#48](https://github.com/DeepL/deepl-python/pull/48)
    thanks to [FOehlschlaeger](https://github.com/FOehlschlaeger).

## [1.9.0] - 2022-07-07
### Added
- Add `Translator.create_glossary_from_csv()` allowing glossaries downloaded
  from website to be easily uploaded to API.

## [1.8.0] - 2022-06-10
### Added
- Optional `filename` parameter added to `Translator.translate_document()`, only
  required if uploading string or bytes containing file content.
  * Pull request [#30](https://github.com/DeepL/deepl-python/pull/30)
    thanks to [seratch](https://github.com/seratch).

### Changed
- Update contributing guidelines, we can now accept Pull Requests.

### Fixed
- Fix GitLab CI config.

## [1.7.0] - 2022-05-18
### Added
- New languages available: Indonesian (`'id'`) and Turkish (`'tr'`). Add language code constants and tests.

  Note: older library versions also support the new languages, this update only adds new code constants.
- Add `limit_reached` and `any_limit_reached` properties to `Usage` object
  returned by `get_usage()`.
- Add `Translator.translate_document_wait_until_done()` to poll translation
  status until translation is complete or fails.
- Add `auth_key_is_free_account()` utility function.

### Changed
- Improve readme usage examples.

### Deprecated
- Deprecate `limit_exceeded` and `any_limit_exceeded` properties of `Usage`
  object returned by `get_usage()`, use `limit_reached` and `any_limit_reached`
  instead.

## [1.6.0] - 2022-04-12
### Added
- Add `error_message` property to `DocumentStatus`, describing the error in case of document translation failure.

### Changed
- Improve error message if `translate_text_with_glossary` is called without an instance of `GlossaryInfo`.
- `translate_document` and `translate_document_from_filepath` return final `DocumentStatus`, allowing the number of
  billed characters to be queried.

## [1.5.1] - 2022-04-11
### Fixed
- Fix bug in CLI languages command causing some target languages to be omitted.
- Fix some tests that intermittently failed.

## [1.5.0] - 2022-02-28
### Added
- Add support for HTML tag handling in `translate_text()`.

### Deprecated
- `DocumentTranslationException.document_request` is deprecated, use `document_handle` instead.

## [1.4.1] - 2022-02-04
### Fixed
- Fix bug in `DocumentTranslationException` stringize function.

## [1.4.0] - 2022-01-19
### Added
- Add contribution guidelines -- currently we are unable to accept Pull Requests.
- Add `--glossary-id` argument for CLI document command.

### Changed
- Improve README.
- Raise `DocumentNotReadyException` when attempting to download a document before it has been translated. Previously the
  base class `DeepLException` was thrown.

### Fixed
- Add optional filename argument to `translate_document_upload()` to fix uploading file content as string or bytes.

## [1.3.1] - 2021-11-15
### Changed
- Limit document status update wait time to 60 seconds, and log wait times.

## [1.3.0] - 2021-11-15
Note: the PyPI package for 1.3.0 included changes from 1.3.1, so it has been yanked.

### Added
- Add glossary support for document translation.
- Add proxy support.

### Fixed
- Fix issues with parallelized tests by changing how test glossaries are created and deleted.

## [1.2.1] - 2021-10-19
### Added
- Add support for Python 3.10.

### Fixed
- Fix bug that caused User-Agent header to be omitted from HTTP requests.
- Fix glossary name prefix used in unit-tests to match git repository name.
- Add workaround for possible issue in datetime.strptime in Python 3.6.

## [1.2.0] - 2021-10-07
### Added
- Add `Translator.get_glossary_languages()` to query language pairs supported for glossaries.
- Add constants for all supported languages codes, for example: `Language.GERMAN`.

### Changed
- Internal language caching and client-side checking of language codes are removed.

### Deprecated
- Some optional arguments related to language caching are now deprecated, and will be removed in a future version:
  * `Translator()`: the `skip_language_check` argument
  * `Translator.get_source_languages()` and `Translator.get_target_languages()`: the `skip_cache` argument

### Fixed
- Fix HTTP request retries for document uploads.

## [1.1.3] - 2021-09-27
### Changed
- Loosen requirement for requests to 2.0 or higher.

## [1.1.2] - 2021-09-21
### Changed
- Improve request exception messages and include exception stacktraces.
- Update unit tests for server error message changes.

## [1.1.1] - 2021-09-13
### Fixed
- Fix typing.List issue on Python 3.6.
- Add workaround for datetime.strptime bug in Python 3.6.

## [1.1.0] - 2021-09-13
### Added
- Add security policy.
- Add support for glossary API functions.

### Fixed
- README and comments improvements, type hints and other minor fixes.

## [1.0.1] - 2021-08-13
### Added
- Add explicit copyright notice to all source files.

### Fixed
- Force response encoding to UTF-8 to avoid issues with older versions of requests package.

## [1.0.0] - 2021-08-12
### Changed
- All API calls use Authorization header instead of auth_key parameter.

## [0.4.1] - 2021-08-10
### Changed
- Minor updates to pyproject.toml and README.md.

## [0.4.0] - 2021-08-05
Version increased to avoid conflicts with old packages on PyPI.

## [0.3.0] - 2021-08-05
### Added
- Package uploaded to PyPI. Thanks to [Adrian Freund](mailto:mail@freundtech.com) for transferring the deepl package
  name.
- Clarify minimum version of requests module to 2.18.

## [0.2.0] - 2021-07-28
### Changed
- Improve exception hierarchy.
- Translator() server_url argument works with and without trailing slash.
- Translator.translate_text() accepts a single text argument, which may be a list or other iterable.

### Fixed
- Fix examples in readme to match function interface changes.

## [0.1.0] - 2021-07-26
Initial version.

[Unreleased]: https://github.com/DeepL/deepl-python/compare/v2.2.1...HEAD
[2.2.1]: https://github.com/DeepL/deepl-python/compare/v2.2.0...v2.2.1
[2.2.0]: https://github.com/DeepL/deepl-python/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/DeepL/deepl-python/compare/v2.0.1...v2.1.0
[2.0.1]: https://github.com/DeepL/deepl-python/compare/v2.0.0...v2.0.1
[2.0.0]: https://github.com/DeepL/deepl-python/compare/v1.33.0...v2.0.0
[1.33.0]: https://github.com/DeepL/deepl-python/compare/v1.32.0...v1.33.0
[1.32.0]: https://github.com/DeepL/deepl-python/compare/v1.31.0...v1.32.0
[1.31.0]: https://github.com/DeepL/deepl-python/compare/v1.30.0...v1.31.0
[1.30.0]: https://github.com/DeepL/deepl-python/compare/v1.29.0...v1.30.0
[1.29.0]: https://github.com/DeepL/deepl-python/compare/v1.28.0...v1.29.0
[1.28.0]: https://github.com/DeepL/deepl-python/compare/v1.27.0...v1.28.0
[1.27.0]: https://github.com/DeepL/deepl-python/compare/v1.26.0...v1.27.0
[1.26.0]: https://github.com/DeepL/deepl-python/compare/v1.25.0...v1.26.0
[1.25.0]: https://github.com/DeepL/deepl-python/compare/v1.24.0...v1.25.0
[1.24.0]: https://github.com/DeepL/deepl-python/compare/v1.23.0...v1.24.0
[1.23.0]: https://github.com/DeepL/deepl-python/compare/v1.22.0...v1.23.0
[1.22.0]: https://github.com/DeepL/deepl-python/compare/v1.21.1...v1.22.0
[1.21.1]: https://github.com/DeepL/deepl-python/compare/v1.21.0...v1.21.1
[1.21.0]: https://github.com/DeepL/deepl-python/compare/v1.20.0...v1.21.0
[1.20.0]: https://github.com/DeepL/deepl-python/compare/v1.19.1...v1.20.0
[1.19.1]: https://github.com/DeepL/deepl-python/compare/v1.19.0...v1.19.1
[1.19.0]: https://github.com/DeepL/deepl-python/compare/v1.18.0...v1.19.0
[1.18.0]: https://github.com/DeepL/deepl-python/compare/v1.17.0...v1.18.0
[1.17.0]: https://github.com/DeepL/deepl-python/compare/v1.16.1...v1.17.0
[1.16.1]: https://github.com/DeepL/deepl-python/compare/v1.16.0...v1.16.1
[1.16.0]: https://github.com/DeepL/deepl-python/compare/v1.15.0...v1.16.0
[1.15.0]: https://github.com/DeepL/deepl-python/compare/v1.14.0...v1.15.0
[1.14.0]: https://github.com/DeepL/deepl-python/compare/v1.13.0...v1.14.0
[1.13.0]: https://github.com/DeepL/deepl-python/compare/v1.12.0...v1.13.0
[1.12.0]: https://github.com/DeepL/deepl-python/compare/v1.11.0...v1.12.0
[1.11.0]: https://github.com/DeepL/deepl-python/compare/v1.10.0...v1.11.0
[1.10.0]: https://github.com/DeepL/deepl-python/compare/v1.9.0...v1.10.0
[1.9.0]: https://github.com/DeepL/deepl-python/compare/v1.8.0...v1.9.0
[1.8.0]: https://github.com/DeepL/deepl-python/compare/v1.7.0...v1.8.0
[1.7.0]: https://github.com/DeepL/deepl-python/compare/v1.6.0...v1.7.0
[1.6.0]: https://github.com/DeepL/deepl-python/compare/v1.5.1...v1.6.0
[1.5.1]: https://github.com/DeepL/deepl-python/compare/v1.5.0...v1.5.1
[1.5.0]: https://github.com/DeepL/deepl-python/compare/v1.4.1...v1.5.0
[1.4.1]: https://github.com/DeepL/deepl-python/compare/v1.4.0...v1.4.1
[1.4.0]: https://github.com/DeepL/deepl-python/compare/v1.3.1...v1.4.0
[1.3.1]: https://github.com/DeepL/deepl-python/compare/v1.3.0...v1.3.1
[1.3.0]: https://github.com/DeepL/deepl-python/compare/v1.2.1...v1.3.0
[1.2.1]: https://github.com/DeepL/deepl-python/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/DeepL/deepl-python/compare/v1.1.3...v1.2.0
[1.1.3]: https://github.com/DeepL/deepl-python/compare/v1.1.2...v1.1.3
[1.1.2]: https://github.com/DeepL/deepl-python/compare/v1.1.1...v1.1.2
[1.1.1]: https://github.com/DeepL/deepl-python/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/DeepL/deepl-python/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/DeepL/deepl-python/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/DeepL/deepl-python/compare/v0.4.1...v1.0.0
[0.4.1]: https://github.com/DeepL/deepl-python/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/DeepL/deepl-python/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/DeepL/deepl-python/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/DeepL/deepl-python/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/DeepL/deepl-python/releases/tag/v0.1.0
