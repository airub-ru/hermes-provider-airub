"""airub model providers for Hermes Agent.

Registers two providers on one airub API key:

- ``airub``: Claude models over airub's Anthropic Messages endpoint
  (``https://api.airub.ru/v1/messages``), so Hermes applies Anthropic prompt
  caching and thinking exactly as it does for Anthropic.
- ``airub-openai``: GPT, Gemini, Grok and other chat models over the
  OpenAI-compatible endpoint (``https://api.airub.ru/v1``).

Hermes picks one wire protocol per provider, so the split is by provider.
Credential resolution, ``--provider``, ``hermes doctor`` and the ``/model``
picker auto-wire from the provider registry. This module only declares the two
profiles and splits airub's model list between them.

The plugin makes no network requests of its own. The model list comes from
Hermes' standard ``GET https://api.airub.ru/v1/models`` request, which Hermes
sends with AIRUB_API_KEY; the plugin only filters the ids it gets back. Chat
requests are made by Hermes' own clients. The plugin never reads, stores or
sends the key anywhere, adds no extra headers and reports nothing.
"""

from __future__ import annotations

from urllib.parse import urlparse

from providers import register_provider
from providers.base import ProviderProfile

__version__ = "0.1.0"

CLAUDE_PROVIDER_ID = "airub"
OPENAI_PROVIDER_ID = "airub-openai"
API_KEY_ENV = "AIRUB_API_KEY"

API_HOST = "api.airub.ru"
# The Anthropic SDK appends /v1/messages to this.
ANTHROPIC_BASE_URL = "https://api.airub.ru"
OPENAI_BASE_URL = "https://api.airub.ru/v1"
# Authenticated model list (OpenAI format). The Claude profile names it
# explicitly because its base URL has no /v1.
MODELS_URL = "https://api.airub.ru/v1/models"
SIGNUP_URL = "https://airub.ru"

CLAUDE_PREFIX = "claude-"
# Image, video and embedding models are not chat models; Hermes needs tools.
EXCLUDED_MARKERS = ("image", "banana", "video", "veo", "vidu", "embed")
# Served only over the OpenAI Responses API (/v1/responses), not over
# Chat Completions, so the OpenAI-compatible profile cannot call them.
RESPONSES_ONLY_IDS = frozenset({"gpt-5.4", "gpt-5.5-pro", "gpt-5-mini", "gpt-5-nano"})


def is_claude(model_id: str) -> bool:
    return model_id.lower().startswith(CLAUDE_PREFIX)


def listed_in_picker(model_id: object, *, claude: bool) -> bool:
    """True for a chat model id of the requested side (Claude or not)."""
    if not isinstance(model_id, str) or not model_id or any(c.isspace() for c in model_id):
        return False
    lowered = model_id.lower()
    if lowered in RESPONSES_ONLY_IDS or any(marker in lowered for marker in EXCLUDED_MARKERS):
        return False
    return is_claude(lowered) == claude


def picker_models(ids: list, *, claude: bool) -> list[str]:
    """One side's ids, sorted (case-insensitive), without duplicates."""
    return sorted({model for model in ids if listed_in_picker(model, claude=claude)}, key=str.lower)


class AirubProfile(ProviderProfile):
    """Splits airub's model list: Claude on the Anthropic-wire profile, the rest on the OpenAI wire."""

    def _lists_claude(self) -> bool:
        return self.api_mode == "anthropic_messages"

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        """This profile's chat models from Hermes' standard /v1/models request.

        A ``base_url`` on another host means the user set a custom endpoint
        (``model.base_url``); its catalog is returned unfiltered. ``None``
        (no key yet, network error, nothing for this side) makes Hermes show
        ``fallback_models``.
        """
        ids = super().fetch_models(api_key=api_key, base_url=base_url, timeout=timeout)
        caller_base = (base_url or "").strip()
        if caller_base and (urlparse(caller_base).hostname or "").lower() != API_HOST:
            return ids
        if not ids:
            return None
        return picker_models(ids, claude=self._lists_claude()) or None


airub = AirubProfile(
    name=CLAUDE_PROVIDER_ID,
    display_name="airub",
    description="airub Claude models (Anthropic Messages API)",
    signup_url=SIGNUP_URL,
    env_vars=(API_KEY_ENV,),
    base_url=ANTHROPIC_BASE_URL,
    models_url=MODELS_URL,
    auth_type="api_key",
    api_mode="anthropic_messages",
    # Small Claude model for compression, titles and other side tasks.
    default_aux_model="claude-haiku-5-5",
    # Shown when the live list is unavailable (no key yet, network error).
    fallback_models=(
        "claude-sonnet-5-5",
        "claude-opus-5-5",
        "claude-haiku-5-5",
        "claude-fable-5-2",
        "claude-opus-5",
        "claude-sonnet-5",
    ),
)

airub_openai = AirubProfile(
    name=OPENAI_PROVIDER_ID,
    display_name="airub (OpenAI-compatible)",
    description="airub GPT, Gemini, Grok and other chat models (OpenAI-compatible)",
    signup_url=SIGNUP_URL,
    env_vars=(API_KEY_ENV,),
    base_url=OPENAI_BASE_URL,
    auth_type="api_key",
    api_mode="chat_completions",
    # Small model for compression, titles and other side tasks.
    default_aux_model="gpt-5.4-mini",
    # Shown when the live list is unavailable (no key yet, network error).
    fallback_models=(
        "gpt-5.5",
        "gpt-5.4-mini",
        "gpt-5.6-terra",
        "gpt-5.6-sol",
        "gpt-6-sol",
        "gpt-6.2-sol",
        "gpt-6.2-astra",
        "gemini-4-argon",
        "grok-4.7",
    ),
)

register_provider(airub)
register_provider(airub_openai)
