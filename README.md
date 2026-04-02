#  Travel AI Assistant

An AI-powered travel planning backend built with **FastAPI** that suggests destinations, filters packages by budget, and calculates total trip costs using the OpenAI API.

---

## 📁 Project Structure

```
travel_ai/
├── main.py          # FastAPI app, routes, AI integration
├── travel_data.py   # Hardcoded packages + reusable filter function
├── schemas.py       # Pydantic models for validation & responses
├── .env             # Your secret API key (NOT committed to git)
├── .env.example     # Template for .env
├── .gitignore       # Excludes .env and other sensitive files
├── requirements.txt # Python dependencies
└── README.md        # This file
```

---

## ⚙️ Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/travel_ai.git
cd travel_ai
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure your API key
```bash
cp .env.example .env
```
Open `.env` and replace `your_openai_api_key_here` with your real key:
```
OPENAI_API_KEY=sk-...
```
> Get your key at https://platform.openai.com/api-keys

### 5. Run the server
```bash
uvicorn main:app --reload
```

The server starts at **http://127.0.0.1:8000**

📖 Interactive API docs: **http://127.0.0.1:8000/docs**

---

## 🛣️ API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| GET | `/packages` | List all packages (optional `budget` filter) |
| POST | `/travel-chat` | AI travel recommendation |

---

## 📋 Example Requests & Responses

### GET `/packages` — All packages
```bash
curl http://127.0.0.1:8000/packages
```

**Response:**
```json
{
  "total": 6,
  "budget_filter_applied": false,
  "packages": [
    {
      "id": 1,
      "destination": "Bali, Indonesia",
      "type": "Beach & Culture",
      "price_per_person": 850,
      "days": 7,
      "highlights": ["Tegallalang Rice Terraces", "Uluwatu Temple", "Seminyak Beach", "Traditional Balinese cooking class"],
      "best_season": "April to October"
    }
  ]
}
```

---

### GET `/packages?budget=1000` — Filtered packages
```bash
curl "http://127.0.0.1:8000/packages?budget=1000"
```

**Response:**
```json
{
  "total": 3,
  "budget_filter_applied": true,
  "packages": [
    {
      "id": 3,
      "destination": "Manali, India",
      "type": "Adventure & Mountains",
      "price_per_person": 450,
      "days": 5,
      ...
    },
    ...
  ]
}
```

---

### POST `/travel-chat` — AI Recommendation
```bash
curl -X POST http://127.0.0.1:8000/travel-chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want a relaxing beach vacation with beautiful scenery",
    "budget": 1000,
    "travelers": 2
  }'
```

**Response:**
```json
{
  "user_message": "I want a relaxing beach vacation with beautiful scenery",
  "budget": 1000,
  "travelers": 2,
  "filtered_packages_count": 3,
  "ai_suggestion": "Based on your request for a relaxing beach vacation, I highly recommend **Bali, Indonesia**! At $850 per person for 7 days, it offers the perfect blend of stunning beaches and rich culture — well within your $1000 budget. You'll love Seminyak Beach for relaxation and the iconic Uluwatu Temple perched on sea cliffs. Tips: (1) Book a villa rather than a hotel for more privacy. (2) Rent a scooter to explore local warungs. (3) Visit Tanah Lot temple at sunset.",
  "total_cost": 11900.0,
  "recommended_package": {
    "id": 1,
    "destination": "Bali, Indonesia",
    "type": "Beach & Culture",
    "price_per_person": 850,
    "days": 7,
    "highlights": ["Tegallalang Rice Terraces", "Uluwatu Temple", "Seminyak Beach", "Traditional Balinese cooking class"],
    "best_season": "April to October"
  }
}
```
> `total_cost` = price_per_person × travelers × days = 850 × 2 × 7 = **$11,900**

---

### POST `/travel-chat` — No budget filter
```bash
curl -X POST http://127.0.0.1:8000/travel-chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want a luxury experience with world-class comfort and diving"
  }'
```

---

## 🚦 Input Validation Rules

| Field | Type | Rules |
|-------|------|-------|
| `message` | string | Required, minimum 10 characters, non-blank |
| `budget` | integer | Optional, must be > 0 |
| `travelers` | integer | Optional, must be > 0 |

**Validation error example:**
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "message"],
      "msg": "String should have at least 10 characters",
      "input": "hi"
    }
  ]
}
```

---

## 🔒 Security Notes

- API keys are loaded from `.env` via `python-dotenv` — never hardcoded.
- `.env` is listed in `.gitignore` and will not be pushed to GitHub.
- Use `.env.example` as a safe template for collaborators.

---

## 🧪 Tech Stack

- **FastAPI** — Web framework
- **Uvicorn** — ASGI server
- **Pydantic v2** — Data validation and serialization
- **python-dotenv** — Environment variable management
- **httpx** — Async HTTP client for OpenAI API calls
- **OpenAI GPT-3.5-turbo** — AI recommendation engine
