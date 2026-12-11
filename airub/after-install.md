# airub providers installed

Set your key and pick a model:

    export AIRUB_API_KEY="sk-airub-..."
    hermes --provider airub --model claude-sonnet-5-5
    hermes --provider airub-openai --model gpt-5.5

`airub` serves Claude models over the Anthropic Messages API, so prompt caching
and thinking work as with Anthropic. `airub-openai` serves GPT, Gemini, Grok and
other chat models over the OpenAI-compatible API. Both use the same key. Or run
`hermes model` and choose either provider.

Create an API key at <https://airub.ru>; the connection guide is at
<https://airub.ru/connect> and the API reference at <https://airub.ru/docs>
(both in Russian).
