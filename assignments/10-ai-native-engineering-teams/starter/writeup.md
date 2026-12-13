# Week 10 Assignment — AI-Native Teams: Gateway, Routing & Cost

## 1. Routing & Fallback Configuration
- **Easy Task (Sentiment Classification):** Routed to `gemini/gemini-3.5-flash-lite` (optimized for ultra-low latency and minimal cost).
- **Hard Task (Bug Explanation):** Routed to `gemini/gemini-3.8-flash` (advanced reasoning and code analysis).
- **Fallback Model:** `gemini/gemini-3.5-flash-lite`. Automatically invoked on primary provider errors, service overload (HTTP 503), or timeouts, protected by anti-infinite-loop guards (`fallback_status` tracking).
- **Environment Security:** API keys (`GEMINI_API_KEY` or `GOOGLE_API_KEY`) are managed strictly through environment variables and never hardcoded or committed.

---

## 2. Benchmark Execution Results & Request Statistics
Based on the generated `benchmark_results.json`:
- **Total Successful Requests:** 20 / 20 (10 sentiment runs, 10 bug explanation runs).
- **Route 1 (Sentiment / Easy Task):**
  - **Primary Model Successes:** 10 / 10 (`gemini/gemini-3.5-flash-lite`)
  - **Fallback Count:** 0
  - **Average Latency:** ~0.64 seconds per request.
  - **Average Token Usage:** ~22.1 prompt tokens, ~1.0 completion token (~23.1 total tokens).
  - **Average Estimated Cost:** ~$0.000009 per request.
- **Route 2 (Bug Explanation / Hard Task):**
  - **Primary Model Successes:** 1 / 10 (`gemini/gemini-3.8-flash`)
  - **Fallback Count:** 9 / 10 (`gemini/gemini-3.5-flash-lite` fallback due to primary model failures/timeouts)
  - **Primary Model 503 Errors & Timeouts:** During benchmark execution under heavy service load, `gemini/gemini-3.8-flash` encountered HTTP 503 Service Unavailable errors and request timeouts (>60s), which successfully triggered the gateway's automated fallback handler.
  - **Fallback Latency vs. End-to-End Latency:** 
    - Successful primary execution (`gemini/gemini-3.8-flash`) recorded an end-to-end latency of **18.34s** due to deep multi-step reasoning.
    - Fallback executions recorded a primary failure time before switching, followed by fallback response latency averaging **~1.45s**. Total end-to-end user-facing latency during fallbacks included the initial timeout/error duration followed by the fast fallback response.
  - **Bug Route Averages (Overall):** Average recorded latency ~3.20s (skewed by 18.34s primary success; ~1.51s excluding primary), average token usage ~387.8 total tokens (32.2 prompt, 355.6 completion), average estimated cost ~$0.001178 per request.

---

## 3. Pricing & Projected Cost Savings Analysis
- **Verified Pricing Baseline:**
  - `gemini/gemini-3.5-flash-lite`: ~$0.075 / million input tokens, ~$0.30 / million output tokens.
  - `gemini/gemini-3.8-flash`: Premium reasoning tier pricing.
- **Projected Cost Savings & Assumptions:**
  - *Assumptions:* Assuming a production workload distribution of 80% lightweight classification tasks and 20% complex reasoning/debugging tasks.
  - *Analysis:* Routing 80% of traffic to `gemini/gemini-3.5-flash-lite` instead of routing 100% of traffic to premium frontier/reasoning models achieves an estimated **70% to 85% reduction in total infrastructure API costs**. Task-aware routing prevents over-provisioning expensive models for simple tasks while maintaining robust fallback protection during service degradation.

---

## 4. Limitations & Edge Cases
- **Service Availability & Rate Limits:** High-concurrency or heavy reasoning calls on frontier models (`gemini/gemini-3.8-flash`) can encounter intermittent HTTP 503 Service Unavailable errors or gateway timeouts.
- **Fallback Fidelity Tradeoff:** While fallback to `gemini/gemini-3.5-flash-lite` maintains 100% system availability and prevents user-facing errors, lightweight fallback models produce less exhaustive multi-step reasoning outputs for complex code debugging compared to primary reasoning models.
- **Telemetry Granularity:** Cost estimation relies on LiteLLM provider cost tables; exact micro-billing may vary slightly based on dynamic cache hits and provider billing updates.

---

## 5. Learning Reflection
Treating model calls as core system infrastructure rather than ad-hoc API calls transforms AI application engineering into a disciplined exercise in distributed systems resilience. Centralizing telemetry, error handling, and routing policies through a single gateway choke point (`call_model`) allows engineering teams to observe performance regressions, control costs, and enforce automated fallbacks without modifying business logic. Ultimately, task-aware routing harmonizes economic constraints with output quality, proving that reliable AI-native applications require both architectural boundaries and graceful degradation strategies.
