from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent

PAGES = [
    "Overview",
    "Illustrative Playground",
    "Recorded Benchmark",
    "UI Fixture Checks",
    "Project Details",
]

st.set_page_config(
    page_title="GraphRL-Cypher",
    page_icon="G",
    layout="wide",
    initial_sidebar_state="expanded",
)


# -----------------------------
# Styling
# -----------------------------
st.markdown(
    """
<style>
:root {
    --bg: #080a0e;
    --panel: #101318;
    --panel-2: #151922;
    --border: rgba(229, 231, 235, 0.13);
    --text: #f8fafc;
    --muted: #a8b3c2;
    --green: #35d49f;
    --green-soft: rgba(53, 212, 159, 0.13);
    --cyan: #6ddcff;
    --yellow: #f4d35e;
    --red: #ff7a7a;
}

.stApp {
    background:
        radial-gradient(circle at 8% 0%, rgba(53, 212, 159, 0.11), transparent 23rem),
        radial-gradient(circle at 92% 0%, rgba(109, 220, 255, 0.08), transparent 22rem),
        linear-gradient(180deg, #080a0e 0%, #0b0e13 100%);
    color: var(--text);
}

[data-testid="stSidebar"] {
    background: #0a0d12;
    border-right: 1px solid var(--border);
}

.block-container {
    max-width: 1280px;
    padding-top: 1.2rem;
    padding-bottom: 2.4rem;
}

h1, h2, h3, p {
    letter-spacing: 0;
}

.app-header {
    border: 1px solid var(--border);
    background: linear-gradient(135deg, rgba(16, 19, 24, 0.98), rgba(21, 25, 34, 0.92));
    border-radius: 8px;
    padding: 18px 20px;
    margin-bottom: 14px;
}

.app-header h1 {
    margin: 0 0 4px 0;
    font-size: 32px;
    line-height: 1.1;
}

.app-header p {
    margin: 0;
    color: var(--muted);
    font-size: 15px;
}

.card {
    border: 1px solid var(--border);
    background: rgba(16, 19, 24, 0.90);
    border-radius: 8px;
    padding: 16px;
}

.card strong {
    color: #f8fafc;
}

.muted {
    color: var(--muted);
}

.answer-card {
    border: 1px solid rgba(53, 212, 159, 0.32);
    background: linear-gradient(135deg, rgba(53, 212, 159, 0.15), rgba(109, 220, 255, 0.06));
    border-radius: 8px;
    padding: 16px 18px;
}

.answer-card h3 {
    margin: 0 0 7px 0;
    font-size: 17px;
}

.answer-card p {
    margin: 0;
    color: #ddfff2;
    font-size: 16px;
}

.score-badge {
    display: inline-flex;
    align-items: center;
    border-radius: 999px;
    padding: 5px 10px;
    border: 1px solid rgba(53, 212, 159, 0.30);
    background: rgba(53, 212, 159, 0.12);
    color: #d9fff0;
    font-weight: 760;
    font-size: 13px;
}

.score-badge.low {
    border-color: rgba(255, 122, 122, 0.30);
    background: rgba(255, 122, 122, 0.12);
    color: #ffd7d7;
}

.flow-step {
    text-align: center;
    border: 1px solid var(--border);
    background: rgba(16, 19, 24, 0.90);
    border-radius: 8px;
    padding: 14px 10px;
    min-height: 76px;
}

.flow-arrow {
    text-align: center;
    color: var(--green);
    font-size: 28px;
    padding-top: 20px;
}

div[data-testid="stMetric"] {
    border: 1px solid var(--border);
    background: rgba(16, 19, 24, 0.92);
    border-radius: 8px;
    padding: 10px 12px;
}

div[data-testid="stMetricLabel"] {
    color: #aab5c5;
}

div[data-testid="stMetricValue"] {
    color: #f8fafc;
    font-size: 1.45rem;
}

[data-testid="stDataFrameResizable"] {
    border-radius: 8px;
}
</style>
""",
    unsafe_allow_html=True,
)


# -----------------------------
# Built-in graph data
# -----------------------------
MOVIES = [
    {"title": "Forrest Gump", "year": 1994, "rating": 8.8},
    {"title": "Cast Away", "year": 2000, "rating": 7.8},
    {"title": "Toy Story", "year": 1995, "rating": 8.3},
    {"title": "Inception", "year": 2010, "rating": 8.8},
    {"title": "The Dark Knight", "year": 2008, "rating": 9.0},
    {"title": "Interstellar", "year": 2014, "rating": 8.7},
    {"title": "Oppenheimer", "year": 2023, "rating": 8.3},
    {"title": "Barbie", "year": 2023, "rating": 6.8},
    {"title": "Lady Bird", "year": 2017, "rating": 7.4},
    {"title": "The Matrix", "year": 1999, "rating": 8.7},
]

MOVIE_ACTED_IN = [
    {"person": "Tom Hanks", "movie": "Forrest Gump", "role": "Forrest Gump"},
    {"person": "Tom Hanks", "movie": "Cast Away", "role": "Chuck Noland"},
    {"person": "Tom Hanks", "movie": "Toy Story", "role": "Woody"},
    {"person": "Robin Wright", "movie": "Forrest Gump", "role": "Jenny Curran"},
    {"person": "Gary Sinise", "movie": "Forrest Gump", "role": "Lt. Dan Taylor"},
    {"person": "Tim Allen", "movie": "Toy Story", "role": "Buzz Lightyear"},
    {"person": "Leonardo DiCaprio", "movie": "Inception", "role": "Dom Cobb"},
    {"person": "Joseph Gordon-Levitt", "movie": "Inception", "role": "Arthur"},
    {"person": "Elliot Page", "movie": "Inception", "role": "Ariadne"},
    {"person": "Christian Bale", "movie": "The Dark Knight", "role": "Bruce Wayne"},
    {"person": "Heath Ledger", "movie": "The Dark Knight", "role": "Joker"},
    {"person": "Matthew McConaughey", "movie": "Interstellar", "role": "Cooper"},
    {"person": "Anne Hathaway", "movie": "Interstellar", "role": "Brand"},
    {"person": "Cillian Murphy", "movie": "Oppenheimer", "role": "J. Robert Oppenheimer"},
    {"person": "Emily Blunt", "movie": "Oppenheimer", "role": "Kitty Oppenheimer"},
    {"person": "Margot Robbie", "movie": "Barbie", "role": "Barbie"},
    {"person": "Ryan Gosling", "movie": "Barbie", "role": "Ken"},
    {"person": "Saoirse Ronan", "movie": "Lady Bird", "role": "Christine McPherson"},
    {"person": "Keanu Reeves", "movie": "The Matrix", "role": "Neo"},
    {"person": "Carrie-Anne Moss", "movie": "The Matrix", "role": "Trinity"},
]

MOVIE_DIRECTED = [
    {"director": "Robert Zemeckis", "movie": "Forrest Gump"},
    {"director": "Robert Zemeckis", "movie": "Cast Away"},
    {"director": "John Lasseter", "movie": "Toy Story"},
    {"director": "Christopher Nolan", "movie": "Inception"},
    {"director": "Christopher Nolan", "movie": "The Dark Knight"},
    {"director": "Christopher Nolan", "movie": "Interstellar"},
    {"director": "Christopher Nolan", "movie": "Oppenheimer"},
    {"director": "Greta Gerwig", "movie": "Barbie"},
    {"director": "Greta Gerwig", "movie": "Lady Bird"},
    {"director": "Lana Wachowski", "movie": "The Matrix"},
    {"director": "Lilly Wachowski", "movie": "The Matrix"},
]

MOVIE_GENRES = [
    {"movie": "Forrest Gump", "genre": "Drama"},
    {"movie": "Forrest Gump", "genre": "Comedy"},
    {"movie": "Cast Away", "genre": "Drama"},
    {"movie": "Cast Away", "genre": "Adventure"},
    {"movie": "Toy Story", "genre": "Animation"},
    {"movie": "Toy Story", "genre": "Comedy"},
    {"movie": "Inception", "genre": "Sci-Fi"},
    {"movie": "Inception", "genre": "Action"},
    {"movie": "The Dark Knight", "genre": "Action"},
    {"movie": "The Dark Knight", "genre": "Drama"},
    {"movie": "Interstellar", "genre": "Sci-Fi"},
    {"movie": "Interstellar", "genre": "Drama"},
    {"movie": "Oppenheimer", "genre": "Biography"},
    {"movie": "Oppenheimer", "genre": "Drama"},
    {"movie": "Barbie", "genre": "Comedy"},
    {"movie": "Barbie", "genre": "Fantasy"},
    {"movie": "Lady Bird", "genre": "Drama"},
    {"movie": "The Matrix", "genre": "Sci-Fi"},
    {"movie": "The Matrix", "genre": "Action"},
]

CUSTOMERS = [
    {"name": "Aisha Khan", "city": "Bengaluru", "tier": "Gold"},
    {"name": "Rahul Mehta", "city": "Pune", "tier": "Silver"},
    {"name": "Meera Rao", "city": "Chennai", "tier": "Gold"},
    {"name": "Carlos Diaz", "city": "Mumbai", "tier": "Silver"},
    {"name": "Lin Chen", "city": "Delhi", "tier": "Gold"},
    {"name": "Priya Nair", "city": "Kochi", "tier": "Bronze"},
]

PRODUCTS = [
    {"name": "Laptop Pro", "category": "Electronics", "list_price": 95000},
    {"name": "Wireless Mouse", "category": "Accessories", "list_price": 1500},
    {"name": "Mechanical Keyboard", "category": "Accessories", "list_price": 4500},
    {"name": "27-inch Monitor", "category": "Electronics", "list_price": 18000},
    {"name": "Noise-Canceling Headphones", "category": "Electronics", "list_price": 12000},
    {"name": "Smartwatch", "category": "Electronics", "list_price": 16000},
    {"name": "Espresso Maker", "category": "Home Office", "list_price": 22000},
    {"name": "Office Chair", "category": "Home Office", "list_price": 11800},
    {"name": "Running Shoes", "category": "Fitness", "list_price": 6900},
    {"name": "Yoga Mat", "category": "Fitness", "list_price": 2400},
    {"name": "Backpack", "category": "Accessories", "list_price": 3200},
    {"name": "Graph Theory Book", "category": "Books", "list_price": 1800},
]

PURCHASES = [
    {"customer": "Aisha Khan", "product": "Laptop Pro", "price": 95000, "quantity": 1},
    {"customer": "Aisha Khan", "product": "Wireless Mouse", "price": 1500, "quantity": 2},
    {"customer": "Aisha Khan", "product": "Backpack", "price": 3200, "quantity": 1},
    {"customer": "Rahul Mehta", "product": "Mechanical Keyboard", "price": 4500, "quantity": 1},
    {"customer": "Rahul Mehta", "product": "27-inch Monitor", "price": 18000, "quantity": 1},
    {"customer": "Meera Rao", "product": "Yoga Mat", "price": 2400, "quantity": 2},
    {"customer": "Meera Rao", "product": "Running Shoes", "price": 6900, "quantity": 1},
    {"customer": "Meera Rao", "product": "Smartwatch", "price": 16000, "quantity": 1},
    {"customer": "Carlos Diaz", "product": "Espresso Maker", "price": 22000, "quantity": 1},
    {"customer": "Carlos Diaz", "product": "Office Chair", "price": 11800, "quantity": 1},
    {"customer": "Lin Chen", "product": "27-inch Monitor", "price": 18000, "quantity": 1},
    {"customer": "Lin Chen", "product": "Noise-Canceling Headphones", "price": 12000, "quantity": 1},
    {"customer": "Priya Nair", "product": "Smartwatch", "price": 16000, "quantity": 1},
    {"customer": "Priya Nair", "product": "Graph Theory Book", "price": 1800, "quantity": 1},
]

COLLEGES = [
    {"name": "RV College of Engineering", "city": "Bengaluru", "state": "Karnataka"},
    {"name": "PES University", "city": "Bengaluru", "state": "Karnataka"},
    {"name": "BMS College of Engineering", "city": "Bengaluru", "state": "Karnataka"},
    {"name": "Christ University", "city": "Bengaluru", "state": "Karnataka"},
    {"name": "NIT Trichy", "city": "Tiruchirappalli", "state": "Tamil Nadu"},
    {"name": "VIT Vellore", "city": "Vellore", "state": "Tamil Nadu"},
    {"name": "University of Hyderabad", "city": "Hyderabad", "state": "Telangana"},
    {"name": "Savitribai Phule Pune University", "city": "Pune", "state": "Maharashtra"},
]

COLLEGE_OFFERINGS = [
    {"college": "RV College of Engineering", "course": "MCA", "cutoff_rank": 3400, "annual_fee_inr": 160000, "seats": 120},
    {"college": "RV College of Engineering", "course": "Computer Science", "cutoff_rank": 850, "annual_fee_inr": 280000, "seats": 180},
    {"college": "RV College of Engineering", "course": "Data Science", "cutoff_rank": 1600, "annual_fee_inr": 260000, "seats": 90},
    {"college": "PES University", "course": "MCA", "cutoff_rank": 4200, "annual_fee_inr": 180000, "seats": 100},
    {"college": "PES University", "course": "Computer Science", "cutoff_rank": 1100, "annual_fee_inr": 320000, "seats": 240},
    {"college": "PES University", "course": "AI/ML", "cutoff_rank": 1900, "annual_fee_inr": 300000, "seats": 120},
    {"college": "BMS College of Engineering", "course": "MCA", "cutoff_rank": 3800, "annual_fee_inr": 145000, "seats": 90},
    {"college": "BMS College of Engineering", "course": "Electronics", "cutoff_rank": 2900, "annual_fee_inr": 210000, "seats": 160},
    {"college": "Christ University", "course": "MCA", "cutoff_rank": 5200, "annual_fee_inr": 175000, "seats": 80},
    {"college": "Christ University", "course": "Data Science", "cutoff_rank": 6100, "annual_fee_inr": 240000, "seats": 70},
    {"college": "NIT Trichy", "course": "Computer Science", "cutoff_rank": 760, "annual_fee_inr": 165000, "seats": 120},
    {"college": "NIT Trichy", "course": "Electronics", "cutoff_rank": 2300, "annual_fee_inr": 155000, "seats": 130},
    {"college": "VIT Vellore", "course": "MCA", "cutoff_rank": 8000, "annual_fee_inr": 170000, "seats": 140},
    {"college": "VIT Vellore", "course": "AI/ML", "cutoff_rank": 6800, "annual_fee_inr": 260000, "seats": 180},
    {"college": "University of Hyderabad", "course": "MCA", "cutoff_rank": 2500, "annual_fee_inr": 65000, "seats": 75},
    {"college": "University of Hyderabad", "course": "Computer Science", "cutoff_rank": 1800, "annual_fee_inr": 75000, "seats": 80},
    {"college": "Savitribai Phule Pune University", "course": "MCA", "cutoff_rank": 4600, "annual_fee_inr": 90000, "seats": 110},
    {"college": "Savitribai Phule Pune University", "course": "Computer Science", "cutoff_rank": 4100, "annual_fee_inr": 120000, "seats": 140},
]


GRAPHS = {
    "Movie Graph": {
        "schema": """(:Person)-[:ACTED_IN {role}]->(:Movie)
(:Person)-[:DIRECTED]->(:Movie)
(:Movie)-[:IN_GENRE]->(:Genre)""",
        "labels": ["Person", "Movie", "Genre"],
        "relationships": ["ACTED_IN", "DIRECTED", "IN_GENRE"],
        "sample_questions": [
            "Which movies did Tom Hanks act in?",
            "Show movies and their genres.",
            "Who directed Inception?",
            "List actors who acted in drama movies.",
            "How many movies are in the graph?",
        ],
    },
    "Product Orders Graph": {
        "schema": """(:Customer)-[:BOUGHT {price, quantity}]->(:Product)
(:Product)-[:BELONGS_TO]->(:Category)""",
        "labels": ["Customer", "Product", "Category"],
        "relationships": ["BOUGHT", "BELONGS_TO"],
        "sample_questions": [
            "Which products did Aisha buy?",
            "List products and their categories.",
            "Show customers who bought electronics.",
            "What is the total purchase value for Aisha?",
            "How many products are in the graph?",
        ],
    },
    "College Admissions Graph": {
        "schema": """(:College)-[:OFFERS {cutoff_rank, annual_fee_inr, seats}]->(:Course)
(:College)-[:LOCATED_IN]->(:Location)""",
        "labels": ["College", "Course", "Location"],
        "relationships": ["OFFERS", "LOCATED_IN"],
        "sample_questions": [
            "Show colleges offering MCA.",
            "Which colleges have cutoff rank below 5000?",
            "List colleges in Bengaluru.",
            "Show MCA colleges with fees below 200000.",
            "Show colleges and their offered courses.",
        ],
    },
}


# -----------------------------
# Helpers
# -----------------------------
def normalize(text):
    return " ".join(str(text).lower().split())


def as_sentence(items, limit=5):
    unique_items = list(dict.fromkeys(items))
    if not unique_items:
        return "no matching rows"
    if len(unique_items) == 1:
        return unique_items[0]
    if len(unique_items) <= limit:
        return ", ".join(unique_items[:-1]) + f", and {unique_items[-1]}"
    shown = ", ".join(unique_items[:limit])
    return f"{shown}, and {len(unique_items) - limit} more"


def compact_cypher(cypher):
    return " ".join(line.strip() for line in cypher.strip().splitlines())


def product_lookup():
    return {product["name"]: product for product in PRODUCTS}


def college_lookup():
    return {college["name"]: college for college in COLLEGES}


def format_inr(value):
    return f"Rs. {int(value):,}"


def is_read_only(cypher):
    upper = f" {cypher.upper()} "
    blocked = [" CREATE ", " MERGE ", " DELETE ", " DETACH ", " DROP ", " REMOVE ", " SET ", " LOAD CSV "]
    return not any(token in upper for token in blocked)


def has_selected_label(graph_name, cypher):
    upper = cypher.upper()
    return any(f":{label.upper()}" in upper for label in GRAPHS[graph_name]["labels"])


def has_selected_relationship(graph_name, cypher):
    upper = cypher.upper()
    return any(f":{rel}" in upper for rel in GRAPHS[graph_name]["relationships"])


def is_specific_query(cypher):
    upper = cypher.upper()
    markers = ["{", " WHERE ", " COUNT(", " SUM(", " COLLECT(", " DISTINCT ", " ORDER BY "]
    return any(marker in upper for marker in markers)


def score_query(graph_name, cypher, rows):
    checks = {
        "match": "MATCH" in cypher.upper(),
        "return": "RETURN" in cypher.upper(),
        "labels": has_selected_label(graph_name, cypher),
        "relationships": has_selected_relationship(graph_name, cypher),
        "specific": is_specific_query(cypher),
        "rows": len(rows) > 0,
        "safe": is_read_only(cypher),
    }
    weights = {
        "match": 10,
        "return": 10,
        "labels": 15,
        "relationships": 20,
        "specific": 20,
        "rows": 15,
        "safe": 10,
    }
    return sum(weights[name] for name, passed in checks.items() if passed)


def base_output_for_graph(graph_name):
    if graph_name == "Movie Graph":
        rows = [{"n": f"Movie: {movie['title']}"} for movie in MOVIES[:10]]
    elif graph_name == "Product Orders Graph":
        rows = [{"n": f"Product: {product['name']}"} for product in PRODUCTS[:10]]
    else:
        rows = [{"n": f"College: {college['name']}"} for college in COLLEGES]
    return {"cypher": "MATCH (n)\nRETURN n\nLIMIT 10", "rows": rows}


def verification_table(graph_name, base, sft):
    check_defs = [
        ("MATCH clause", lambda cypher, rows: "MATCH" in cypher.upper()),
        ("RETURN clause", lambda cypher, rows: "RETURN" in cypher.upper()),
        ("Uses domain labels", lambda cypher, rows: has_selected_label(graph_name, cypher)),
        ("Uses graph relationship", lambda cypher, rows: has_selected_relationship(graph_name, cypher)),
        ("Safe read-only", lambda cypher, rows: is_read_only(cypher)),
        ("Returned rows", lambda cypher, rows: len(rows) > 0),
    ]
    rows = []
    for name, fn in check_defs:
        rows.append(
            {
                "Check": name,
                "Base": "Pass" if fn(base["cypher"], base["rows"]) else "Fail",
                "SFT-20k": "Pass" if fn(sft["cypher"], sft["rows"]) else "Fail",
            }
        )
    return pd.DataFrame(rows)


def score_badge(score):
    cls = "low" if score < 60 else ""
    return f'<span class="score-badge {cls}">UI heuristic: {score}/100</span>'


def render_header():
    st.markdown(
        """
<div class="app-header">
    <h1>GraphRL-Cypher</h1>
    <p>AI-Based Text2Cypher Query Generation using Supervised Fine-Tuning</p>
</div>
""",
        unsafe_allow_html=True,
    )
    cols = st.columns(4)
    cols[0].metric("Training Examples", "20,000")
    cols[1].metric("Base char similarity (N=20)", "0.3204")
    cols[2].metric("SFT char similarity (N=20)", "0.6674")
    cols[3].metric("Absolute change", "+0.3470")
    st.write("")


def render_answer(answer):
    st.markdown(
        f"""
<div class="answer-card">
    <h3>Final Answer</h3>
    <p>{answer}</p>
</div>
""",
        unsafe_allow_html=True,
    )


def render_graph_structure(graph_name):
    with st.expander("View graph structure"):
        st.dataframe(
            pd.DataFrame({"Pattern": GRAPHS[graph_name]["schema"].splitlines()}),
            hide_index=True,
            use_container_width=True,
        )
        st.code(GRAPHS[graph_name]["schema"], language="cypher")


# -----------------------------
# Query demos
# -----------------------------
def run_movie_demo(question):
    q = normalize(question)
    movie_by_title = {movie["title"]: movie for movie in MOVIES}

    if "tom hanks" in q:
        cypher = """MATCH (p:Person {name: 'Tom Hanks'})-[:ACTED_IN]->(m:Movie)
RETURN m.title AS movie, m.year AS year, m.rating AS rating
ORDER BY m.year"""
        rows = [
            {"movie": item["movie"], "year": movie_by_title[item["movie"]]["year"], "rating": movie_by_title[item["movie"]]["rating"]}
            for item in MOVIE_ACTED_IN
            if item["person"] == "Tom Hanks"
        ]
        rows = sorted(rows, key=lambda row: row["year"])
        return {"cypher": cypher, "rows": rows, "answer": f"Tom Hanks acted in {as_sentence([row['movie'] for row in rows])}."}

    if "genres" in q or "genre" in q:
        cypher = """MATCH (m:Movie)-[:IN_GENRE]->(g:Genre)
RETURN m.title AS movie, collect(g.name) AS genres
ORDER BY m.title"""
        grouped = {}
        for item in MOVIE_GENRES:
            grouped.setdefault(item["movie"], []).append(item["genre"])
        rows = [{"movie": movie, "genres": ", ".join(sorted(genres))} for movie, genres in grouped.items()]
        rows = sorted(rows, key=lambda row: row["movie"])
        return {"cypher": cypher, "rows": rows, "answer": f"The graph contains {len(rows)} movies with genre labels."}

    if "directed inception" in q or "who directed inception" in q:
        cypher = """MATCH (d:Person)-[:DIRECTED]->(m:Movie {title: 'Inception'})
RETURN d.name AS director"""
        rows = [{"director": item["director"]} for item in MOVIE_DIRECTED if item["movie"] == "Inception"]
        return {"cypher": cypher, "rows": rows, "answer": f"Inception was directed by {as_sentence([row['director'] for row in rows])}."}

    if "drama" in q:
        cypher = """MATCH (p:Person)-[:ACTED_IN]->(m:Movie)-[:IN_GENRE]->(:Genre {name: 'Drama'})
RETURN DISTINCT p.name AS actor, m.title AS drama_movie
ORDER BY p.name, m.title"""
        drama_movies = {item["movie"] for item in MOVIE_GENRES if item["genre"] == "Drama"}
        rows = [
            {"actor": item["person"], "drama_movie": item["movie"]}
            for item in MOVIE_ACTED_IN
            if item["movie"] in drama_movies
        ]
        rows = sorted(rows, key=lambda row: (row["actor"], row["drama_movie"]))
        return {"cypher": cypher, "rows": rows, "answer": f"Drama movie actors include {as_sentence([row['actor'] for row in rows], 6)}."}

    cypher = """MATCH (m:Movie)-[:IN_GENRE]->(:Genre)
RETURN count(DISTINCT m) AS movie_count"""
    rows = [{"movie_count": len(MOVIES)}]
    return {"cypher": cypher, "rows": rows, "answer": f"The movie graph contains {len(MOVIES)} movies."}


def run_product_demo(question):
    q = normalize(question)
    products = product_lookup()

    if "aisha" in q and "total" not in q:
        cypher = """MATCH (c:Customer {name: 'Aisha Khan'})-[b:BOUGHT]->(p:Product)
RETURN p.name AS product, b.quantity AS quantity, b.price AS price
ORDER BY p.name"""
        rows = [
            {"product": item["product"], "quantity": item["quantity"], "price": item["price"]}
            for item in PURCHASES
            if item["customer"] == "Aisha Khan"
        ]
        rows = sorted(rows, key=lambda row: row["product"])
        return {"cypher": cypher, "rows": rows, "answer": f"Aisha bought {as_sentence([row['product'] for row in rows])}."}

    if "categories" in q or "category" in q:
        cypher = """MATCH (p:Product)-[:BELONGS_TO]->(cat:Category)
RETURN p.name AS product, cat.name AS category, p.list_price AS list_price
ORDER BY cat.name, p.name"""
        rows = [{"product": item["name"], "category": item["category"], "list_price": item["list_price"]} for item in PRODUCTS]
        rows = sorted(rows, key=lambda row: (row["category"], row["product"]))
        return {"cypher": cypher, "rows": rows, "answer": f"The graph lists {len(rows)} products across 5 categories."}

    if "electronics" in q:
        cypher = """MATCH (c:Customer)-[b:BOUGHT]->(p:Product)-[:BELONGS_TO]->(:Category {name: 'Electronics'})
RETURN DISTINCT c.name AS customer, p.name AS product, b.price AS price
ORDER BY c.name, p.name"""
        rows = []
        for item in PURCHASES:
            if products[item["product"]]["category"] == "Electronics":
                rows.append({"customer": item["customer"], "product": item["product"], "price": item["price"]})
        rows = sorted(rows, key=lambda row: (row["customer"], row["product"]))
        return {"cypher": cypher, "rows": rows, "answer": f"Electronics buyers include {as_sentence([row['customer'] for row in rows])}."}

    if "total" in q and "aisha" in q:
        cypher = """MATCH (c:Customer {name: 'Aisha Khan'})-[b:BOUGHT]->(p:Product)
RETURN c.name AS customer, sum(b.price * b.quantity) AS total_purchase_value"""
        total = sum(item["price"] * item["quantity"] for item in PURCHASES if item["customer"] == "Aisha Khan")
        rows = [{"customer": "Aisha Khan", "total_purchase_value": total}]
        return {"cypher": cypher, "rows": rows, "answer": f"Aisha's total purchase value is {format_inr(total)}."}

    cypher = """MATCH (p:Product)-[:BELONGS_TO]->(:Category)
RETURN count(DISTINCT p) AS product_count"""
    rows = [{"product_count": len(PRODUCTS)}]
    return {"cypher": cypher, "rows": rows, "answer": f"The product graph contains {len(PRODUCTS)} products."}


def run_college_demo(question):
    q = normalize(question)
    colleges = college_lookup()

    if "mca" in q and ("fee" in q or "200000" in q):
        cypher = """MATCH (c:College)-[o:OFFERS]->(course:Course {name: 'MCA'})
MATCH (c)-[:LOCATED_IN]->(loc:Location)
WHERE o.annual_fee_inr < 200000
RETURN c.name AS college, loc.city AS city, o.cutoff_rank AS cutoff_rank, o.annual_fee_inr AS annual_fee_inr
ORDER BY o.annual_fee_inr"""
        rows = []
        for item in COLLEGE_OFFERINGS:
            if item["course"] == "MCA" and item["annual_fee_inr"] < 200000:
                rows.append(
                    {
                        "college": item["college"],
                        "city": colleges[item["college"]]["city"],
                        "cutoff_rank": item["cutoff_rank"],
                        "annual_fee_inr": item["annual_fee_inr"],
                    }
                )
        rows = sorted(rows, key=lambda row: row["annual_fee_inr"])
        return {"cypher": cypher, "rows": rows, "answer": f"MCA colleges below Rs. 200,000 include {as_sentence([row['college'] for row in rows])}."}

    if "mca" in q:
        cypher = """MATCH (c:College)-[o:OFFERS]->(course:Course {name: 'MCA'})
MATCH (c)-[:LOCATED_IN]->(loc:Location)
RETURN c.name AS college, loc.city AS city, o.cutoff_rank AS cutoff_rank, o.annual_fee_inr AS annual_fee_inr
ORDER BY o.cutoff_rank"""
        rows = []
        for item in COLLEGE_OFFERINGS:
            if item["course"] == "MCA":
                rows.append(
                    {
                        "college": item["college"],
                        "city": colleges[item["college"]]["city"],
                        "cutoff_rank": item["cutoff_rank"],
                        "annual_fee_inr": item["annual_fee_inr"],
                    }
                )
        rows = sorted(rows, key=lambda row: row["cutoff_rank"])
        return {"cypher": cypher, "rows": rows, "answer": f"MCA is offered by {as_sentence([row['college'] for row in rows])}."}

    if "below 5000" in q or "under 5000" in q or "cutoff" in q:
        cypher = """MATCH (c:College)-[o:OFFERS]->(course:Course)
MATCH (c)-[:LOCATED_IN]->(loc:Location)
WHERE o.cutoff_rank < 5000
RETURN c.name AS college, course.name AS course, loc.city AS city, o.cutoff_rank AS cutoff_rank
ORDER BY o.cutoff_rank"""
        rows = []
        for item in COLLEGE_OFFERINGS:
            if item["cutoff_rank"] < 5000:
                rows.append(
                    {
                        "college": item["college"],
                        "course": item["course"],
                        "city": colleges[item["college"]]["city"],
                        "cutoff_rank": item["cutoff_rank"],
                    }
                )
        rows = sorted(rows, key=lambda row: row["cutoff_rank"])
        return {"cypher": cypher, "rows": rows, "answer": f"There are {len(rows)} offerings with cutoff rank below 5000."}

    if "bengaluru" in q:
        cypher = """MATCH (c:College)-[:LOCATED_IN]->(loc:Location {city: 'Bengaluru'})
MATCH (c)-[o:OFFERS]->(course:Course)
RETURN c.name AS college, course.name AS course, o.cutoff_rank AS cutoff_rank, o.annual_fee_inr AS annual_fee_inr
ORDER BY c.name, course.name"""
        rows = []
        for item in COLLEGE_OFFERINGS:
            if colleges[item["college"]]["city"] == "Bengaluru":
                rows.append(
                    {
                        "college": item["college"],
                        "course": item["course"],
                        "cutoff_rank": item["cutoff_rank"],
                        "annual_fee_inr": item["annual_fee_inr"],
                    }
                )
        rows = sorted(rows, key=lambda row: (row["college"], row["course"]))
        return {"cypher": cypher, "rows": rows, "answer": f"Bengaluru colleges include {as_sentence([row['college'] for row in rows])}."}

    cypher = """MATCH (c:College)-[o:OFFERS]->(course:Course)
MATCH (c)-[:LOCATED_IN]->(loc:Location)
RETURN c.name AS college, loc.city AS city, collect(course.name) AS offered_courses
ORDER BY c.name"""
    grouped = {}
    for item in COLLEGE_OFFERINGS:
        grouped.setdefault(item["college"], {"city": colleges[item["college"]]["city"], "courses": []})
        grouped[item["college"]]["courses"].append(item["course"])
    rows = [
        {"college": college, "city": data["city"], "offered_courses": ", ".join(sorted(data["courses"]))}
        for college, data in grouped.items()
    ]
    rows = sorted(rows, key=lambda row: row["college"])
    return {"cypher": cypher, "rows": rows, "answer": f"The admissions graph lists course offerings for {len(rows)} colleges."}


def run_demo(graph_name, question):
    if graph_name == "Movie Graph":
        return run_movie_demo(question)
    if graph_name == "Product Orders Graph":
        return run_product_demo(question)
    return run_college_demo(question)


def build_comparison(graph_name, question):
    base = base_output_for_graph(graph_name)
    sft = run_demo(graph_name, question)
    return {
        "graph": graph_name,
        "question": question,
        "base": base,
        "sft": sft,
        "base_score": score_query(graph_name, base["cypher"], base["rows"]),
        "sft_score": score_query(graph_name, sft["cypher"], sft["rows"]),
        "checks": verification_table(graph_name, base, sft),
    }


def build_test_records():
    rows = []
    case_id = 1
    for graph_name, graph in GRAPHS.items():
        for question in graph["sample_questions"]:
            result = build_comparison(graph_name, question)
            rows.append(
                {
                    "Test ID": f"T-{case_id:02d}",
                    "Graph": graph_name,
                    "Question": question,
                    "Base Score": result["base_score"],
                    "SFT Score": result["sft_score"],
                    "Rows": len(result["sft"]["rows"]),
                    "Status": "Pass" if result["sft_score"] >= 85 and len(result["sft"]["rows"]) > 0 else "Fail",
                    "Base Cypher": result["base"]["cypher"],
                    "SFT Cypher": result["sft"]["cypher"],
                    "Result Table": result["sft"]["rows"],
                }
            )
            case_id += 1
    return pd.DataFrame(rows)


# -----------------------------
# Session state
# -----------------------------
if "page" not in st.session_state or st.session_state.page not in PAGES:
    st.session_state.page = "Overview"
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "playground_graph" not in st.session_state:
    st.session_state.playground_graph = "Movie Graph"
if "playground_sample" not in st.session_state:
    st.session_state.playground_sample = GRAPHS["Movie Graph"]["sample_questions"][0]
if "playground_question" not in st.session_state:
    st.session_state.playground_question = ""


# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.markdown("## GraphRL-Cypher")
st.sidebar.markdown("**Published artifact**")
st.sidebar.markdown("SFT-20k QLoRA evidence")
st.sidebar.markdown("**Demo mode**")
st.sidebar.markdown("Deterministic in-memory fixtures")
st.sidebar.radio("Navigation", PAGES, key="page")


# -----------------------------
# Pages
# -----------------------------
def page_overview():
    st.subheader("Overview")
    st.info(
        "This interface is an artifact viewer. It does not load Qwen or the "
        "adapter and it does not connect to Neo4j. Its playground outputs are "
        "deterministic UI fixtures, not fresh model generations."
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            """
<div class="card">
    <strong>Research target</strong><br>
    <span class="muted">Natural language question -> Cypher query -> answer table</span>
</div>
""",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            """
<div class="card">
    <strong>Model</strong><br>
    <span class="muted">Qwen2.5-Coder-3B-Instruct + SFT-20k QLoRA adapter</span>
</div>
""",
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            """
<div class="card">
    <strong>Dataset</strong><br>
    <span class="muted">neo4j/text2cypher-2025v1</span>
</div>
""",
            unsafe_allow_html=True,
        )

    st.markdown("### System Flow")
    f1, a1, f2, a2, f3 = st.columns([1.2, 0.25, 1.2, 0.25, 1.2])
    f1.markdown('<div class="flow-step"><strong>Question</strong><br><span class="muted">User asks in plain English</span></div>', unsafe_allow_html=True)
    a1.markdown('<div class="flow-arrow">-></div>', unsafe_allow_html=True)
    f2.markdown('<div class="flow-step"><strong>Cypher</strong><br><span class="muted">Illustrative query template</span></div>', unsafe_allow_html=True)
    a2.markdown('<div class="flow-arrow">-></div>', unsafe_allow_html=True)
    f3.markdown('<div class="flow-step"><strong>Answer</strong><br><span class="muted">Rows from built-in graph data</span></div>', unsafe_allow_html=True)

    st.markdown("### Completed Components")
    completed_df = pd.DataFrame(
        {
            "Component": [
                "Dataset preparation",
                "SFT training",
                "Adapter generation",
                "Benchmark",
                "Demo playground",
            ],
            "Status": ["Complete", "Complete", "Complete", "Complete", "Complete"],
        }
    )
    st.dataframe(completed_df, hide_index=True, use_container_width=True)


def page_playground():
    st.subheader("Illustrative Playground")
    st.warning(
        "The queries and rows on this page are scripted in-memory examples. "
        "They are not outputs from the published adapter or a live database."
    )

    active_graph = st.session_state.playground_graph
    graph_options = list(GRAPHS.keys())
    sample_options = GRAPHS[active_graph]["sample_questions"]
    if st.session_state.playground_sample not in sample_options:
        st.session_state.playground_sample = sample_options[0]

    with st.form("playground_form"):
        selected_graph = st.selectbox(
            "Select Graph Domain",
            graph_options,
            index=graph_options.index(active_graph),
        )
        selected_sample = st.selectbox(
            "Select Sample Question",
            sample_options,
            index=sample_options.index(st.session_state.playground_sample),
        )
        question_text = st.text_area(
            "Editable Question input",
            key="playground_question",
            height=86,
            placeholder="Leave blank to use the selected sample question.",
        )
        submitted = st.form_submit_button("Generate Comparison", type="primary", use_container_width=True)

    submitted_sample_options = GRAPHS[selected_graph]["sample_questions"]
    if submitted:
        chosen_sample = selected_sample if selected_sample in submitted_sample_options else submitted_sample_options[0]
        final_question = question_text.strip() or chosen_sample
        st.session_state.playground_graph = selected_graph
        st.session_state.playground_sample = chosen_sample
        st.session_state.last_result = build_comparison(selected_graph, final_question)
        st.rerun()

    render_graph_structure(st.session_state.playground_graph)

    result = st.session_state.last_result
    if not result:
        st.info("Select a graph, choose or type a question, then generate the comparison.")
        return

    st.caption(f"Graph: {result['graph']} | Question: {result['question']}")
    render_answer(result["sft"]["answer"])

    st.markdown("### Result Table")
    st.dataframe(pd.DataFrame(result["sft"]["rows"]), hide_index=True, use_container_width=True)

    st.markdown("### Scripted UI Comparison")
    left, right = st.columns(2)
    with left:
        st.markdown("#### Illustrative baseline query")
        st.caption("Generic scripted baseline used only by this UI")
        st.code(result["base"]["cypher"], language="cypher")
        st.markdown(score_badge(result["base_score"]), unsafe_allow_html=True)
    with right:
        st.markdown("#### Illustrative SFT-style query")
        st.code(result["sft"]["cypher"], language="cypher")
        st.markdown(score_badge(result["sft_score"]), unsafe_allow_html=True)

    st.markdown("### Verification Checks")
    st.dataframe(result["checks"], hide_index=True, use_container_width=True)


def page_benchmark():
    st.subheader("Recorded Benchmark")
    st.warning(
        "These values come from 20 held-out generations scored with normalized "
        "character-sequence similarity. They are not execution accuracy or "
        "semantic correctness; exact matches were 0/20 for both models."
    )
    metrics = [
        ("Dataset", "neo4j/text2cypher-2025v1"),
        ("Training rows", "20,000"),
        ("Base similarity", "0.3204"),
        ("SFT-20k similarity", "0.6674"),
        ("Absolute improvement", "+0.3470"),
        ("Rows improved / regressed", "18 / 2"),
        ("Final train loss", "0.09105"),
        ("Trainable params", "0.9607%"),
        ("GPU", "NVIDIA A10G"),
        ("Training time", "4h 22m 42s"),
        ("Adapter path", "sft20k_adapter/adapter_model.safetensors"),
    ]
    for start in range(0, len(metrics), 4):
        cols = st.columns(4)
        for col, (label, value) in zip(cols, metrics[start : start + 4]):
            col.metric(label, value)

    st.markdown("### Benchmark Table")
    benchmark_df = pd.DataFrame(
        [
            {
                "Model": "Base Qwen2.5-Coder-3B",
                "Method": "Pre-trained baseline",
                "Similarity": "0.3204",
                "Remark": "Generic Cypher behavior",
            },
            {
                "Model": "SFT-20k QLoRA Adapter",
                "Method": "Supervised fine-tuned adapter",
                "Similarity": "0.6674",
                "Remark": "More schema-specific Cypher",
            },
        ]
    )
    st.dataframe(benchmark_df, hide_index=True, use_container_width=True)

    st.markdown("### Recorded Training Evidence")
    proof_df = pd.DataFrame(
        {
            "Evidence": [
                "QLoRA trained only adapter parameters instead of full model.",
                "Only 0.9607% parameters were trainable.",
                "Final loss reached 0.09105.",
                "Mean character similarity changed by +0.3470 on 20 rows.",
            ]
        }
    )
    st.dataframe(proof_df, hide_index=True, use_container_width=True)


def page_test_suite():
    st.subheader("UI Fixture Checks")
    st.info(
        "These checks exercise deterministic display fixtures and a local "
        "keyword heuristic. They do not test the model, parse Cypher, or run "
        "queries on Neo4j."
    )
    records = build_test_records()
    summary = {
        "Total fixtures": len(records),
        "Meeting heuristic": int((records["Status"] == "Pass").sum()),
        "Mean baseline heuristic": round(float(records["Base Score"].mean()), 1),
        "Mean SFT-style heuristic": round(float(records["SFT Score"].mean()), 1),
        "Read-only fixtures": int(sum(is_read_only(cypher) for cypher in records["SFT Cypher"])),
    }
    cols = st.columns(5)
    for col, (label, value) in zip(cols, summary.items()):
        col.metric(label, value)

    display_cols = ["Test ID", "Graph", "Question", "Base Score", "SFT Score", "Rows", "Status"]
    st.dataframe(records[display_cols], hide_index=True, use_container_width=True)

    st.markdown("### Inspect Test Case")
    labels = [f"{row['Test ID']} | {row['Graph']} | {row['Question']}" for _, row in records.iterrows()]
    selected_label = st.selectbox("Inspect test case", labels)
    selected_id = selected_label.split(" | ", 1)[0]
    selected = records.loc[records["Test ID"] == selected_id].iloc[0]

    left, right = st.columns(2)
    with left:
        st.markdown("#### Base Cypher")
        st.code(selected["Base Cypher"], language="cypher")
    with right:
        st.markdown("#### SFT Cypher")
        st.code(selected["SFT Cypher"], language="cypher")
    st.markdown("#### Result Table")
    st.dataframe(pd.DataFrame(selected["Result Table"]), hide_index=True, use_container_width=True)


def page_project_details():
    st.subheader("Project Details")

    st.markdown("### Project Files")
    files_df = pd.DataFrame(
        [
            {"Purpose": "Dataset preparation", "File / Folder": "src/sft/prepare_20k.py"},
            {"Purpose": "Training script", "File / Folder": "src/sft/train_sft_20k.py"},
            {"Purpose": "Complete training log", "File / Folder": "reports/training/train_sft_20k.log"},
            {"Purpose": "Adapter weights", "File / Folder": "sft20k_adapter/adapter_model.safetensors"},
            {"Purpose": "Benchmark summary", "File / Folder": "reports/evaluation/benchmark_summary.csv"},
            {"Purpose": "Benchmark report", "File / Folder": "reports/evaluation/benchmark_report.md"},
            {"Purpose": "Raw model generations", "File / Folder": "reports/evaluation/base_vs_sft20k_20.jsonl"},
            {"Purpose": "Live CUDA UI", "File / Folder": "src/ui/app.py"},
            {"Purpose": "In-memory artifact viewer", "File / Folder": "graphrl_streamlit_app.py"},
        ]
    )
    st.dataframe(files_df, hide_index=True, use_container_width=True)

    st.markdown("### Training Data Format")
    st.code(
        """Schema:
(:Person)-[:ACTED_IN]->(:Movie)

Question:
Which movies did Tom Hanks act in?

Cypher:
MATCH (p:Person {name: 'Tom Hanks'})-[:ACTED_IN]->(m:Movie)
RETURN m.title AS movie""",
        language="text",
    )

    st.markdown("### Hyperparameters")
    hyper_df = pd.DataFrame(
        [
            {"Parameter": "Base model", "Value": "Qwen2.5-Coder-3B-Instruct"},
            {"Parameter": "LoRA rank", "Value": "16"},
            {"Parameter": "LoRA alpha", "Value": "32"},
            {"Parameter": "LoRA dropout", "Value": "0.05"},
            {"Parameter": "Learning rate", "Value": "2e-4"},
            {"Parameter": "Epochs", "Value": "1"},
            {"Parameter": "Batch size", "Value": "1 per device"},
            {"Parameter": "Optimizer", "Value": "paged_adamw_8bit"},
            {"Parameter": "Max sequence length", "Value": "1536"},
        ]
    )
    st.dataframe(hyper_df, hide_index=True, use_container_width=True)

    st.markdown("### Folder Structure")
    st.code(
        """graphrl-cypher/
|-- data/
|   `-- sft/
|       `-- train_20k.jsonl
|-- src/
|   |-- sft/
|   |   |-- prepare_20k.py
|   |   `-- train_sft_20k.py
|   |-- eval/
|   |   `-- base_vs_sft20k.py
|   `-- ui/
|       `-- app.py
|-- sft20k_adapter/
|   `-- adapter_model.safetensors
|-- reports/
|   |-- evaluation/
|   |   |-- base_vs_sft20k_20.jsonl
|   |   |-- benchmark_summary.csv
|   |   `-- benchmark_report.md
|   `-- training/
|       `-- train_sft_20k.log
`-- graphrl_streamlit_app.py""",
        language="text",
    )


render_header()

if st.session_state.page == "Overview":
    page_overview()
elif st.session_state.page == "Illustrative Playground":
    page_playground()
elif st.session_state.page == "Recorded Benchmark":
    page_benchmark()
elif st.session_state.page == "UI Fixture Checks":
    page_test_suite()
else:
    page_project_details()
