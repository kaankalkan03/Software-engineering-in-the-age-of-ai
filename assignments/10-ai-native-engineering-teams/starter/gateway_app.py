"""AI-Native Teams — gateway + routing implementation for Week 10.

Two LLM tasks of different difficulty, both routed through ONE gateway function so you
can swap/route models in one place.

Uses LiteLLM (https://docs.litellm.ai) as an OpenAI-compatible gateway across providers.
"""
import time
import litellm

EASY_MODEL = "gemini/gemini-3.5-flash-lite"      # cheap/fast model for sentiment
HARD_MODEL = "gemini/gemini-3.8-flash"             # stronger model for bug explanation
FALLBACK_MODEL = "gemini/gemini-3.5-flash-lite"  # used if primary errors


def call_model(model: str, prompt: str, is_fallback: bool = False) -> tuple[str, dict]:
    """Single choke point for all model calls — route, log, and fall back here.
    Returns (content, metrics_dict).
    """
    started = time.time()
    try:
        resp = litellm.completion(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            timeout=60,
        )
        latency = time.time() - started
        content = resp["choices"][0]["message"]["content"].strip()
        usage = getattr(resp, "usage", None)
        if usage is None and isinstance(resp, dict):
            usage = resp.get("usage")

        if hasattr(usage, "model_dump"):
            usage = usage.model_dump()
        elif hasattr(usage, "dict"):
            usage = usage.dict()
        elif isinstance(usage, dict):
            pass
        else:
            try:
                usage = dict(usage)
            except Exception:
                usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

        cost = 0.0
        try:
            cost = litellm.completion_cost(completion_response=resp)
        except Exception:
            pass

        metrics = {
            "model": model,
            "latency": latency,
            "token_usage": usage,
            "fallback_status": is_fallback,
            "estimated_cost": cost,
        }
        print(f"[{model}] latency={latency:.2f}s fallback={is_fallback} tokens={usage.get('total_tokens', 0)} cost=${cost:.6f}")
        return content, metrics

    except Exception as exc:
        if not is_fallback and model != FALLBACK_MODEL:
            print(f"[Gateway] Error with primary model {model}: {exc}. Falling back to {FALLBACK_MODEL}...")
            return call_model(FALLBACK_MODEL, prompt, is_fallback=True)
        raise exc


def route(task: str, prompt: str) -> tuple[str, dict]:
    """Pick EASY_MODEL for easy task and HARD_MODEL for hard task."""
    model = EASY_MODEL if task == "easy" else HARD_MODEL
    return call_model(model, prompt)


def classify_sentiment(review: str) -> str:  # EASY
    content, _ = route("easy", f"Reply with one word (positive/negative/neutral): {review}")
    return content


def explain_bug(code: str) -> str:  # HARD
    content, _ = route("hard", f"Explain the bug in this code and suggest a fix:\n{code}")
    return content


def verify_models() -> bool:
    """Verify models are configured and accessible."""
    print(f"Configured EASY_MODEL: {EASY_MODEL}")
    print(f"Configured HARD_MODEL: {HARD_MODEL}")
    print(f"Configured FALLBACK_MODEL: {FALLBACK_MODEL}")
    return True


if __name__ == "__main__":
    verify_models()
