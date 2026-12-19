import json
import os

PROVIDER = "gemini"
GEMINI_MODEL = "gemini-3.5-flash"        # Change this if you see "model not found"

# Menu label: language to ask the AI to use
LANGUAGES = {"Français": "French",
             "English": "English",
             "العربية": "Arabic (simple Modern Standard Arabic)",
             "Darija": "Moroccan Darija written in Arabic script (simple words)"}


def buildPrompt(report, rulesText, language):
    keys = ("ref", "name", "category", "qty", "threshold", "buy", "sell", "entries", "sold",
            "adjustments", "last_exit", "avg_daily", "coverage_days", "stock_value")
    payload = {
        "period_days": report["days"],
        "totals": report["totals"],
        "products": [{k: p[k] for k in keys} for p in report["products"][:80]],
        "recent_adjustments": report["adjustments"],
    }
    data = json.dumps(payload, ensure_ascii=False)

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


# Return (success, text or error message)
def askAI(prompt):
    if PROVIDER == "gemini":
        return _askGemini(prompt)
    return False, f"Unknown AI provider: {PROVIDER}"


def _askGemini(prompt):
    if not os.environ.get("GEMINI_API_KEY"):
        return False, "GEMINI_API_KEY not found. Set it with setx, then restart the terminal and VS Code."
    try:
        from google import genai
        client = genai.Client()
        response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        text = (response.text or "").strip()
        if not text:
            return False, "The AI returned an empty answer. Try again."
        return True, _cleanText(text)
    except ImportError:
        return False, "The google-genai package is missing. Run: python -m pip install -U google-genai"
    except Exception as e:
        return False, _friendlyError(e)


# Turn technical errors into clear messages
def _friendlyError(error):
    message = str(error).lower()
    if "getaddrinfo" in message or "connecterror" in type(error).__name__.lower() or "connection" in message:
        return "No internet connection (or DNS problem). Check your network and try again."
    if "429" in message or "quota" in message or "rate" in message:
        return "Too many requests (free limit reached). Wait a minute and try again."
    if "api key" in message or "401" in message or "403" in message or "permission" in message:
        return "The API key is not valid. Check GEMINI_API_KEY."
    if "404" in message or "not found" in message:
        return f"The model '{GEMINI_MODEL}' was not found. Change GEMINI_MODEL in aiClient.py."
    return f"AI error: {error}"


# Remove markdown symbols except links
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



if __name__ == "__main__":
    from analysisScreen.analysisDb import AnalysisDb
    from analysisScreen.insights import buildInsights, insightsToText
    report = AnalysisDb().getReport(90)
    rules = insightsToText(report, buildInsights(report))
    ok, text = askAI(buildPrompt(report, rules, "French"))
    print(ok)
    print(text)