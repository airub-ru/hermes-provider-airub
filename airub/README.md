# hermes-provider-airub

[airub](https://airub.ru) model providers for
[Hermes Agent](https://github.com/NousResearch/hermes-agent).

airub is an API gateway available from Russia: one API key for GPT, Claude, Gemini, Grok
and other models, paid in roubles (card, SBP, bank transfer for companies). Hermes speaks
one wire protocol per provider, so this plugin registers two providers on the same key:

| Provider | Models | Wire protocol | Endpoint |
|---|---|---|---|
| `airub` | Claude (`claude-*`) | Anthropic Messages API | `https://api.airub.ru/v1/messages` |
| `airub-openai` | GPT, Gemini, Grok and other chat models | OpenAI-compatible Chat Completions | `https://api.airub.ru/v1` |

Claude goes over the Anthropic protocol so Hermes applies Anthropic prompt caching
(cache breakpoints) and thinking (`agent.reasoning_effort`) exactly as it does for
Anthropic itself.

The plugin registers these two model providers and nothing else: no tools, hooks,
middleware, commands, background threads or processes. Hermes core files are not
touched.

Maintained by airub.

## Connect

Requires Hermes 0.21.6 or later and an airub API key (`sk-airub-...`) from
[airub.ru](https://airub.ru). The plugin has no dependencies.

```sh
hermes plugins install airub
export AIRUB_API_KEY="sk-airub-..."
hermes --provider airub --model claude-sonnet-5-5
hermes --provider airub-openai --model gpt-5.5
```

Or run `hermes model`, choose **airub** or **airub (OpenAI-compatible)** and paste the key
when asked.

## Models

The `/model` pickers are built from your account's model list (`GET /v1/models`): Claude
models under `airub`, the other chat models under `airub-openai`. Image, video and
embedding models are left out, and so are the models airub serves only over the OpenAI
Responses API (`gpt-5.4`, `gpt-5.5-pro`, `gpt-5-mini`, `gpt-5-nano`), which the
Chat Completions profile cannot call. When the list is unavailable (no key yet, network
error), Hermes shows these:

| Provider | Models |
|---|---|
| `airub` | `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-haiku-5-5`, `claude-fable-5-2`, `claude-opus-5`, `claude-sonnet-5` |
| `airub-openai` | `gpt-5.5`, `gpt-5.4-mini`, `gpt-5.6-terra`, `gpt-5.6-sol`, `gpt-6-sol`, `gpt-6.2-sol`, `gpt-6.2-astra`, `gemini-4-argon`, `grok-4.7` |

Side tasks (compression, titles) use `claude-haiku-5-5` on `airub` and `gpt-5.4-mini` on
`airub-openai`. The full model list and model pages are at
[airub.ru/models](https://airub.ru/models).

## Configuration

| Variable | Purpose |
|---|---|
| `AIRUB_API_KEY` | API key (required), shared by both providers |
| `AIRUB_BASE_URL` | Address for `airub`, default `https://api.airub.ru` |
| `AIRUB_OPENAI_BASE_URL` | Address for `airub-openai`, default `https://api.airub.ru/v1` |

### Servers that cannot reach api.airub.ru

Some servers outside Russia cannot open `https://api.airub.ru`. airub has a second address
for them, `https://eu.airub.ru`: the same API, key and models.

`hermes model` picks the address for you (Hermes 0.23.6 or later). When you choose an airub provider and no address
is saved yet, the plugin checks whether `api.airub.ru` answers. If it does not and
`eu.airub.ru` does, the plugin says so and saves the second address in the two variables
above. An address you set yourself is never changed, and you can type another one at the
`Base URL` prompt. If `api.airub.ru` stops answering later, run `hermes model` again. To go
back to the first address, type it at the same prompt.

## Scope

Prompts, tool definitions and results, attached images and the model-list request go to
`https://api.airub.ru`, or to `https://eu.airub.ru` when that address is in use
(`/v1/messages`, `/v1/chat/completions`, `/v1/models`), through Hermes' own clients, with
the key Hermes reads. Usage is billed to your airub account.

The plugin itself makes one kind of network request: the address check during
`hermes model`, up to three `GET /v1/models` requests to airub without the key or any other
data. It saves the result through Hermes in `~/.hermes/.env` (the two address variables)
and touches no other files. It adds no headers to Hermes' requests, sends no telemetry,
stores no credentials and does not update itself. Update it
with `hermes plugins update airub`.

## Links

- Connection guide: [airub.ru/connect](https://airub.ru/connect) (in Russian)
- API reference: [airub.ru/docs](https://airub.ru/docs) (in Russian)

MIT license.
