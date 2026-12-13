import os
import json
import time
import tempfile
import gateway_app

SENTIMENT_INPUTS = [
    "This product totally changed my morning routine!",
    "Worst customer service ever, I waited 2 hours on hold.",
    "It's okay, nothing special but gets the job done.",
    "Absolutely breathtaking quality and design, worth every penny!",
    "Terrible experience, broke on the very first use.",
    "Decent purchase for the price, shipping was fast.",
    "I am thoroughly disappointed with this purchase.",
    "Exceeded all my expectations! Highly recommended.",
    "Mediocre performance, wouldn't buy again.",
    "Phenomenal support team resolved my issue instantly!"
]

BUG_INPUTS = [
    "def avg(xs): return sum(xs) / len(xs)  # crashes on []",
    "def get_item(lst, idx): return lst[idx]  # IndexError on out of bounds",
    "def parse_int(s): return int(s)  # ValueError on non-numeric string",
    "def divide(a, b): return a / b  # ZeroDivisionError when b == 0",
    "def find_key(d, k): return d[k]  # KeyError if key missing",
    "def head(lst): return lst[0]  # IndexError on empty list",
    "def concat(a, b): return a + b  # TypeError if mixing types",
    "def get_len(x): return len(x)  # TypeError if x is None or int",
    "def pop_item(lst): return lst.pop()  # IndexError on empty list",
    "def access_attr(obj): return obj.val  # AttributeError if obj is None"
]

RESULTS_FILE = "benchmark_results.json"

def recover_partial_results():
    sentiment_runs = []
    bug_runs = []
    try:
        with open(RESULTS_FILE, "r", encoding="utf-8") as f:
            content = f.read()
        
        decoder = json.JSONDecoder()
        pos = 0
        while pos < len(content):
            while pos < len(content) and content[pos] not in "{[":
                pos += 1
            if pos >= len(content):
                break
            try:
                obj, idx = decoder.raw_decode(content, pos)
                if isinstance(obj, dict) and "id" in obj and obj.get("status") == "success":
                    task = obj.get("task")
                    if task == "bug_explanation":
                        if not any(r.get("id") == obj.get("id") for r in bug_runs):
                            bug_runs.append(obj)
                    else:
                        if not any(r.get("id") == obj.get("id") for r in sentiment_runs):
                            sentiment_runs.append(obj)
                pos = idx
            except json.JSONDecodeError:
                pos += 1
    except Exception:
        pass
    return {"sentiment_runs": sentiment_runs, "bug_runs": bug_runs}

def load_existing_results():
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return recover_partial_results()
    return {"sentiment_runs": [], "bug_runs": []}

def save_results(results):
    dir_name = os.path.dirname(RESULTS_FILE) or "."
    temp_fd, temp_path = tempfile.mkstemp(dir=dir_name, text=True)
    try:
        with os.fdopen(temp_fd, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
        os.replace(temp_path, RESULTS_FILE)
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise e

def run_benchmark():
    results = load_existing_results()
    
    if not isinstance(results.get("sentiment_runs"), list):
        results["sentiment_runs"] = []
    if not isinstance(results.get("bug_runs"), list):
        results["bug_runs"] = []

    def is_completed(runs, run_id):
        return any(r.get("id") == run_id and r.get("status") == "success" for r in runs)

    completed_sentiment = sum(1 for r in results["sentiment_runs"] if r.get("status") == "success")
    completed_bugs = sum(1 for r in results["bug_runs"] if r.get("status") == "success")
    
    print(f"Resuming benchmark: {completed_sentiment}/10 sentiment runs, {completed_bugs}/10 bug runs completed successfully.")

    # Run sentiment (easy)
    for i, text in enumerate(SENTIMENT_INPUTS):
        run_id = i + 1
        if is_completed(results["sentiment_runs"], run_id):
            print(f"Sentiment run {run_id}/10 already completed successfully. Skipping.")
            continue

        print(f"Running sentiment run {run_id}/10...")
        try:
            content, metrics = gateway_app.route("easy", f"Reply with one word (positive/negative/neutral): {text}")
            run_data = {
                "id": run_id,
                "task": "sentiment",
                "input": text,
                "output": content,
                "model": metrics["model"],
                "latency": metrics["latency"],
                "token_usage": metrics["token_usage"],
                "estimated_cost": metrics["estimated_cost"],
                "fallback_status": metrics["fallback_status"],
                "status": "success"
            }
        except Exception as exc:
            print(f"Error in sentiment run {run_id}: {exc}")
            run_data = {
                "id": run_id,
                "task": "sentiment",
                "input": text,
                "error": str(exc),
                "status": "error"
            }
        results["sentiment_runs"] = [r for r in results["sentiment_runs"] if r.get("id") != run_id]
        results["sentiment_runs"].append(run_data)
        results["sentiment_runs"].sort(key=lambda r: r.get("id", 0))
        save_results(results)
        time.sleep(1)

    # Run bug explanation (hard)
    for i, code in enumerate(BUG_INPUTS):
        run_id = i + 1
        if is_completed(results["bug_runs"], run_id):
            print(f"Bug explanation run {run_id}/10 already completed successfully. Skipping.")
            continue

        print(f"Running bug explanation run {run_id}/10...")
        try:
            content, metrics = gateway_app.route("hard", f"Explain the bug in this code and suggest a fix:\n{code}")
            run_data = {
                "id": run_id,
                "task": "bug_explanation",
                "input": code,
                "output": content,
                "model": metrics["model"],
                "latency": metrics["latency"],
                "token_usage": metrics["token_usage"],
                "estimated_cost": metrics["estimated_cost"],
                "fallback_status": metrics["fallback_status"],
                "status": "success"
            }
        except Exception as exc:
            print(f"Error in bug explanation run {run_id}: {exc}")
            run_data = {
                "id": run_id,
                "task": "bug_explanation",
                "input": code,
                "error": str(exc),
                "status": "error"
            }
        results["bug_runs"] = [r for r in results["bug_runs"] if r.get("id") != run_id]
        results["bug_runs"].append(run_data)
        results["bug_runs"].sort(key=lambda r: r.get("id", 0))
        save_results(results)
        time.sleep(1)

    print("Benchmark complete. Results saved to", RESULTS_FILE)

if __name__ == "__main__":
    run_benchmark()
