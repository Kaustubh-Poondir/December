[![December CI](https://github.com/Kaustubh-Poondir/December/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/Kaustubh-Poondir/December/actions/workflows/ci.yml)
<p align="center">
  <img src="assets/genesis-banner.png" alt="December GENESIS" width="100%">
</p>
# DECEMBER

### Personal Cognitive Intelligence System

**v0.1.0 · GENESIS**

December is a local-first personal AI assistant designed to evolve into an intelligent, reliable, natural, and personalised digital companion.

Built around Qwen3 8B and Ollama, December provides adaptive inference routing, conversation management, context budgeting, personality configuration, and an evaluation framework.

## Design Philosophy

- Local-first intelligence and user control
- Reliability before complexity
- Modular and extensible architecture
- Adaptive inference and natural interaction
- No mandatory cloud subscriptions

## Current Capabilities

- Local LLM inference through Ollama
- Reflex and cognitive inference modes
- Automatic intelligence routing and manual overrides
- Conversation session management
- Context budgeting and history trimming
- Streaming responses and inference diagnostics
- Configurable personality layer
- Evaluation and benchmarking infrastructure

## Architecture

Conceptual overview of the inference pipeline:

```mermaid
flowchart TD
    U[User] --> I[December Interface]
    I --> C[Conversation and Context Management]
    C --> R[Intelligence Router]
    R --> A[Reflex Mode]
    R --> B[Cognitive Mode]
    A --> E[Inference Engine]
    B --> E
    E --> M[Ollama / Qwen3 8B]
    M --> S[Streaming Response]
```

### Intelligence Modes

| Mode | Purpose |
| --- | --- |
| Reflex | Lightweight, straightforward interactions |
| Cognitive | Requests requiring deeper reasoning |
| Automatic | Selects an inference mode based on the request |
| Manual override | Allows explicit selection of an inference mode |

## Project Structure

```text
December/
├── benchmarks/
│   ├── datasets/
│   ├── results/
│   ├── evaluator.py
│   ├── metrics.py
│   └── run_evaluation.py
├── configs/
│   └── settings.json
├── december/
│   ├── conversation/
│   │   ├── context.py
│   │   └── session.py
│   ├── core/
│   │   ├── config.py
│   │   ├── engine.py
│   │   ├── modes.py
│   │   └── router.py
│   └── personality/
│       ├── profile.json
│       └── system_prompt.txt
├── docs/
├── models/
│   └── Modelfile
├── tests/
├── main.py
├── requirements.txt
└── start_december.ps1
```

## Technology Stack

Python · Ollama · Qwen3 8B · Rich · Pytest · Git

## Getting Started

### Prerequisites

- Python
- [Ollama](https://ollama.com/)
- Hardware capable of running Qwen3 8B locally

### Installation (Windows PowerShell)

```powershell
git clone https://github.com/Kaustubh-Poondir/December.git
cd December
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Ensure Ollama is running and the model required by `configs/settings.json` is available. Review `models/Modelfile` for the custom model configuration and adjust local paths and settings for your environment before launching.

### Running December

```powershell
python main.py
```

A Windows PowerShell launcher is also provided. Review its local paths and settings before use:

```powershell
.\start_december.ps1
```

## Testing

```powershell
python -m pytest
```

**GENESIS release baseline: 100 passing automated tests.**

The regression suite covers conversation management, context budgeting, routing, evaluation, and metrics.

## Evaluation and Benchmarking

The `benchmarks/` directory contains structured evaluation datasets, routing and response evaluation, performance statistics, and manual review support.

- [GENESIS baseline documentation](docs/genesis_baseline.md)
- [Evaluation dataset](benchmarks/datasets/genesis_baseline.json)
- [Reviewed baseline results](benchmarks/results/genesis_baseline_reviewed.json)

These resources establish a baseline against which future versions can be evaluated.

## GENESIS — v0.1.0

GENESIS is December's first development milestone. It establishes the engineering foundation for a personal AI assistant rather than attempting to deliver a finished product.

- [Release documentation](docs/genesis_release.md)
- [Source at v0.1.0](https://github.com/Kaustubh-Poondir/December/tree/v0.1.0)

## Roadmap

Planned areas of development:

- Persistent memory
- Voice interaction
- Automation and tool use
- Improved adaptive intelligence
- More natural conversational behaviour
- Expanded evaluation
- Multimodal capabilities
- Deeper personalisation

## Project Status

**Active development · GENESIS v0.1.0**

December is an experimental personal AI system. Future capabilities will be introduced incrementally as the underlying architecture matures.

---

*December — intelligence that grows with its architecture.*
