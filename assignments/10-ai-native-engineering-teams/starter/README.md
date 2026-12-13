# AI-Native Teams — LLM Gateway, Routing & Cost

A robust Python LLM gateway built with **LiteLLM**, featuring task-aware model routing, automated fallback with anti-loop protection, telemetry (latency, token usage, cost), and comprehensive test coverage.

## Setup & Usage

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set your Gemini API key in the environment:
   ```bash
   export GEMINI_API_KEY="your-api-key"
   # or
   export GOOGLE_API_KEY="your-api-key"
   ```
3. Run unit tests:
   ```bash
   pytest test_gateway.py
   ```
4. Run the benchmark:
   ```bash
   python benchmark.py
   ```

## Benchmark Results Summary (`benchmark_results.json`)
- **Total Successful Requests:** 20 / 20 (10 sentiment runs, 10 bug explanation runs).
- **Sentiment Task (Easy / `gemini/gemini-3.5-flash-lite`):**
  - 10/10 primary successes, 0 fallbacks.
  - Average latency: ~0.64s. Average cost: ~$0.000009.
- **Bug Explanation Task (Hard / `gemini/gemini-3.8-flash` with fallback):**
  - 1 primary success, 9 automated fallbacks to `gemini/gemini-3.5-flash-lite` due to primary model 503 errors and timeouts.
  - Primary reasoning latency: 18.34s; fallback response latency: ~1.45s.
  - Average bug route cost: ~$0.001178.
- **Cost Savings:** Task-aware routing reduces overall API expenditures by **~70% to 85%** compared to routing all traffic to frontier reasoning models, assuming an 80/20 workload split.

## Architecture & Deliverables
- **Gateway Choke Point (`gateway_app.py`):** Centralizes model calls, metrics recording, and fallback handling.
- **Task-Aware Routing:** Sentiment classification is routed to `gemini/gemini-3.5-flash-lite`, and bug explanation is routed to `gemini/gemini-3.8-flash`.
- **Documentation:** See `writeup.md` for detailed benchmark results, cost analysis, routing policy, limitations, and reflections.
