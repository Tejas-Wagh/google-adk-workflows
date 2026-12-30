# ADK Workflows

Three small workflows built with Google's
[Agent Development Kit](https://adk.dev) (ADK). In a workflow, your code decides
which agent runs next, not a model. That makes it easier to predict and to test.

| Workflow | What it shows | Example | Gemini key |
| --- | --- | --- | --- |
| [sequential](sequential/agent.py) | One after the other | Write a blog post, review it, improve it | Free |
| [loop](loop/agent.py) | Repeat until it is good | Improve a product description until it is approved | Free |
| [parallel](parallel/agent.py) | At the same time | Two advisors plan a PC, a third puts it together | With billing |

## The three shapes

**Sequential**

```mermaid
graph LR
    START --> writer --> reviewer --> editor
```

**Loop**

```mermaid
graph LR
    START --> start --> writer --> reviewer --> check
    check -- improve --> editor --> reviewer
    check -- done --> show_result
```

**Parallel**

```mermaid
graph LR
    START --> save_request
    save_request --> cpu_advisor --> join
    save_request --> gpu_advisor --> join
    join --> builder
```

## Setup

You need [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Copy the example file, then add your
[Gemini key](https://aistudio.google.com/apikey) to `.env`. Git ignores that
file, so your key stays on your computer.

```bash
cp .env.example .env
```

`parallel` uses Google Search for current prices, which needs a key with billing
turned on. To try it with a free key, change `TOOLS` in
[parallel/agent.py](parallel/agent.py). The prices are then out of date.

## Run it

Start ADK's chat page:

```bash
uv run adk web
```

Open <http://127.0.0.1:8000> and choose a workflow. The page shows the answer of
every step. You can also use the terminal:

```bash
uv run adk run sequential
```

Something to try with each:

- `sequential`: Why houseplants die
- `loop`: A backpack made from old sails
- `parallel`: A quiet PC for video editing, 90,000 rupees

## How the steps pass on their work

| | How | Example |
| --- | --- | --- |
| To the next step | It gets the answer of the step before as its message | The reviewer gets the post |
| To a later step | Save it with `output_key`, then write `{name}` in the instruction | The editor uses `{post}` |
| From several steps at once | A `JoinNode` waits for all of them and passes on their answers together | The builder gets both suggestions |

## Worth remembering

- **`{name}` works only in `instruction`.** In a `description`, it stays as it is
  and the agent never sees the text.
- **Let a model judge, and let code decide.** The reviewer in the loop answers yes
  or no. The code counts the rounds, so the loop always ends.
- **A reviewer can push the editor into making things up.** Asked for a clearer
  benefit, a small model claimed that the backpack keeps things dry, although its
  instruction says not to invent anything. Check the facts before you use a text.
- **Saved values last for the whole chat.** Reset a counter at the start of every
  message.
- **Older style:** many tutorials use `SequentialAgent`, `LoopAgent` and
  `ParallelAgent`. ADK 2 replaced them with `Workflow`, and they will be removed.
- **Models are retired.** When one stops working, look for its replacement in
  [Google's list](https://ai.google.dev/gemini-api/docs/deprecations).
