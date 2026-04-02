from typing import List, Optional
from schemas import TravelPackage

TRAVEL_PACKAGES: List[TravelPackage] = [
    TravelPackage(
        id=1,
        destination="Bali, Indonesia",
        type="Beach & Culture",
        price_per_person=850,
        days=7,
        highlights=[
            "Tegallalang Rice Terraces",
            "Uluwatu Temple",
            "Seminyak Beach",
            "Traditional Balinese cooking class",
        ],
        best_season="April to October",
    ),
    TravelPackage(
        id=2,
        destination="Paris, France",
        type="City & Romance",
        price_per_person=1800,
        days=6,
        highlights=[
            "Eiffel Tower",
            "Louvre Museum",
            "Seine River Cruise",
            "Versailles Palace",
        ],
        best_season="June to August",
    ),
    TravelPackage(
        id=3,
        destination="Manali, India",
        type="Adventure & Mountains",
        price_per_person=450,
        days=5,
        highlights=[
            "Solang Valley Snow Activities",
            "Rohtang Pass",
            "River Rafting on Beas",
            "Hadimba Temple",
        ],
        best_season="October to June",
    ),
    TravelPackage(
        id=4,
        destination="Tokyo, Japan",
        type="City & Technology",
        price_per_person=2200,
        days=8,
        highlights=[
            "Shibuya Crossing",
            "Mount Fuji Day Trip",
            "Akihabara Electronics District",
            "Asakusa Senso-ji Temple",
        ],
        best_season="March to May",
    ),
    TravelPackage(
        id=5,
        destination="Maldives",
        type="Luxury Beach & Diving",
        price_per_person=3500,
        days=6,
        highlights=[
            "Overwater Bungalow Stay",
            "Snorkeling & Scuba Diving",
            "Dolphin Watching Cruise",
            "Sunset Fishing Trip",
        ],
        best_season="November to April",
    ),
    TravelPackage(
        id=6,
        destination="Ooty, India",
        type="Nature & Hill Station",
        price_per_person=300,
        days=4,
        highlights=[
            "Nilgiri Mountain Railway",
            "Botanical Gardens",
            "Ooty Lake Boating",
            "Tea Plantation Tour",
        ],
        best_season="October to June",
    ),
]


def filter_by_budget(packages: List[TravelPackage], budget: Optional[int]) -> List[TravelPackage]:
    """
    Reusable budget filter function.
    Returns packages where price_per_person <= budget.
    If budget is None, returns all packages.
    """
    if budget is None:
        return packages
    return [pkg for pkg in packages if pkg.price_per_person <= budget]
