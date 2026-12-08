"""Pick the intake provider from the environment (same switch as the compiler).

The model is `COVERED_INTAKE_MODEL` (default `claude-haiku-5-5`), separate from
the compiler's `COVERED_MODEL`: reading a sentence is a much smaller task.
"""

import os
from collections.abc import Mapping

from covered.intake.anthropic_provider import MODEL_ENV, AnthropicIntakeProvider
from covered.intake.mock_provider import MockIntakeProvider
from covered.intake.result import IntakeProvider
from covered.llm import use_mock


def get_intake_provider(env: Mapping[str, str] | None = None) -> IntakeProvider:
    env = os.environ if env is None else env
    if use_mock(env):
        return MockIntakeProvider()
    return AnthropicIntakeProvider(
        model=env.get(MODEL_ENV) or None, api_key=env["ANTHROPIC_API_KEY"]
    )
