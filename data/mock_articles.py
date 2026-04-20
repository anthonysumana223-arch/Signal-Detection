"""
data/mock_articles.py — Realistic mock articles for demo / offline mode.

Used by main.py --demo flag so the full pipeline can be demonstrated
without network access (or when Google News returns 403).
"""

from datetime import datetime, timezone, timedelta

_now = datetime.now(timezone.utc)
_2d = _now - timedelta(days=2)
_5d = _now - timedelta(days=5)
_10d = _now - timedelta(days=10)
_20d = _now - timedelta(days=20)


MOCK_ARTICLES: list[dict] = [
    # ── Infosys ───────────────────────────────────────────────────────────────
    {
        "company": "Infosys",
        "title": "infosys announces mass hiring of 50000 freshers for fy2026 campus drive",
        "link": "https://example.com/infosys-hiring-50000",
        "published": _2d,
        "summary": (
            "infosys plans aggressive hiring with campus recruitment drive targeting engineering "
            "graduates across 200 colleges. the it giant expects to onboard 50000 new employees "
            "as part of its expansion strategy for the upcoming fiscal year."
        ),
    },
    {
        "company": "Infosys",
        "title": "infosys q4 results: revenue beats estimates",
        "link": "https://example.com/infosys-q4",
        "published": _5d,
        "summary": "infosys reported strong quarterly earnings with revenue growth of 8.2% yoy.",
    },
    {
        "company": "Infosys",
        "title": "infosys opens new office in hyderabad hiring 1000 engineers",
        "link": "https://example.com/infosys-hyd-office",
        "published": _5d,
        "summary": (
            "infosys inaugurated its new development centre in hyderabad and announced "
            "plans to hire 1000 software engineers over the next 6 months. recruitment drive "
            "starts immediately for lateral and fresher roles."
        ),
    },

    # ── TCS ───────────────────────────────────────────────────────────────────
    {
        "company": "TCS",
        "title": "tcs to hire 40000 employees in fy2026 amid it sector revival",
        "link": "https://example.com/tcs-hiring-plan",
        "published": _2d,
        "summary": (
            "tata consultancy services announced plans for large scale hiring across india, "
            "targeting 40000 new hires including freshers and experienced professionals. "
            "the recruitment drive focuses on ai and cloud roles."
        ),
    },
    {
        "company": "TCS",
        "title": "tcs expansion into tier 2 cities: new offices in pune and coimbatore",
        "link": "https://example.com/tcs-tier2-offices",
        "published": _10d,
        "summary": (
            "tcs is scaling up its presence beyond metros, opening offices in pune and coimbatore "
            "as part of its workforce expansion strategy. hiring for these locations begins next quarter."
        ),
    },

    # ── Wipro ─────────────────────────────────────────────────────────────────
    {
        "company": "Wipro",
        "title": "wipro campus drive 2025: bulk hiring of 15000 freshers announced",
        "link": "https://example.com/wipro-campus-2025",
        "published": _2d,
        "summary": (
            "wipro limited has announced its annual campus recruitment drive targeting 15000 "
            "engineering graduates from top colleges. the bulk hiring initiative is part of "
            "wipro's talent acquisition strategy for digital transformation projects."
        ),
    },
    {
        "company": "Wipro",
        "title": "wipro signs $500m deal with european telecom company",
        "link": "https://example.com/wipro-deal",
        "published": _10d,
        "summary": "wipro announced a large outsourcing contract with a leading european telecom provider.",
    },

    # ── Amazon India ─────────────────────────────────────────────────────────
    {
        "company": "Amazon India",
        "title": "amazon india hiring surge: 10000 jobs across fulfilment centres",
        "link": "https://example.com/amazon-india-hiring",
        "published": _2d,
        "summary": (
            "amazon india is on a hiring spree, expanding its workforce by 10000 employees "
            "across new fulfilment centres in mumbai, bangalore and delhi. the e-commerce giant "
            "is also scaling up its engineering hiring with 2000 tech roles open."
        ),
    },
    {
        "company": "Amazon India",
        "title": "amazon india opens new fulfilment centre in chennai",
        "link": "https://example.com/amazon-chennai-fc",
        "published": _5d,
        "summary": (
            "amazon india's new chennai fulfilment centre will create jobs for over 500 people "
            "in the region, as part of amazon's expansion strategy in south india."
        ),
    },

    # ── Zomato ────────────────────────────────────────────────────────────────
    {
        "company": "Zomato",
        "title": "zomato on hiring spree as it scales up technology team",
        "link": "https://example.com/zomato-tech-hiring",
        "published": _5d,
        "summary": (
            "zomato is expanding its engineering team as part of its rapid growth strategy. "
            "the food delivery platform is looking to fill 800 open positions in engineering "
            "and product roles this quarter, joining a broader tech hiring wave."
        ),
    },
    {
        "company": "Zomato",
        "title": "zomato founder interview: building a world-class organisation",
        "link": "https://example.com/zomato-interview",
        "published": _20d,
        "summary": "deepinder goyal discusses zomato's culture and long-term vision.",
    },

    # ── Swiggy ────────────────────────────────────────────────────────────────
    {
        "company": "Swiggy",
        "title": "swiggy announces recruitment drive for 5000 delivery partners and tech staff",
        "link": "https://example.com/swiggy-recruitment",
        "published": _2d,
        "summary": (
            "swiggy is expanding its workforce with a major recruitment drive targeting 5000 "
            "delivery partners and 600 technology professionals. the gig platform is also hiring "
            "for its new quick commerce vertical instamart."
        ),
    },

    # ── Google India ─────────────────────────────────────────────────────────
    {
        "company": "Google India",
        "title": "google india expanding bangalore campus hiring hundreds of engineers",
        "link": "https://example.com/google-india-expansion",
        "published": _5d,
        "summary": (
            "google india is expanding its bangalore campus and plans to grow its engineering "
            "team with hundreds of new hires in ai and cloud infrastructure roles. "
            "the expansion underscores india's growing importance in google's global strategy."
        ),
    },

    # ── Meesho ────────────────────────────────────────────────────────────────
    {
        "company": "Meesho",
        "title": "meesho raises series f, plans to scale team to 3000 employees",
        "link": "https://example.com/meesho-series-f",
        "published": _5d,
        "summary": (
            "meesho announced a fresh funding round and aggressive plans to scale up its "
            "workforce to 3000 employees by end of year, with major hiring in product and engineering. "
            "new job openings have been posted across all technical departments."
        ),
    },

    # ── Noise (no hiring signal) ──────────────────────────────────────────────
    {
        "company": "Freshworks",
        "title": "freshworks announces new crm product launch",
        "link": "https://example.com/freshworks-crm",
        "published": _5d,
        "summary": "freshworks unveiled freshsales suite 2.0 at its annual product event.",
    },
]
