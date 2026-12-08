"""The pieces shared by the compiler and intake providers."""

import pytest

from covered.compiler import CompileMeta, ProviderError
from covered.domain.errors import InvalidInputError
from covered.intake import IntakeMeta, IntakeProviderError
from covered.llm import CallError, CallMeta, use_mock


@pytest.mark.parametrize(
    ("env", "expected"),
    [
        ({}, True),
        ({"ANTHROPIC_API_KEY": " "}, True),
        ({"COVERED_PROVIDER": "mock", "ANTHROPIC_API_KEY": "k"}, True),
        ({"ANTHROPIC_API_KEY": "k"}, False),
        ({"COVERED_PROVIDER": " Anthropic ", "ANTHROPIC_API_KEY": "k"}, False),
    ],
)
def test_use_mock_follows_provider_and_key(env, expected):
    assert use_mock(env) is expected


@pytest.mark.parametrize(
    ("env", "message"),
    [
        ({"COVERED_PROVIDER": "anthropic"}, "requires ANTHROPIC_API_KEY"),
        ({"COVERED_PROVIDER": "openai", "ANTHROPIC_API_KEY": "k"}, "unknown"),
    ],
)
def test_use_mock_rejects_bad_configuration(env, message):
    with pytest.raises(InvalidInputError, match=message):
        use_mock(env)


def test_compiler_and_intake_share_meta_and_error():
    assert issubclass(CompileMeta, CallMeta) and issubclass(IntakeMeta, CallMeta)
    assert issubclass(ProviderError, CallError)
    assert issubclass(IntakeProviderError, CallError)
    meta = IntakeMeta(provider="mock", model="m", prompt_version="v1")
    error = IntakeProviderError("refusal", meta)
    assert (error.message, error.meta, str(error)) == ("refusal", meta, "refusal")
