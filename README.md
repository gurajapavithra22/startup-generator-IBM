# AI Business Idea Generator

A Flask web application powered by **IBM watsonx.ai Granite 3.3 8B Instruct** that generates fully-scoped startup ideas from simple inputs.

---

## Project Structure

```
pavithra22/
├── app.py               # Flask backend + watsonx.ai integration
├── requirements.txt     # Python dependencies
├── templates/
│   └── index.html       # Responsive single-page UI
└── README.md
```

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. (Optional) Override credentials via environment variables

```powershell
$env:IBM_API_KEY    = "your-api-key"
$env:IBM_PROJECT_ID = "your-project-id"
$env:IBM_ENDPOINT   = "https://us-south.ml.cloud.ibm.com"
```

The credentials are already embedded in `app.py` as defaults so this step is only needed if you want to override them.

### 3. Run the app

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## How It Works

| Layer | Technology |
|-------|-----------|
| Backend | Python · Flask |
| LLM | IBM watsonx.ai · `ibm-granite/granite-3.3-8b-instruct` |
| Frontend | Vanilla HTML/CSS/JS (no build step) |

1. User fills in **Industry**, **Problem**, **Audience**, and **Budget**.
2. Flask builds a structured prompt and sends it to Granite via `ibm_watsonx_ai.foundation_models.ModelInference`.
3. The model returns a JSON object with 13 fields covering the full startup concept.
4. The UI renders each field in a responsive card layout.

---

## Generated Output Fields

| Field | Description |
|-------|-------------|
| `startup_name` | Catchy brand name |
| `tagline` | One-sentence value proposition |
| `problem_statement` | Core problem description |
| `solution` | Detailed solution |
| `key_features` | 5 top product features |
| `target_market` | Market description & size |
| `revenue_model` | Monetisation strategy |
| `tech_stack` | Recommended technologies |
| `go_to_market` | GTM strategy |
| `competitive_advantage` | Differentiation |
| `estimated_investment` | Initial funding range |
| `timeline` | Time to MVP |
| `success_metrics` | 3 KPIs to track |

---

## API Endpoint

```
POST /generate
Content-Type: application/json

{
  "industry": "HealthTech",
  "problem": "Patients forget to take medication",
  "audience": "Elderly patients aged 60+",
  "budget": "Seed ($100K – $500K)"
}
```

Response:
```json
{
  "success": true,
  "idea": { ... }
}
```
