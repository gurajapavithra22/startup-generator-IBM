import os
import json
from flask import Flask, render_template, request, jsonify
from ibm_watsonx_ai import APIClient, Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

app = Flask(__name__)

# ── IBM watsonx.ai configuration ────────────────────────────────────────────
IBM_API_KEY   = os.environ.get("IBM_API_KEY",   "Bboebxk3u12L31MqYaEBaJp08l8GiepMKmeB-6r2PCIw")
IBM_PROJECT_ID = os.environ.get("IBM_PROJECT_ID", "65116362-ee26-4c46-aa1f-fdb7e8009d70")
IBM_ENDPOINT  = os.environ.get("IBM_ENDPOINT",  "https://us-south.ml.cloud.ibm.com")
MODEL_ID      = "ibm/granite-8b-code-instruct"


def get_model() -> ModelInference:
    """Initialise and return a watsonx.ai ModelInference instance."""
    credentials = Credentials(
        url=IBM_ENDPOINT,
        api_key=IBM_API_KEY,
    )
    client = APIClient(credentials=credentials, project_id=IBM_PROJECT_ID)
    params = {
        GenParams.MAX_NEW_TOKENS: 1024,
        GenParams.MIN_NEW_TOKENS: 100,
        GenParams.TEMPERATURE:    0.85,
        GenParams.TOP_P:          0.9,
        GenParams.TOP_K:          50,
        GenParams.REPETITION_PENALTY: 1.1,
    }
    return ModelInference(
        model_id=MODEL_ID,
        params=params,
        credentials=credentials,
        project_id=IBM_PROJECT_ID,
    )


def build_prompt(industry: str, problem: str, audience: str, budget: str) -> str:
    """Construct the structured prompt sent to Granite."""
    return f"""You are an expert startup advisor and business strategist.
Generate a detailed, creative, and realistic startup idea based on the inputs below.
Respond ONLY with a valid JSON object — no markdown fences, no explanation, no extra text.

Inputs:
- Industry: {industry}
- Problem to solve: {problem}
- Target audience: {audience}
- Budget range: {budget}

Return a JSON object with exactly these keys:
{{
  "startup_name": "catchy name",
  "tagline": "one-sentence value proposition",
  "problem_statement": "clear description of the problem",
  "solution": "detailed solution description",
  "key_features": ["feature 1", "feature 2", "feature 3", "feature 4", "feature 5"],
  "target_market": "description of target market and size",
  "revenue_model": "how the startup makes money",
  "tech_stack": ["tech 1", "tech 2", "tech 3", "tech 4"],
  "go_to_market": "go-to-market strategy",
  "competitive_advantage": "what makes this unique",
  "estimated_investment": "estimated initial investment range",
  "timeline": "estimated time to MVP",
  "success_metrics": ["metric 1", "metric 2", "metric 3"]
}}
JSON:
"""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    try:
        data     = request.get_json(force=True)
        industry = data.get("industry", "").strip()
        problem  = data.get("problem",  "").strip()
        audience = data.get("audience", "").strip()
        budget   = data.get("budget",   "").strip()

        if not all([industry, problem, audience, budget]):
            return jsonify({"error": "All fields are required."}), 400

        model  = get_model()
        prompt = build_prompt(industry, problem, audience, budget)
        result = model.generate_text(prompt=prompt)

        # ── parse JSON from LLM response ─────────────────────────────────
        raw = result.strip()
        # strip accidental markdown fences
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        # find first { … last }
        start = raw.find("{")
        end   = raw.rfind("}") + 1
        if start == -1 or end == 0:
            return jsonify({"error": "Model returned an unexpected format.", "raw": raw}), 500

        idea = json.loads(raw[start:end])
        return jsonify({"success": True, "idea": idea})

    except json.JSONDecodeError as exc:
        return jsonify({"error": f"Failed to parse model response: {exc}", "raw": raw}), 500
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/regenerate", methods=["POST"])
def regenerate():
    """Alias for /generate — keeps the UI simple."""
    return generate()


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
