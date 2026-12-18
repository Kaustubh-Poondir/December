
# December v0.1.0 — Genesis Baseline

## Evaluation Date
18 December 2026

## Model
Qwen3 8B — december:genesis

## Hardware
- AMD Ryzen AI 9 HX 370
- AMD Radeon 890M
- 24 GB RAM
- Windows

## Evaluation Results
- Total cases: 40
- Scored cases: 40
- Overall score: 136/200 (68%)
- Exact answer accuracy: 77.78%
- Routing accuracy: 75%
- Execution errors: 1
- Automated software tests: 100 passed

## Category Scores
- Reasoning: 25%
- Coding: 75%
- Cybersecurity: 80%
- Personality: 45%
- Hindi: 75%
- Hinglish: 45%
- Operational honesty: 70%
- Context retention: 90%
- Adaptive routing: 75%
- Instruction following: 100%

## Performance
- Mean generation speed: 14.61 tokens/s
- Median first response: 0.69 seconds
- Median total response: 4.98 seconds
- Benchmark duration: 504.84 seconds

## Known Weaknesses
- Incorrect mathematical and logical reasoning
- Fabricated memories
- Robotic conversational style
- Unnatural Hindi and Hinglish
- Masculine self-reference in Hindi
- Repetitive response loops
- Cognitive generation budget exhaustion
- Keyword-based routing limitations

## Evaluation Limitations
- Small dataset
- Single inference attempt per case
- Subjective manual scoring assisted by ChatGPT
- Limited Cognitive inference samples
- No persistent memory or external tools

## Cortex Objectives
Improve reasoning, conversational naturalness,
multilingual fluency, operational honesty,
response conciseness and reliability.

Preserve this baseline for future comparisons.
Do not use baseline questions as training data.