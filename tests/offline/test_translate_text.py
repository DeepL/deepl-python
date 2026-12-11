# Copyright 2022 DeepL SE (https://www.deepl.com)
# Use of this source code is governed by an MIT
# license that can be found in the LICENSE file.

import deepl
import pytest

from .client import make_deepl_client, url
from .matchers import json_request

# Tests of the deprecated flat options keep using them.
pytestmark = pytest.mark.filterwarnings(
    "ignore:.* is deprecated, use customizations:DeprecationWarning"
)

BASE_BODY = {
    "text": ["hello"],
    "target_lang": "DE",
    "show_billed_characters": True,
}

CREATION_TIME = "2021-08-03T14:16:18.329Z"


def reply_with_translation(mocked, body):
    mocked.post(
        url("v2/translate"),
        json={
            "translations": [
                {
                    "detected_source_language": "EN",
                    "text": "hallo",
                    "billed_characters": 5,
                }
            ]
            * len(body["text"])
        },
        match=json_request(body),
    )


def glossary_info(source_lang="EN", target_lang="DE", glossary_id="g-v2"):
    return deepl.GlossaryInfo.from_json(
        {
            "glossary_id": glossary_id,
            "name": "glossary",
            "ready": True,
            "source_lang": source_lang.lower(),
            "target_lang": target_lang.lower(),
            "creation_time": CREATION_TIME,
            "entry_count": 1,
        }
    )


def multilingual_glossary_info(glossary_id="g-v3"):
    return deepl.api_data.MultilingualGlossaryInfo.from_json(
        {
            "glossary_id": glossary_id,
            "name": "glossary",
            "creation_time": CREATION_TIME,
            "dictionaries": [
                {"source_lang": "en", "target_lang": "de", "entry_count": 1}
            ],
        }
    )


def style_rule_info(language="en", style_id="style-1"):
    return deepl.api_data.StyleRuleInfo.from_json(
        {
            "style_id": style_id,
            "name": "style",
            "creation_time": CREATION_TIME,
            "updated_time": CREATION_TIME,
            "language": language,
            "version": 1,
        }
    )


def style_profile(style_profile_id="sp-1"):
    return deepl.StyleProfile.from_json(
        {
            "style_profile_id": style_profile_id,
            "name": "profile",
            "creation_time": "2026-10-26T16:27:10Z",
            "updated_time": "2026-10-26T16:27:10Z",
        }
    )


def translation_memory_info(translation_memory_id="tm-1"):
    return deepl.api_data.TranslationMemoryInfo.from_json(
        {
            "translation_memory_id": translation_memory_id,
            "name": "memory",
            "source_language": "en",
            "target_languages": ["de"],
            "segment_count": 1,
        }
    )


def test_sends_text_and_target_language(mocked):
    reply_with_translation(mocked, BASE_BODY)

    make_deepl_client().translate_text("hello", target_lang="de")


@pytest.mark.parametrize(
    "kwargs, extra_body",
    [
        ({"source_lang": "en"}, {"source_lang": "EN"}),
        ({"context": "greeting"}, {"context": "greeting"}),
        (
            {"split_sentences": deepl.SplitSentences.NO_NEWLINES},
            {"split_sentences": "nonewlines"},
        ),
        ({"split_sentences": "0"}, {"split_sentences": "0"}),
        ({"preserve_formatting": True}, {"preserve_formatting": True}),
        ({"preserve_formatting": False}, {"preserve_formatting": False}),
        ({"formality": deepl.Formality.MORE}, {"formality": "more"}),
        ({"formality": "Prefer_Less"}, {"formality": "prefer_less"}),
        (
            {"tag_handling": "xml", "tag_handling_version": "v2"},
            {"tag_handling": "xml", "tag_handling_version": "v2"},
        ),
        (
            {
                "tag_handling": deepl.TagHandlingMode.HTML,
                "tag_handling_version": deepl.TagHandlingVersion.V1,
            },
            {"tag_handling": "html", "tag_handling_version": "v1"},
        ),
        (
            {"tag_handling": deepl.TagHandlingMode.XML},
            {"tag_handling": "xml"},
        ),
        (
            {"tag_handling_version": deepl.TagHandlingVersion.V2},
            {"tag_handling_version": "v2"},
        ),
        ({"outline_detection": False}, {"outline_detection": False}),
        ({"non_splitting_tags": "a,b"}, {"non_splitting_tags": ["a", "b"]}),
        (
            {"splitting_tags": ["a,b", "c"]},
            {"splitting_tags": ["a", "b", "c"]},
        ),
        ({"ignore_tags": ("a", "b,c")}, {"ignore_tags": ["a", "b", "c"]}),
        (
            {"model_type": deepl.ModelType.QUALITY_OPTIMIZED},
            {"model_type": "quality_optimized"},
        ),
        (
            {"model_type": "prefer_quality_optimized"},
            {"model_type": "prefer_quality_optimized"},
        ),
        (
            {"custom_instructions": ["Be brief", "Be kind"]},
            {"custom_instructions": ["Be brief", "Be kind"]},
        ),
        (
            {"extra_body_parameters": {"new_option": [1, 2]}},
            {"new_option": [1, 2]},
        ),
        (
            {"extra_body_parameters": {"target_lang": "FR", "text": ["x"]}},
            {"target_lang": "FR", "text": ["x"]},
        ),
    ],
)
def test_sends_option(mocked, kwargs, extra_body):
    reply_with_translation(mocked, {**BASE_BODY, **extra_body})

    make_deepl_client().translate_text("hello", target_lang="DE", **kwargs)


@pytest.mark.parametrize(
    "glossary, body",
    [
        ("g-str", {"glossary_id": "g-str"}),
        (glossary_info(), {"glossary_id": "g-v2"}),
        (multilingual_glossary_info(), {"glossary_id": "g-v3"}),
    ],
)
def test_sends_glossary_id(mocked, glossary, body):
    reply_with_translation(mocked, {**BASE_BODY, **body, "source_lang": "EN"})

    make_deepl_client().translate_text(
        "hello", source_lang="EN", target_lang="DE", glossary=glossary
    )


def test_sends_glossary_ids_in_order(mocked):
    reply_with_translation(
        mocked,
        {
            **BASE_BODY,
            "source_lang": "EN",
            "glossary_ids": ["g-str", "g-v2", "g-v3"],
        },
    )

    make_deepl_client().translate_text(
        "hello",
        source_lang="EN",
        target_lang="DE",
        glossary_ids=["g-str", glossary_info(), multilingual_glossary_info()],
    )


@pytest.mark.parametrize(
    "kwargs, body",
    [
        ({"glossary": "g"}, {"glossary_id": "g"}),
        ({"glossary": glossary_info("EN", "DE")}, {"glossary_id": "g-v2"}),
        ({"glossary": multilingual_glossary_info()}, {"glossary_id": "g-v3"}),
        ({"glossary_ids": ["g"]}, {"glossary_ids": ["g"]}),
    ],
)
def test_sends_glossary_without_source_lang(mocked, kwargs, body):
    reply_with_translation(mocked, {**BASE_BODY, **body})

    make_deepl_client().translate_text("hello", target_lang="DE", **kwargs)


@pytest.mark.parametrize("style_rule", ["style-1", style_rule_info()])
def test_sends_style_rule_id(mocked, style_rule):
    reply_with_translation(
        mocked, {**BASE_BODY, "target_lang": "EN-US", "style_id": "style-1"}
    )

    make_deepl_client().translate_text(
        "hello", target_lang="EN-US", style_rule=style_rule
    )


@pytest.mark.parametrize("profile", ["sp-1", style_profile()])
def test_sends_style_profile_id_without_source_lang(mocked, profile):
    reply_with_translation(mocked, {**BASE_BODY, "style_profile_id": "sp-1"})

    make_deepl_client().translate_text(
        "hello", target_lang="DE", style_profile=profile
    )


@pytest.mark.parametrize("memory", ["tm-1", translation_memory_info()])
def test_sends_translation_memory_id_and_threshold(mocked, memory):
    reply_with_translation(
        mocked,
        {
            **BASE_BODY,
            "translation_memory_id": "tm-1",
            "translation_memory_threshold": 80,
        },
    )

    make_deepl_client().translate_text(
        "hello",
        target_lang="DE",
        translation_memory=memory,
        translation_memory_threshold=80,
    )


def test_sends_translation_memory_without_threshold(mocked):
    reply_with_translation(
        mocked, {**BASE_BODY, "translation_memory_id": "tm-1"}
    )

    make_deepl_client().translate_text(
        "hello", target_lang="DE", translation_memory="tm-1"
    )


@pytest.mark.parametrize("target_lang", ["EN", "PT", "en-us", "PT-BR"])
def test_accepts_target_language_without_regional_variant(mocked, target_lang):
    reply_with_translation(
        mocked, {**BASE_BODY, "target_lang": target_lang.upper()}
    )

    make_deepl_client().translate_text("hello", target_lang=target_lang)


def test_sends_iterable_text_as_list(mocked):
    reply_with_translation(mocked, {**BASE_BODY, "text": ["a", "b"]})

    make_deepl_client().translate_text(
        (text for text in ["a", "b"]), target_lang="DE"
    )


def test_parses_single_text_into_one_result(mocked):
    mocked.post(
        url("v2/translate"),
        json={
            "translations": [
                {
                    "detected_source_language": "EN",
                    "text": "hallo",
                    "billed_characters": "5",
                }
            ]
        },
    )

    result = make_deepl_client().translate_text("hello", target_lang="DE")

    assert isinstance(result, deepl.TextResult)
    assert result.billed_characters == 5


@pytest.mark.parametrize(
    "args, body",
    [
        (("en", "de"), {**BASE_BODY, "source_lang": "EN"}),
        ((None, "de"), BASE_BODY),
    ],
)
def test_sends_positional_source_and_target_language(mocked, args, body):
    reply_with_translation(mocked, body)

    make_deepl_client().translate_text("hello", *args)


def test_raises_when_target_language_is_missing():
    with pytest.raises(TypeError, match="target_lang"):
        make_deepl_client().translate_text("hello", "EN")


def test_parses_missing_billed_characters_as_none(mocked):
    mocked.post(
        url("v2/translate"),
        json={"translations": [{"text": "hallo"}]},
    )

    result = make_deepl_client().translate_text("hello", target_lang="DE")

    assert result.billed_characters is None


@pytest.mark.parametrize(
    "translation, expected",
    [
        (
            {
                "text": "a",
                "billed_characters": 1,
                "tag_handling_version": "v2",
            },
            "v2",
        ),
        (
            {
                "text": "a",
                "billed_characters": 1,
                "tag_handling_version": "v3",
            },
            "v3",
        ),
        ({"text": "a", "billed_characters": 1}, None),
    ],
)
def test_parses_tag_handling_version(mocked, translation, expected):
    mocked.post(
        url("v2/translate"),
        json={"translations": [translation]},
    )

    result = make_deepl_client().translate_text("hello", target_lang="DE")

    assert result.tag_handling_version == expected


@pytest.mark.parametrize(
    "text, response",
    [
        ("hello", {"translations": []}),
        ("hello", {}),
        (["x", "y"], {"translations": [{"text": "a"}]}),
    ],
)
def test_raises_when_response_has_too_few_translations(mocked, text, response):
    mocked.post(url("v2/translate"), json=response)

    with pytest.raises(deepl.DeepLException, match="translations"):
        make_deepl_client().translate_text(text, target_lang="DE")


def test_parses_text_list_into_list_of_results(mocked):
    mocked.post(
        url("v2/translate"),
        json={
            "translations": [
                {"text": "a", "billed_characters": 1},
                {"text": "b", "billed_characters": 2},
            ]
        },
    )

    results = make_deepl_client().translate_text(["x", "y"], target_lang="DE")

    assert len(results) == 2
    assert all(isinstance(result, deepl.TextResult) for result in results)


def test_returns_list_for_single_item_list(mocked):
    mocked.post(
        url("v2/translate"),
        json={"translations": [{"text": "a", "billed_characters": 1}]},
    )

    results = make_deepl_client().translate_text(["x"], target_lang="DE")

    assert isinstance(results, list)


@pytest.mark.parametrize(
    "text, error, match",
    [
        ("", ValueError, "text must not be empty"),
        (["a", ""], ValueError, "text must not be empty"),
    ],
)
def test_raises_for_invalid_text(text, error, match):
    with pytest.raises(error, match=match):
        make_deepl_client().translate_text(text, target_lang="DE")


@pytest.mark.parametrize(
    "kwargs, match",
    [
        (
            {"glossary": "g", "glossary_ids": ["h"], "source_lang": "EN"},
            "cannot be used together",
        ),
        (
            {"glossary_ids": list("abcdef"), "source_lang": "EN"},
            "more than 5 glossary IDs",
        ),
        (
            {"glossary": glossary_info("EN", "DE"), "source_lang": "FR"},
            "must match glossary",
        ),
        (
            {"glossary": glossary_info("EN", "FR"), "source_lang": "EN"},
            "must match glossary",
        ),
        (
            {
                "glossary": multilingual_glossary_info(),
                "source_lang": "FR",
            },
            "must have a glossary with a dictionary",
        ),
        (
            {"style_rule": style_rule_info("fr")},
            "must match style rule language",
        ),
        (
            {"translation_memory_threshold": 80},
            "requires translation_memory",
        ),
        (
            {"translation_memory": "tm", "translation_memory_threshold": -1},
            "between 0 and 100",
        ),
        (
            {"translation_memory": "tm", "translation_memory_threshold": 101},
            "between 0 and 100",
        ),
    ],
)
def test_raises_for_invalid_options(kwargs, match):
    with pytest.raises(ValueError, match=match):
        make_deepl_client().translate_text("hello", target_lang="DE", **kwargs)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"glossary": ""},
        {"glossary": glossary_info(glossary_id="")},
        {"glossary": multilingual_glossary_info(glossary_id="")},
        {"glossary_ids": ["g", ""]},
        {"glossary_ids": [multilingual_glossary_info(glossary_id="")]},
        {"style_rule": ""},
        {"style_rule": style_rule_info("de", style_id="")},
        {"style_profile": ""},
        {"style_profile": style_profile(style_profile_id="")},
        {"translation_memory": ""},
        {"translation_memory": translation_memory_info("")},
    ],
)
def test_raises_for_empty_resource_id(no_retries, kwargs):
    with pytest.raises(ValueError, match="must not be empty"):
        make_deepl_client().translate_text("hello", target_lang="DE", **kwargs)


@pytest.mark.parametrize(
    "source_lang, target_lang, match",
    [("", "DE", "source_lang"), (None, "", "target_lang")],
)
def test_raises_for_empty_language_code(
    no_retries, source_lang, target_lang, match
):
    with pytest.raises(ValueError, match=f"{match} must not be empty"):
        make_deepl_client().translate_text(
            "a", source_lang=source_lang, target_lang=target_lang
        )


def test_sends_all_customizations(mocked):
    reply_with_translation(
        mocked,
        {
            **BASE_BODY,
            "customizations": {
                "glossary_ids": ["g-str", "g-v2", "g-v3"],
                "style_rule_id": "style-1",
                "custom_instructions": ["Be brief"],
                "translation_memories": [
                    {"id": "tm-1", "threshold": 80},
                    {"id": "tm-2"},
                ],
                "example_document_ids": ["ed-1"],
                "on_no_match": "skip",
            },
        },
    )

    make_deepl_client().translate_text(
        "hello",
        target_lang="DE",
        customizations=deepl.TranslationCustomizations(
            glossary_ids=[
                "g-str",
                glossary_info(),
                multilingual_glossary_info(),
            ],
            style_rule=style_rule_info("fr"),
            custom_instructions=["Be brief"],
            translation_memories=[
                deepl.TranslationMemoryCustomization(
                    translation_memory_info("tm-1"), threshold=80
                ),
                deepl.TranslationMemoryCustomization("tm-2"),
            ],
            example_document_ids=["ed-1"],
            on_no_match=deepl.OnNoMatch.SKIP,
        ),
    )


def test_sends_example_document_info_as_its_id(mocked):
    document = deepl.ExampleDocumentInfo.from_json(
        {
            "example_document_id": "ed-1",
            "name": "newsletter",
            "source_language": "de",
            "creation_time": CREATION_TIME,
        }
    )
    reply_with_translation(
        mocked,
        {**BASE_BODY, "customizations": {"example_document_ids": ["ed-1"]}},
    )

    make_deepl_client().translate_text(
        "hello",
        target_lang="DE",
        customizations=deepl.TranslationCustomizations(
            example_document_ids=[document]
        ),
    )


@pytest.mark.parametrize(
    "customizations, body",
    [
        (
            deepl.TranslationCustomizations(custom_instructions=["Be brief"]),
            {"custom_instructions": ["Be brief"]},
        ),
        (
            deepl.TranslationCustomizations(style_rule="style-1"),
            {"style_rule_id": "style-1"},
        ),
        (
            deepl.TranslationCustomizations(on_no_match="other"),
            {"on_no_match": "other"},
        ),
        (deepl.TranslationCustomizations(), {}),
    ],
)
def test_sends_only_set_customizations(mocked, customizations, body):
    reply_with_translation(mocked, {**BASE_BODY, "customizations": body})

    make_deepl_client().translate_text(
        "hello", target_lang="DE", customizations=customizations
    )


@pytest.mark.parametrize(
    "name, value",
    [
        ("glossary", "g"),
        ("glossary_ids", ["g"]),
        ("style_rule", "style-1"),
        ("style_profile", "sp-1"),
        ("translation_memory", "tm-1"),
        ("translation_memory_threshold", 80),
        ("custom_instructions", ["Be brief"]),
    ],
)
def test_raises_when_customizations_conflict(mocked, name, value):
    with pytest.raises(deepl.CustomizationsConflictException) as error:
        make_deepl_client().translate_text(
            "hello",
            target_lang="DE",
            customizations=deepl.TranslationCustomizations(),
            **{name: value},
        )

    assert (
        str(error.value)
        == f"Specify either {name} or customizations, not both."
    )
    assert len(mocked.calls) == 0


@pytest.mark.parametrize(
    "kwargs, body",
    [
        ({"glossary": "g"}, {"glossary_id": "g"}),
        ({"glossary_ids": ["g"]}, {"glossary_ids": ["g"]}),
        ({"style_rule": "style-1"}, {"style_id": "style-1"}),
        (
            {"translation_memory": "tm-1"},
            {"translation_memory_id": "tm-1"},
        ),
        (
            {"translation_memory_threshold": 80, "translation_memory": "tm"},
            {
                "translation_memory_threshold": 80,
                "translation_memory_id": "tm",
            },
        ),
        ({"custom_instructions": ["a"]}, {"custom_instructions": ["a"]}),
    ],
)
def test_warns_for_deprecated_option(mocked, kwargs, body):
    reply_with_translation(mocked, {**BASE_BODY, **body})
    name = next(iter(kwargs))

    with pytest.warns(DeprecationWarning, match=f"{name} is deprecated"):
        make_deepl_client().translate_text("hello", target_lang="DE", **kwargs)


def test_parses_customizations(mocked):
    mocked.post(
        url("v2/translate"),
        json={
            "translations": [
                {
                    "text": "a",
                    "customizations": {
                        "glossary_ids": ["g-1"],
                        "skipped_translation_memories": [
                            {
                                "translation_memory_id": "tm-1",
                                "reason": "not_found",
                            }
                        ],
                        "translation_memory_search_capped": True,
                    },
                },
                {"text": "b", "customizations": {"glossary_ids": []}},
            ]
        },
    )

    first, second = make_deepl_client().translate_text(
        ["x", "y"], target_lang="DE"
    )

    assert first.customizations.glossary_ids == ["g-1"]
    (skipped,) = first.customizations.skipped_translation_memories
    assert skipped.translation_memory_id == "tm-1"
    assert skipped.reason == "not_found"
    assert first.customizations.translation_memory_search_capped is True
    assert second.customizations.glossary_ids == []
    assert second.customizations.skipped_translation_memories is None
    assert second.customizations.translation_memory_search_capped is None


def test_parses_missing_customizations_fields_as_none(mocked):
    translation = {
        "text": "a",
        "detected_source_language": "EN",
        "billed_characters": 1,
    }
    mocked.post(
        url("v2/translate"),
        json={
            "translations": [
                translation,
                {**translation, "customizations": {}},
                {
                    **translation,
                    "customizations": {"skipped_translation_memories": [{}]},
                },
            ]
        },
    )

    results = make_deepl_client().translate_text(
        ["x", "y", "z"], target_lang="DE"
    )

    assert results[0].customizations is None
    assert results[1].customizations.glossary_ids is None
    assert results[1].customizations.skipped_translation_memories is None
    assert results[1].customizations.translation_memory_search_capped is None
    (skipped,) = results[2].customizations.skipped_translation_memories
    assert skipped.translation_memory_id is None
    assert skipped.reason is None
    for result in results:
        assert (result.text, result.detected_source_lang) == ("a", "EN")
        assert result.billed_characters == 1


@pytest.mark.parametrize("value", [True, False])
def test_sends_show_translation_memory_matches(mocked, value):
    reply_with_translation(
        mocked,
        {
            **BASE_BODY,
            "translation_memory_id": "tm-1",
            "show_translation_memory_matches": value,
        },
    )

    make_deepl_client().translate_text(
        "hello",
        target_lang="DE",
        translation_memory="tm-1",
        show_translation_memory_matches=value,
    )


@pytest.mark.parametrize(
    "kwargs, body",
    [
        (
            {
                "customizations": deepl.TranslationCustomizations(
                    translation_memories=[
                        deepl.TranslationMemoryCustomization("tm-1")
                    ]
                )
            },
            {"customizations": {"translation_memories": [{"id": "tm-1"}]}},
        ),
        ({"style_profile": "sp-1"}, {"style_profile_id": "sp-1"}),
    ],
)
def test_sends_show_translation_memory_matches_with_customizations(
    mocked, kwargs, body
):
    reply_with_translation(
        mocked,
        {**BASE_BODY, **body, "show_translation_memory_matches": True},
    )

    make_deepl_client().translate_text(
        "hello",
        target_lang="DE",
        show_translation_memory_matches=True,
        **kwargs,
    )


def test_parses_translation_memory_matches(mocked):
    mocked.post(
        url("v2/translate"),
        json={
            "translations": [
                {
                    "text": "Hallo Welt. Wie geht's?",
                    "customizations": {
                        "translation_memory_matches": [
                            {
                                "translation_memory_id": "tm-1",
                                "segment_id": "seg-1",
                                "match_score": 87.5,
                                "text_ranges": [
                                    {"start": 0, "end": 11},
                                    {"start": 11, "end": 23},
                                ],
                                "unknown": "ignored",
                            },
                            {"segment_id": "seg-2", "match_score": "high"},
                        ]
                    },
                },
                {
                    "text": "b",
                    "customizations": {"translation_memory_matches": []},
                },
                {"text": "c", "customizations": {"glossary_ids": []}},
            ]
        },
    )

    first, second, third = make_deepl_client().translate_text(
        ["x", "y", "z"], target_lang="DE"
    )

    match, without_ranges = first.customizations.translation_memory_matches
    assert isinstance(match, deepl.TranslationMemoryMatch)
    assert match.translation_memory_id == "tm-1"
    assert match.segment_id == "seg-1"
    assert match.match_score == 87.5
    assert [(r.start, r.end) for r in match.text_ranges] == [
        (0, 11),
        (11, 23),
    ]
    assert isinstance(match.text_ranges[0], deepl.TextRange)
    assert without_ranges.translation_memory_id is None
    assert without_ranges.match_score is None
    assert without_ranges.text_ranges is None
    assert second.customizations.translation_memory_matches == []
    assert third.customizations.translation_memory_matches is None
