\# DECEMBER



\### Personal Cognitive Intelligence System



\*\*Version 0.1.0 · GENESIS\*\*



December is a local-first personal AI assistant designed to evolve into an intelligent, reliable, natural, and personalised digital companion.



Rather than acting as a thin interface over a language model, December is being developed as a modular AI system with its own inference routing, conversation management, context control, personality layer, and evaluation infrastructure.



> \*\*GENESIS\*\* establishes the foundation on which December's future intelligence, memory, automation, voice, and multimodal capabilities will be built.



\---



\## Overview



December currently runs locally using \*\*Qwen3 8B through Ollama\*\* and provides an application layer around the underlying language model.



The system can automatically decide how much inference capability a request requires, maintain conversational context within defined limits, stream responses, apply a consistent personality layer, and evaluate its behaviour through a dedicated benchmarking framework.



The project prioritises reliability and architecture before adding higher-level capabilities.



\## Design Philosophy



December is built around several principles:



\- \*\*Local-first intelligence\*\* — core inference runs locally whenever practical.

\- \*\*Privacy and user control\*\* — personal AI should remain under the user's control.

\- \*\*Reliability before complexity\*\* — foundations are validated before more capabilities are introduced.

\- \*\*Modular architecture\*\* — components should be replaceable and extensible.

\- \*\*Adaptive intelligence\*\* — not every request requires the same inference strategy.

\- \*\*Natural interaction\*\* — the assistant should feel conversational rather than mechanical.

\- \*\*Low operational cost\*\* — the system should not depend on mandatory cloud subscriptions.



\## Current Capabilities



\### Local LLM Inference



December uses \*\*Ollama\*\* to run Qwen3 8B locally.



\### Adaptive Intelligence Routing



Requests can automatically be routed between different inference strategies depending on their requirements.



December currently supports:



\- \*\*Reflex mode\*\* — optimized for lightweight and straightforward interactions.

\- \*\*Cognitive mode\*\* — used when deeper reasoning is appropriate.

\- \*\*Automatic routing\*\* — selects the appropriate mode automatically.

\- \*\*Manual override\*\* — allows explicit control over the inference mode.



\### Conversation Management



December maintains structured conversation sessions and manages the amount of conversation history supplied to the model.



Current functionality includes:



\- Conversation session management

\- Automatic context budgeting

\- Conversation history trimming

\- Streaming responses



\### Personality Layer



Identity and behavioural configuration are separated from the core inference engine, allowing December's interaction style to evolve independently from the underlying model.



\### Evaluation \& Benchmarking



GENESIS includes a dedicated evaluation framework for measuring system behaviour.



The framework includes:



\- Structured evaluation datasets

\- Routing evaluation

\- Response evaluation

\- Performance statistics

\- Manual review support

\- Reproducible baseline results



\---



\## Architecture



December is divided into focused modules rather than being implemented as a single inference script.



```text

December

│

├── benchmarks/

│   ├── datasets/

│   ├── results/

│   ├── evaluator.py

│   ├── metrics.py

│   └── run\_evaluation.py

│

├── configs/

│   └── settings.json

│

├── december/

│   ├── conversation/

│   │   ├── context.py

│   │   └── session.py

│   │

│   ├── core/

│   │   ├── config.py

│   │   ├── engine.py

│   │   ├── modes.py

│   │   └── router.py

│   │

│   └── personality/

│       ├── profile.json

│       └── system\_prompt.txt

│

├── docs/

├── models/

├── tests/

├── main.py

├── requirements.txt

└── start\_december.ps1

```



At a high level:



```text

User

&#x20; │

&#x20; ▼

December Interface

&#x20; │

&#x20; ▼

Conversation / Context Management

&#x20; │

&#x20; ▼

Intelligence Router

&#x20; │

&#x20; ├── Reflex

&#x20; │

&#x20; └── Cognitive

&#x20; │

&#x20; ▼

Inference Engine

&#x20; │

&#x20; ▼

Ollama / Qwen3 8B

&#x20; │

&#x20; ▼

Streaming Response

```



\## Technology Stack



\- \*\*Python\*\*

\- \*\*Ollama\*\*

\- \*\*Qwen3 8B\*\*

\- \*\*Rich\*\*

\- \*\*Pytest\*\*

\- \*\*Git\*\*



\## Getting Started



\### Requirements



Before running December, ensure that you have:



\- Python installed

\- Ollama installed and running

\- A compatible local Qwen3 model available



Clone the repository:



```bash

git clone https://github.com/Kaustubh-Poondir/December.git

cd December

```



Create a virtual environment:



```bash

python -m venv .venv

```



Activate it and install the dependencies:



```bash

pip install -r requirements.txt

```



December's model and runtime configuration can then be adjusted through the project's configuration files.



\## Running December



The main application can be started with:



```bash

python main.py

```



On Windows, the included PowerShell launcher can also be used:



```powershell

.\\start\_december.ps1

```



\## Testing



December GENESIS includes an automated regression test suite covering its core architecture and evaluation infrastructure.



Run the test suite with:



```bash

pytest

```



\*\*GENESIS release status: 100 tests passing.\*\*



\## Evaluation



The benchmarking framework is located under `benchmarks/`.



It is designed to evaluate December independently from the main interactive application and provides a foundation for comparing future versions against the GENESIS baseline.



Baseline documentation and reviewed results are included in the repository.



\## GENESIS — v0.1.0



GENESIS is the first development milestone of December.



Its purpose is not to represent a finished personal assistant. It establishes the engineering foundation required to build one.



GENESIS delivers:



\- Local language-model inference

\- Adaptive intelligence routing

\- Reflex and cognitive modes

\- Manual inference overrides

\- Conversation session management

\- Context budgeting and history trimming

\- Streaming responses

\- Personality configuration

\- Evaluation and benchmarking infrastructure

\- Automated regression testing



Future versions will build on this baseline rather than replacing it with an entirely different architecture.



\## Roadmap



Future development is expected to explore:



\- Persistent memory

\- Voice interaction

\- Automation and tool use

\- Improved adaptive intelligence

\- More natural conversational behaviour

\- Expanded evaluation

\- Multimodal capabilities

\- Deeper personalisation



These capabilities will be introduced incrementally as the underlying architecture matures.



\## Project Status



\*\*Active Development\*\*



Current stable milestone:



`v0.1.0 — GENESIS`



December is an experimental personal AI system and remains under active development.



\---



\*\*December — intelligence that grows with its architecture.\*\*

