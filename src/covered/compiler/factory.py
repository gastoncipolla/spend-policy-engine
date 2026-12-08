"""Pick the compilation provider from the environment (SPEC §5.1, `covered.llm.use_mock`)."""

import os
from collections.abc import Mapping

from covered.compiler.anthropic_provider import AnthropicProvider
from covered.compiler.mock_provider import MockProvider
from covered.compiler.result import Provider
from covered.llm import use_mock


def get_provider(env: Mapping[str, str] | None = None) -> Provider:
    env = os.environ if env is None else env
    if use_mock(env):
        return MockProvider()
    return AnthropicProvider(
        model=env.get("COVERED_MODEL") or None, api_key=env["ANTHROPIC_API_KEY"]
    )
