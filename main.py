import os
import json
import re
from typing import Optional

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from schemas import PackageListResponse, TravelChatRequest, TravelChatResponse
from travel_data import TRAVEL_PACKAGES, filter_by_budget

load_dotenv()

# ── App Setup ─────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Travel AI Assistant",
    description=(
        "An AI-powered travel assistant that suggests destinations, "
        "packages, and calculates trip costs based on your budget."
    ),
    version="1.0.0",
    contact={"name": "Travel AI Team"},
)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# ── Helper: Call AI API ───────────────────────────────────────────────────────

async def get_ai_suggestion(user_message: str, packages_json: str) -> str:
    """Send filtered packages + user message to OpenAI and return the suggestion."""
    if not OPENAI_API_KEY:
        return (
            "AI suggestion unavailable: OPENAI_API_KEY is not configured. "
            "Please add your key to the .env file."
        )

    system_prompt = (
        "You are a friendly and expert travel advisor. "
        "You will be given a list of available travel packages in JSON format "
        "and a user's travel request. "
        "Recommend the SINGLE best matching package, explain WHY it suits the user, "
        "and provide 2-3 practical travel tips. "
        "Be concise, warm, and helpful. "
        "Always refer to the package by its destination name."
    )

    user_prompt = (
        f"User request: {user_message}\n\n"
        f"Available packages:\n{packages_json}\n\n"
        "Please recommend the best package and explain your choice."
    )

    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.7,
        "max_tokens": 500,
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(OPENAI_API_URL, headers=headers, json=payload)

    if response.status_code != 200:
        detail = response.json().get("error", {}).get("message", response.text)
        raise HTTPException(status_code=502, detail=f"AI API error: {detail}")

    raw = response.json()["choices"][0]["message"]["content"].strip()
    cleaned = raw.replace("\n\n", " ").replace("\n", " ")
    return cleaned

def extract_recommended_package(ai_text: str, packages):
    """Try to find which package the AI recommended by matching destination names."""
    for pkg in packages:
        # Case-insensitive match of the destination name anywhere in AI response
        pattern = re.escape(pkg.destination.split(",")[0])  # e.g. "Bali"
        if re.search(pattern, ai_text, re.IGNORECASE):
            return pkg
    return packages[0] if packages else None


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/", summary="Health check")
def root():
    return {"status": "ok", "message": "Travel AI Assistant is running. Visit /docs for API documentation."}


@app.get(
    "/packages",
    response_model=PackageListResponse,
    summary="List travel packages",
    description="Returns all available travel packages. Pass `budget` to filter by max price per person.",
)
def get_packages(
    budget: Optional[int] = Query(
        None,
        gt=0,
        description="Filter packages where price_per_person <= budget (USD)",
        examples=[1000],
    )
):
    filtered = filter_by_budget(TRAVEL_PACKAGES, budget)
    return PackageListResponse(
        total=len(filtered),
        budget_filter_applied=budget is not None,
        packages=filtered,
    )


@app.post(
    "/travel-chat",
    response_model=TravelChatResponse,
    summary="Get AI travel recommendation",
    description=(
        "Send a travel request with optional budget and traveler count. "
        "The AI will suggest the best matching package and calculate total cost."
    ),
)
async def travel_chat(request: TravelChatRequest):
    # 1. Filter packages by budget
    filtered = filter_by_budget(TRAVEL_PACKAGES, request.budget)

    if not filtered:
        raise HTTPException(
            status_code=404,
            detail=(
                f"No packages found within the budget of ${request.budget} per person. "
                "Try increasing your budget."
            ),
        )

    # 2. Serialize filtered packages for AI
    packages_json = json.dumps(
        [pkg.model_dump() for pkg in filtered],
        indent=2,
    )

    # 3. Get AI suggestion
    ai_text = await get_ai_suggestion(request.message, packages_json)

    # 4. Identify recommended package from AI response
    recommended = extract_recommended_package(ai_text, filtered)

    # 5. Calculate total cost if travelers provided
    total_cost: Optional[float] = None
    if request.travelers and recommended:
        total_cost = recommended.price_per_person * request.travelers * recommended.days

    return TravelChatResponse(
        user_message=request.message,
        budget=request.budget,
        travelers=request.travelers,
        filtered_packages_count=len(filtered),
        ai_suggestion=ai_text,
        total_cost=total_cost,
        recommended_package=recommended,
    )
