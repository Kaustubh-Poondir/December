# DECEMBER
### Personal Cognitive Intelligence System

**Version:** 0.1.0  
**Codename:** GENESIS

## About December

December is a personal AI assistant that I'm building from the ground up. The idea behind this project is to create something that goes beyond a conventional chatbot.

I've always liked the idea of having an intelligent assistant that understands me, helps me with everyday tasks, assists me with technical problems and is also someone I can have a normal conversation with.

Taking inspiration from JARVIS, I want December to eventually become an assistant that feels less like a piece of software I'm operating and more like a reliable digital companion.

I'm building her one step at a time, starting with a local language model and gradually introducing more advanced capabilities.

## Why I'm Building This

Apart from wanting a personal AI assistant of my own, I also want to understand what actually goes into building an intelligent system.

This project gives me an opportunity to explore language models, fine-tuning, software architecture, cybersecurity, automation, memory systems and human-AI interaction through practical implementation.

Another important goal is to make December as affordable and independent as possible. I want her to run primarily on my own hardware without relying on expensive cloud services or recurring subscriptions.

## My Approach

There are a few principles I want to follow throughout development:

- Keep the system local-first and privacy-conscious.
- Make the most of the hardware I already own.
- Prefer free and open-source technologies wherever possible.
- Build a reliable foundation before introducing complex features.
- Keep the architecture modular so individual components can evolve independently.
- Make conversations feel natural rather than scripted.
- Measure improvements through actual testing instead of assumptions.

I'm not trying to build everything at once. Each version will introduce a specific set of capabilities while improving upon the previous one.

## v0.1.0 — Genesis

Genesis is the first major milestone of this project.

For this version, I focused on establishing the underlying intelligence and software architecture rather than immediately jumping into voice interaction, automation or computer control.

December currently runs on Qwen3 8B through Ollama, with a customised identity and a Python-based intelligence engine.

### What I've Implemented So Far

- Fully local LLM inference through Ollama.
- Custom identity and personality configuration.
- Reflex and Cognitive intelligence modes.
- Automatic complexity-based intelligence routing.
- Manual intelligence mode overrides.
- Conversation session management.
- Automatic context budgeting and history trimming.
- Streaming responses through a terminal interface.
- Error recovery and conversation rollback.
- Inference and performance diagnostics.
- A dedicated evaluation and benchmarking framework.
- 100 automated regression tests.

### Intelligence Modes

I designed December around two intelligence modes:

**Reflex Mode**

Intended for everyday conversations, straightforward questions and tasks that don't require extensive reasoning. The focus here is responsiveness.

**Cognitive Mode**

Intended for more complex problems involving reasoning, coding, debugging and technical analysis.

December can automatically select between these modes based on the estimated complexity of a request. I can also override this selection manually whenever necessary.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and intelligence architecture |
| Ollama | Local model deployment and inference |
| Qwen3 8B | Base language model |
| Rich | Terminal interface |
| Pytest | Automated testing |
| Git | Version control |

## My Development Setup

I'm currently developing and running December on my personal laptop.

| Component | Specification |
|---|---|
| Laptop | ASUS Vivobook S 14 M5406WA |
| Processor | AMD Ryzen AI 9 HX 370 |
| Graphics | AMD Radeon 890M |
| Memory | 24 GB RAM |
| Operating System | Windows |

At this stage, I'm not using a dedicated external GPU or paid cloud infrastructure. Part of the challenge is seeing how far I can take this project using the resources I already have.

## Running December

Make sure Ollama is running and the `december:genesis` model is available.

From the project directory, activate the Python virtual environment and launch the application:

    .\.venv\Scripts\Activate.ps1
    python main.py

Alternatively, use the startup script:

    .\start_december.ps1

## Available Commands

| Command | Description |
|---|---|
| /auto | Enable automatic intelligence routing |
| /reflex | Switch to Reflex Mode |
| /cognitive | Switch to Cognitive Mode |
| /route | Inspect the last routing decision |
| /status | Display system and inference diagnostics |
| /session | Display conversation statistics |
| /context | Inspect context usage |
| /clear | Clear the current conversation |
| /new | Start a new conversation session |
| /help | Display available commands |
| /exit | Close December |

## Testing and Evaluation

I want to be able to measure December's progress objectively as the project evolves.

For that reason, I've implemented automated regression tests alongside a separate intelligence evaluation framework.

To run the automated tests:

    python -m pytest -q

To run the intelligence benchmark:

    python -m benchmarks.run_evaluation

The Genesis evaluation consists of 40 cases covering reasoning, coding, cybersecurity, personality, Hindi, Hinglish, operational honesty, context retention, adaptive routing and instruction following.

I've documented the baseline results in [docs/genesis_baseline.md](docs/genesis_baseline.md).

These results will serve as a reference when I begin fine-tuning December in the next development phase.

## Development Roadmap

| Version | Codename | Objective |
|---|---|---|
| v0.1 | Genesis | Establish the intelligence foundation |
| v0.2 | Cortex | Fine-tuning and intelligence refinement |
| v0.3 | Nexus | Agent intelligence and tool integration |
| v0.4 | Control | Computer control and automation |
| v0.5 | Recall | Persistent and personalised memory |
| v0.6 | Sentinel | Cybersecurity capabilities |
| v0.7 | Echo | Voice interaction and speech intelligence |
| v0.8 | Vision | Visual and screen understanding |
| v0.9 | Initiative | Proactive assistance |
| v0.10 | Connect | Cross-device communication |
| v1.0 | December | Integrated personal AI assistant |

This roadmap isn't set in stone. I'll continue refining it as I learn more, encounter limitations and discover new possibilities.

## Current Limitations

December is still in the early stages of development, and there is a considerable amount of work left to do.

Her reasoning can be inconsistent, conversations sometimes feel robotic, and responses can become repetitive. Hindi and Hinglish conversations also need improvement, particularly in terms of fluency and naturalness.

Persistent memory, voice interaction, computer control, external tool execution and proactive assistance have not been implemented yet.

I'm aware of these limitations, and rather than rushing to fix everything at once, I've documented them so I can address them systematically in future versions.

## A Personal Note

December is more than just another programming project for me. It's something I want to build, experiment with and improve over time.

I don't expect her to be perfect from the beginning. There will be bugs, failed experiments, architectural changes and plenty of things I'll have to learn along the way.

That's part of what makes this project interesting to me.

Genesis is only the beginning.

---

*Project December — Started in December 2026.*

*Built one step at a time.*