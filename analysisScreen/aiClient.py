import json
import os
import time
import urllib.error
import urllib.request

# ===================== Settings =====================
# Provider order: try the first one, and if it fails, move to the next
# PROVIDER_ORDER = ["gemini", "groq", "ollama"]
PROVIDER_ORDER = ["groq", "gemini", "ollama"]

# Models per provider (tried in order). Change names if "model not found" appears
MODELS = {
    "gemini": ["gemini-3.5-flash", "gemini-3.8-flash"],
    "groq": ["llama-3.3-70b-versatile", "openai/gpt-oss-20b"],
    "ollama": ["llama3.2"],
}

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
OLLAMA_URL = "http://localhost:11434/v1/chat/completions"

ATTEMPTS = 2          # Number of retries per model on transient errors (503 or 429)
WAIT_SECONDS = 3      # Delay between retries
TIMEOUT = 60          # Max duration for a single request (seconds)
MAX_PRODUCTS = 40     # Max products sent (to keep the prompt small)

# Label shown in the menu: target language requested from the AI
LANGUAGES = {"Français": "French",
             "English": "English",
             "العربية": "Arabic (simple Modern Standard Arabic)",
             "Darija": "Moroccan Darija written in Arabic script (simple words)"}


# ===================== Errors =====================
class AIError(Exception):
    """kind:
    retry    = transient error (busy), retry
    model    = try another model
    provider = provider issue (key, network), record it and move to another provider
    skip     = provider is not configured, skip silently
    """
    def __init__(self, message, kind):
        super().__init__(message)
        self.kind = kind


def _statusError(code, detail):
    detail = " ".join(detail.split())[:160]
    if code in (429, 500, 502, 503, 504):
        return AIError(f"HTTP {code} (busy or rate limit)", "retry")
    if code in (401, 403):
        return AIError(f"HTTP {code} (invalid key or access denied)", "provider")
    if code == 404:
        return AIError(f"HTTP {code} (model not found)", "model")
    if code == 413:
        return AIError(f"HTTP {code} (request too large for the free limit)", "model")
    return AIError(f"HTTP {code} {detail}", "model")


# ===================== Providers =====================
# Gemini (using the google-genai library)
def _callGemini(prompt, model):
    if not os.environ.get("GEMINI_API_KEY"):
        raise AIError("GEMINI_API_KEY not set", "skip")
    try:
        from google import genai
    except ImportError:
        raise AIError("google-genai is not installed", "provider")

    try:
        client = genai.Client()
        response = client.models.generate_content(model=model, contents=prompt)
        return (response.text or "").strip()
    except Exception as e:
        message = str(e).lower()
        if "getaddrinfo" in message or "connecterror" in type(e).__name__.lower():
            raise AIError("no internet connection", "provider")
        if any(w in message for w in ("503", "unavailable", "high demand", "overloaded",
                                      "429", "quota", "resource_exhausted", "timed out", "timeout")):
            raise AIError("busy or rate limit", "retry")
        if "404" in message or "not found" in message:
            raise AIError("model not found", "model")
        if any(w in message for w in ("api key", "401", "403", "permission")):
            raise AIError("invalid key or access denied", "provider")
        raise AIError(str(e)[:160], "model")


# Any OpenAI-compatible provider (Groq, Ollama, etc.) over HTTP
def _callOpenAI(url, key, model, prompt, silentConnection=False, timeout=TIMEOUT):
    body = json.dumps({"model": model,
                       "messages": [{"role": "user", "content": prompt}],
                       "temperature": 0.3}).encode("utf-8")
    headers = {"Content-Type": "application/json", "User-Agent": "gestion-commerciale/1.0"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        raise _statusError(e.code, e.read().decode("utf-8", errors="ignore"))
    except TimeoutError:
        raise AIError("timeout", "retry")
    except urllib.error.URLError as e:
        if isinstance(e.reason, TimeoutError):
            raise AIError("timeout", "retry")
        raise AIError(f"no connection ({e.reason})", "skip" if silentConnection else "provider")
    except (KeyError, IndexError, ValueError):
        raise AIError("unexpected answer format", "model")


def _callGroq(prompt, model):
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        raise AIError("GROQ_API_KEY not set", "skip")
    return _callOpenAI(GROQ_URL, key, model, prompt)


def _callOllama(prompt, model):
    # Local Ollama: skip silently if it is not running
    return _callOpenAI(OLLAMA_URL, None, model, prompt, silentConnection=True, timeout=180)


CALLERS = {"gemini": _callGemini, "groq": _callGroq, "ollama": _callOllama}


# ===================== Fallback chain: retry then alternative =====================
# Returns (success, text or error message)
def askAI(prompt):
    problems = []

    for provider in PROVIDER_ORDER:
        caller = CALLERS.get(provider)
        if caller is None:
            continue

        skipProvider = False
        for model in MODELS.get(provider, []):
            if skipProvider:
                break
            for attempt in range(ATTEMPTS):
                try:
                    text = caller(prompt, model)
                    if not text:
                        raise AIError("empty answer", "retry")
                    return True, _cleanText(text) + f"\n\n[Generated by {provider} / {model}]"
                except AIError as e:
                    if e.kind == "retry" and attempt < ATTEMPTS - 1:
                        time.sleep(WAIT_SECONDS)
                        continue
                    if e.kind != "skip":
                        problems.append(f"{provider}/{model}: {e}")
                    if e.kind in ("provider", "skip"):
                        skipProvider = True
                    break

    return False, _summary(problems)


def _summary(problems):
    if not problems:
        return ("No AI provider is configured. Set GEMINI_API_KEY or GROQ_API_KEY "
                "(or start Ollama), then restart the terminal and the editor.")
    return ("All AI providers failed. Try again in a minute.\n"
            + "\n".join(f"- {p}" for p in problems[-6:]))


# ===================== Prompt =====================
def _pickProducts(products):
    # Highest priority first: below threshold, then highest sales, then highest value
    def priority(p):
        return (p["qty"] <= p["threshold"], p["sold"], p["stock_value"])
    return sorted(products, key=priority, reverse=True)[:MAX_PRODUCTS]


def buildPrompt(report, rulesText, language):
    keys = ("ref", "name", "qty", "threshold", "buy", "sell", "entries", "sold",
            "adjustments", "last_exit", "coverage_days", "stock_value")
    payload = {
        "period_days": report["days"],
        "totals": report["totals"],
        "products": [{k: p[k] for k in keys} for p in _pickProducts(report["products"])],
        "recent_adjustments": report["adjustments"],
    }
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

    return (
        "You are a stock management analyst for a small shop. Currency is DH.\n"
        "Below you get stock and stock-movement data of the last "
        f"{report['days']} days, followed by findings already calculated by the application.\n"
        "Rules:\n"
        "- Use ONLY the numbers provided. Never invent numbers. If the data is not enough, say so.\n"
        "- 'sold' means units that left the stock; 'coverage_days' means how many days the "
        "current stock lasts at the current rhythm (null = no exits, so unknown).\n"
        "- Be concrete: name the products and give quantities.\n"
        "- Plain text only: no markdown, no tables, no asterisks and no # symbols.\n"
        "- At most 350 words, in these numbered sections: "
        "1. Summary  2. Urgent actions  3. What the movements show "
        "(trends, unusual activity, products that never move)  4. Recommendations  "
        "5. Data warnings (missing or too little data).\n"
        f"- Write the answer in {language}. Keep product names and numbers unchanged.\n\n"
        f"DATA (JSON):\n{data}\n\n"
        f"CALCULATED FINDINGS:\n{rulesText}\n")


# Strips markdown symbols
def _cleanText(text):
    lines = []
    for line in text.splitlines():
        line = line.replace("**", "").replace("__", "")
        if line.lstrip().startswith("#"):
            line = line.lstrip("# ").strip()
        if line.lstrip().startswith("* "):
            line = line.replace("* ", "- ", 1)
        lines.append(line)
    return "\n".join(lines).strip()


# ===================== Test =====================
if __name__ == "__main__":
    print("Gemini key set:", bool(os.environ.get("GEMINI_API_KEY")))
    print("Groq key set  :", bool(os.environ.get("GROQ_API_KEY")))
    ok, text = askAI("Reply with one short sentence: hello!")
    print(ok)
    print(text)