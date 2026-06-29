import os
import sqlite3
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)
app.secret_key = os.urandom(24)

DATABASE = "data/tour_recommender.db"

# ============================================================
# DATABASE SETUP
# ============================================================

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS places (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            country TEXT NOT NULL,
            city TEXT NOT NULL,
            description TEXT,
            category TEXT NOT NULL,
            rating REAL DEFAULT 0,
            image TEXT,
            price_range TEXT,
            best_season TEXT,
            latitude REAL,
            longitude REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            place_id INTEGER NOT NULL,
            rating REAL NOT NULL,
            review TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (place_id) REFERENCES places(id),
            UNIQUE(user_id, place_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            preferred_category TEXT,
            preferred_country TEXT,
            budget TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    print("Database initialized successfully!")
    seed_places()
    seed_ratings()

def seed_places():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM places")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    places = [
        ("Eiffel Tower", "France", "Paris", "The iconic iron lattice tower on the Champ de Mars in Paris, named after engineer Gustave Eiffel. It is the most-visited paid monument in the world.", "Landmark", 4.7, "eiffel_tower.png", "$$", "Spring, Summer", 48.8584, 2.2945),
        ("Louvre Museum", "France", "Paris", "The world's largest art museum and a historic monument in Paris, home to the Mona Lisa and thousands of other masterpieces.", "Museum", 4.8, "paris.png", "$$", "All Year", 48.8606, 2.3376),
        ("Mont Saint-Michel", "France", "Normandy", "A tidal island and mainland commune in Normandy, known for its stunning abbey and medieval architecture.", "Historical", 4.6, "destinations.png", "$$", "Spring, Summer", 48.6361, -1.5115),
        ("French Riviera", "France", "Nice", "The Mediterranean coastline of southeast France, famous for its glamorous beaches, luxury resorts, and stunning views.", "Beach", 4.5, "beach.png", "$$$", "Summer", 43.7102, 7.2620),
        ("Kinkaku-ji Temple", "Japan", "Kyoto", "The Golden Pavilion, a Zen Buddhist temple covered in gold leaf, surrounded by a beautiful garden and pond.", "Temple", 4.6, "kyoto.png", "$", "Spring, Autumn", 35.0394, 135.7292),
        ("Fushimi Inari Shrine", "Japan", "Kyoto", "Famous for its thousands of vermilion torii gates, which straddle a network of trails behind its main buildings.", "Temple", 4.7, "kyoto_night.png", "$", "All Year", 34.9671, 135.7727),
        ("Mount Fuji", "Japan", "Shizuoka", "Japan's highest mountain, an active volcano and one of the country's most iconic symbols, perfect for hiking and photography.", "Mountain", 4.8, "mountain.png", "$", "Summer", 35.3606, 138.7274),
        ("Tokyo Tower", "Japan", "Tokyo", "A communications and observation tower in the Shiba-koen district, inspired by the Eiffel Tower, offering panoramic city views.", "Landmark", 4.4, "newyork.png", "$$", "All Year", 35.6586, 139.7454),
        ("Santorini", "Greece", "Santorini", "A volcanic island in the Cyclades group, famous for its whitewashed buildings, blue-domed churches, and spectacular sunsets.", "Island", 4.9, "santorini.png", "$$$", "Summer", 36.3932, 25.4615),
        ("Acropolis of Athens", "Greece", "Athens", "An ancient citadel located on a rocky outcrop above Athens, containing the remains of several ancient buildings including the Parthenon.", "Historical", 4.7, "santorini2.png", "$", "Spring, Autumn", 37.9715, 23.7267),
        ("Mykonos", "Greece", "Mykonos", "A Greek island known for its summer party atmosphere, iconic windmills, and beautiful beaches with crystal-clear waters.", "Beach", 4.5, "tropical.png", "$$$", "Summer", 37.4467, 25.3289),
        ("Meteora Monasteries", "Greece", "Kalabaka", "A rock formation hosting one of the largest and most precipitously built complexes of Eastern Orthodox monasteries.", "Historical", 4.6, "adventure.png", "$", "Spring, Autumn", 39.7217, 21.6306),
        ("Taj Mahal", "India", "Agra", "An ivory-white marble mausoleum on the right bank of the Yamuna river, a UNESCO World Heritage Site and symbol of love.", "Historical", 4.8, "taj_mahal.png", "$", "Winter", 27.1751, 78.0421),
        ("Jaipur City Palace", "India", "Jaipur", "A palace complex in Jaipur that includes the Chandra Mahal and Mubarak Mahal palaces and other buildings.", "Historical", 4.5, "taj_mahal2.png", "$", "Winter", 26.9259, 75.8237),
        ("Kerala Backwaters", "India", "Kerala", "A network of interconnected canals, rivers, lakes and inlets, a labyrinthine system formed by more than 900 km of waterways.", "Nature", 4.6, "hiking.png", "$$", "Winter", 9.4981, 76.3388),
        ("Goa Beaches", "India", "Goa", "Famous for its pristine beaches, vibrant nightlife, and Portuguese-influenced architecture along the Arabian Sea coast.", "Beach", 4.4, "beach.png", "$", "Winter", 15.2993, 74.1240),
        ("Machu Picchu", "Peru", "Cusco", "A 15th-century Inca citadel situated on a mountain ridge, one of the New Seven Wonders of the World.", "Historical", 4.9, "machu_picchu.png", "$$", "Dry Season", -13.1631, -72.5450),
        ("Cusco City", "Peru", "Cusco", "The historic capital of the Inca Empire, known for its archaeological remains and Spanish colonial architecture.", "Historical", 4.5, "peru.png", "$", "Dry Season", -13.5319, -71.9675),
        ("Lake Titicaca", "Peru", "Puno", "The largest lake in South America by volume, located on the border of Peru and Bolivia, with floating islands.", "Nature", 4.4, "machu_picchu2.png", "$", "All Year", -15.9254, -69.3354),
        ("Nazca Lines", "Peru", "Nazca", "A group of very large geoglyphs made in the soil of the Nazca Desert, created between 500 BCE and 500 CE.", "Historical", 4.3, "destinations.png", "$", "All Year", -14.7390, -75.1300),
        ("Maldives Overwater Villas", "Maldives", "Male", "Luxurious overwater bungalows with direct access to turquoise lagoons, perfect for honeymooners and relaxation.", "Beach", 4.9, "maldives.png", "$$$$", "All Year", 4.1755, 73.5093),
        ("Baa Atoll Biosphere", "Maldives", "Baa Atoll", "A UNESCO Biosphere Reserve known for its rich marine biodiversity, manta rays, and whale sharks.", "Nature", 4.7, "tropical.png", "$$$", "All Year", 5.2806, 73.0500),
        ("Statue of Liberty", "USA", "New York", "A colossal neoclassical sculpture on Liberty Island, a universal symbol of freedom and democracy.", "Landmark", 4.5, "newyork.png", "$", "Spring, Summer", 40.6892, -74.0445),
        ("Grand Canyon", "USA", "Arizona", "A steep-sided canyon carved by the Colorado River, known for its visually overwhelming size and intricate landscapes.", "Nature", 4.8, "mountain.png", "$", "Spring, Autumn", 36.1069, -112.1129),
        ("Times Square", "USA", "New York", "A major commercial intersection, tourist destination, entertainment center, and neighborhood in Midtown Manhattan.", "Landmark", 4.3, "newyork.png", "$$", "All Year", 40.7580, -73.9855),
        ("Uluwatu Temple", "Indonesia", "Bali", "A Balinese Hindu sea temple located in Uluwatu, perched on a steep cliff 70 meters above the Indian Ocean.", "Temple", 4.6, "hero_travel.png", "$", "Dry Season", -8.8291, 115.0849),
        ("Ubud Rice Terraces", "Indonesia", "Bali", "Stunning terraced rice paddies in Tegallalang, showcasing traditional Balinese cooperative irrigation systems.", "Nature", 4.5, "hiking.png", "$", "All Year", -8.4312, 115.2606),
        ("Nusa Penida", "Indonesia", "Bali", "An island southeast of Bali known for Kelingking Beach, Broken Beach, and incredible underwater marine life.", "Island", 4.7, "tropical.png", "$$", "Dry Season", -8.7278, 115.5444),
        ("Colosseum", "Italy", "Rome", "An oval amphitheatre in the centre of Rome, the largest ancient amphitheatre ever built, and still the largest standing today.", "Historical", 4.7, "destinations.png", "$$", "Spring, Autumn", 41.8902, 12.4922),
        ("Venice Canals", "Italy", "Venice", "A city in northeastern Italy built on more than 100 small islands in a lagoon in the Adriatic Sea, famous for its canals.", "Historical", 4.6, "santorini2.png", "$$", "Spring, Autumn", 45.4408, 12.3155),
        ("Amalfi Coast", "Italy", "Amalfi", "A stretch of coastline on the northern coast of the Salerno Gulf, known for its picturesque towns and dramatic cliffs.", "Beach", 4.8, "beach.png", "$$$", "Summer", 40.6340, 14.6027),
        ("Pyramids of Giza", "Egypt", "Giza", "The oldest of the Seven Wonders of the Ancient World, and the only one to remain largely intact.", "Historical", 4.8, "destinations.png", "$", "Winter", 29.9792, 31.1342),
        ("Luxor Temple", "Egypt", "Luxor", "A large Ancient Egyptian temple complex located on the east bank of the Nile River, built around 1400 BCE.", "Historical", 4.6, "taj_mahal2.png", "$", "Winter", 25.6995, 32.6391),
        ("Wat Arun", "Thailand", "Bangkok", "A Buddhist temple on the Thonburi west bank of the Chao Phraya River, known for its stunning Khmer-style spire.", "Temple", 4.5, "kyoto.png", "$", "Winter", 13.7437, 100.4886),
        ("Phi Phi Islands", "Thailand", "Krabi", "An island group in Thailand between the large island of Phuket and the Straits of Malacca coast of the mainland.", "Island", 4.6, "tropical.png", "$$", "Winter", 7.7407, 98.7784),
        ("Chiang Mai Old City", "Thailand", "Chiang Mai", "A city in mountainous northern Thailand, known for its hundreds of elaborate Buddhist temples.", "Temple", 4.4, "kyoto_night.png", "$", "Winter", 18.7883, 98.9853),
    ]

    cursor.executemany("""
        INSERT INTO places (name, country, city, description, category, rating, image, price_range, best_season, latitude, longitude)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, places)

    conn.commit()
    conn.close()
    print(f"Seeded {len(places)} places into database.")

def seed_ratings():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM ratings")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    np.random.seed(42)
    cursor.execute("SELECT id FROM places")
    place_ids = [row[0] for row in cursor.fetchall()]

    demo_users = [
        ("traveler1", "traveler1@example.com", generate_password_hash("demo123"), "Alice Johnson"),
        ("traveler2", "traveler2@example.com", generate_password_hash("demo123"), "Bob Smith"),
        ("traveler3", "traveler3@example.com", generate_password_hash("demo123"), "Carol White"),
        ("traveler4", "traveler4@example.com", generate_password_hash("demo123"), "David Brown"),
        ("traveler5", "traveler5@example.com", generate_password_hash("demo123"), "Emma Davis"),
    ]

    user_ids = []
    for user in demo_users:
        try:
            cursor.execute("INSERT INTO users (username, email, password, full_name) VALUES (?, ?, ?, ?)", user)
            user_ids.append(cursor.lastrowid)
        except:
            cursor.execute("SELECT id FROM users WHERE username = ?", (user[0],))
            user_ids.append(cursor.fetchone()[0])

    ratings_data = []
    for user_id in user_ids:
        num_ratings = np.random.randint(8, 20)
        selected_places = np.random.choice(place_ids, size=num_ratings, replace=False)
        for place_id in selected_places:
            rating = round(np.random.uniform(3.0, 5.0), 1)
            ratings_data.append((user_id, int(place_id), rating))

    cursor.executemany("INSERT INTO ratings (user_id, place_id, rating) VALUES (?, ?, ?)", ratings_data)

    preferences = [
        (user_ids[0], "Beach", "Maldives", "$$$"),
        (user_ids[1], "Historical", "Italy", "$$"),
        (user_ids[2], "Nature", "Japan", "$$"),
        (user_ids[3], "Landmark", "France", "$$"),
        (user_ids[4], "Island", "Greece", "$$$"),
    ]
    cursor.executemany("INSERT INTO user_preferences (user_id, preferred_category, preferred_country, budget) VALUES (?, ?, ?, ?)", preferences)

    conn.commit()
    conn.close()
    print(f"Seeded {len(ratings_data)} ratings and {len(preferences)} preferences.")


# ============================================================
# COLLABORATIVE FILTERING ENGINE (No Pandas)
# ============================================================

class CollaborativeFilter:
    def __init__(self):
        self.user_item_matrix = None
        self.similarity_matrix = None
        self.user_ids = []
        self.place_ids = []

    def build_matrix(self):
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, place_id, rating FROM ratings")
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return False

        # Get all unique users and places
        all_users = sorted(set(r[0] for r in rows))
        all_places = sorted(set(r[1] for r in rows))

        self.user_ids = all_users
        self.place_ids = all_places

        # Build matrix
        self.user_item_matrix = np.zeros((len(all_users), len(all_places)))
        for user_id, place_id, rating in rows:
            u_idx = all_users.index(user_id)
            p_idx = all_places.index(place_id)
            self.user_item_matrix[u_idx][p_idx] = rating

        # Compute cosine similarity
        self.similarity_matrix = cosine_similarity(self.user_item_matrix)
        return True

    def get_recommendations(self, user_id, n_recommendations=10):
        if self.user_item_matrix is None:
            if not self.build_matrix():
                return []

        if user_id not in self.user_ids:
            return self.get_popular_recommendations(n_recommendations)

        user_idx = self.user_ids.index(user_id)
        user_similarities = self.similarity_matrix[user_idx]

        similar_users_idx = np.argsort(user_similarities)[::-1][1:6]

        user_ratings = self.user_item_matrix[user_idx]
        predicted_ratings = np.zeros(len(self.place_ids))
        sim_sums = np.zeros(len(self.place_ids))

        for sim_idx in similar_users_idx:
            sim_score = user_similarities[sim_idx]
            if sim_score <= 0:
                continue
            neighbor_ratings = self.user_item_matrix[sim_idx]
            for i in range(len(self.place_ids)):
                if user_ratings[i] == 0 and neighbor_ratings[i] > 0:
                    predicted_ratings[i] += sim_score * neighbor_ratings[i]
                    sim_sums[i] += sim_score

        with np.errstate(divide="ignore", invalid="ignore"):
            predicted_ratings = np.divide(predicted_ratings, sim_sums)
            predicted_ratings = np.nan_to_num(predicted_ratings)

        unrated_mask = user_ratings == 0
        unrated_indices = np.where(unrated_mask)[0]

        if len(unrated_indices) == 0:
            return self.get_popular_recommendations(n_recommendations)

        rec_scores = [(self.place_ids[i], predicted_ratings[i]) for i in unrated_indices]
        rec_scores.sort(key=lambda x: x[1], reverse=True)

        top_place_ids = [int(pid) for pid, _ in rec_scores[:n_recommendations]]
        return top_place_ids

    def get_popular_recommendations(self, n=10):
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT place_id, AVG(rating) as avg_rating, COUNT(*) as count
            FROM ratings GROUP BY place_id ORDER BY avg_rating DESC, count DESC LIMIT ?
        """, (n,))
        results = [row[0] for row in cursor.fetchall()]
        conn.close()

        if not results:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM places ORDER BY rating DESC LIMIT ?", (n,))
            results = [row[0] for row in cursor.fetchall()]
            conn.close()

        return results

    def get_content_based_recommendations(self, user_id, n=10):
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("SELECT preferred_category, preferred_country FROM user_preferences WHERE user_id = ?", (user_id,))
        prefs = cursor.fetchone()

        if prefs:
            category, country = prefs
            cursor.execute("""
                SELECT id FROM places
                WHERE category = ? OR country = ?
                ORDER BY rating DESC LIMIT ?
            """, (category, country, n))
        else:
            cursor.execute("SELECT id FROM places ORDER BY rating DESC LIMIT ?", (n,))

        results = [row[0] for row in cursor.fetchall()]
        conn.close()
        return results

cf_engine = CollaborativeFilter()


# ============================================================
# AUTHENTICATION
# ============================================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


# ============================================================
# ROUTES
# ============================================================

@app.route("/")
def index():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM places ORDER BY rating DESC LIMIT 8")
    featured = [dict(row) for row in cursor.fetchall()]
    cursor.execute("SELECT DISTINCT country FROM places ORDER BY country")
    countries = [row[0] for row in cursor.fetchall()]
    cursor.execute("SELECT DISTINCT category FROM places ORDER BY category")
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    return render_template("index.html", featured=featured, countries=countries, categories=categories)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        full_name = request.form.get("full_name", "").strip()

        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return redirect(url_for("register"))

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username, email))
        if cursor.fetchone():
            flash("Username or email already exists.", "danger")
            conn.close()
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (username, email, password, full_name) VALUES (?, ?, ?, ?)",
            (username, email, hashed_password, full_name)
        )
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()

        session["user_id"] = user_id
        session["username"] = username
        flash("Account created successfully! Welcome aboard.", "success")
        return redirect(url_for("index"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash(f"Welcome back, {user['username']}!", "success")
            return redirect(url_for("index"))
        else:
            flash("Invalid username or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/recommendations")
@login_required
def recommendations():
    user_id = session["user_id"]
    conn = get_db()
    cursor = conn.cursor()

    cf_recommendations = cf_engine.get_recommendations(user_id, n_recommendations=12)
    cf_places = []
    if cf_recommendations:
        placeholders = ",".join(["?"] * len(cf_recommendations))
        cursor.execute(f"SELECT * FROM places WHERE id IN ({placeholders})", tuple(cf_recommendations))
        cf_places = [dict(row) for row in cursor.fetchall()]

    cb_recommendations = cf_engine.get_content_based_recommendations(user_id, n=8)
    cb_places = []
    if cb_recommendations:
        placeholders = ",".join(["?"] * len(cb_recommendations))
        cursor.execute(f"SELECT * FROM places WHERE id IN ({placeholders})", tuple(cb_recommendations))
        cb_places = [dict(row) for row in cursor.fetchall()]

    cursor.execute("""
        SELECT p.*, r.rating, r.review FROM places p
        JOIN ratings r ON p.id = r.place_id
        WHERE r.user_id = ? ORDER BY r.created_at DESC
    """, (user_id,))
    user_rated = [dict(row) for row in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT country FROM places ORDER BY country")
    countries = [row[0] for row in cursor.fetchall()]
    cursor.execute("SELECT DISTINCT category FROM places ORDER BY category")
    categories = [row[0] for row in cursor.fetchall()]

    conn.close()
    return render_template("recommendations.html", cf_places=cf_places, cb_places=cb_places,
                           user_rated=user_rated, countries=countries, categories=categories)


@app.route("/places")
def places():
    country = request.args.get("country", "").strip()
    category = request.args.get("category", "").strip()
    search = request.args.get("search", "").strip().lower()
    sort = request.args.get("sort", "rating")

    conn = get_db()
    cursor = conn.cursor()

    query = "SELECT * FROM places WHERE 1=1"
    params = []

    if country:
        query += " AND country = ?"
        params.append(country)
    if category:
        query += " AND category = ?"
        params.append(category)
    if search:
        query += " AND (LOWER(name) LIKE ? OR LOWER(city) LIKE ? OR LOWER(description) LIKE ?)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term, like_term])

    if sort == "rating":
        query += " ORDER BY rating DESC"
    elif sort == "name":
        query += " ORDER BY name ASC"
    elif sort == "country":
        query += " ORDER BY country ASC, name ASC"

    cursor.execute(query, params)
    all_places = [dict(row) for row in cursor.fetchall()]
    cursor.execute("SELECT DISTINCT country FROM places ORDER BY country")
    countries = [row[0] for row in cursor.fetchall()]
    cursor.execute("SELECT DISTINCT category FROM places ORDER BY category")
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()

    return render_template("places.html", places=all_places, countries=countries, categories=categories,
                           selected_country=country, selected_category=category, search=search, sort=sort)


@app.route("/place/<int:place_id>")
def place_detail(place_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM places WHERE id = ?", (place_id,))
    place = cursor.fetchone()

    if not place:
        flash("Place not found.", "danger")
        return redirect(url_for("places"))

    place = dict(place)
    cursor.execute("""
        SELECT r.rating, r.review, r.created_at, u.username, u.full_name
        FROM ratings r JOIN users u ON r.user_id = u.id
        WHERE r.place_id = ? ORDER BY r.created_at DESC
    """, (place_id,))
    reviews = [dict(row) for row in cursor.fetchall()]

    user_rating = None
    if "user_id" in session:
        cursor.execute("SELECT rating, review FROM ratings WHERE user_id = ? AND place_id = ?",
                       (session["user_id"], place_id))
        user_rating = cursor.fetchone()

    cursor.execute("""
        SELECT * FROM places WHERE id != ? AND (category = ? OR country = ?)
        ORDER BY rating DESC LIMIT 4
    """, (place_id, place["category"], place["country"]))
    similar = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return render_template("place_detail.html", place=place, reviews=reviews,
                           user_rating=user_rating, similar_places=similar)


@app.route("/rate_place", methods=["POST"])
@login_required
def rate_place():
    user_id = session["user_id"]
    place_id = request.form.get("place_id", type=int)
    rating = request.form.get("rating", type=float)
    review = request.form.get("review", "").strip()

    if not place_id or not rating or rating < 1 or rating > 5:
        flash("Invalid rating. Please provide a rating between 1 and 5.", "danger")
        return redirect(url_for("place_detail", place_id=place_id))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO ratings (user_id, place_id, rating, review)
        VALUES (?, ?, ?, ?)
    """, (user_id, place_id, rating, review))
    cursor.execute("SELECT AVG(rating) FROM ratings WHERE place_id = ?", (place_id,))
    avg = cursor.fetchone()[0]
    cursor.execute("UPDATE places SET rating = ? WHERE id = ?", (round(avg, 1), place_id))
    conn.commit()
    conn.close()
    cf_engine.build_matrix()
    flash("Your rating has been saved!", "success")
    return redirect(url_for("place_detail", place_id=place_id))


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Name, email, and message are required.", "danger")
            return redirect(url_for("contact"))

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO contacts (name, email, subject, message) VALUES (?, ?, ?, ?)",
                       (name, email, subject, message))
        conn.commit()
        conn.close()
        flash("Thank you for your message! We will get back to you soon.", "success")
        return redirect(url_for("contact"))

    return render_template("contact.html")


@app.route("/features")
def features():
    return render_template("features.html")


@app.route("/about")
def about():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM places")
    total_places = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM ratings")
    total_ratings = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(DISTINCT country) FROM places")
    total_countries = cursor.fetchone()[0]
    conn.close()
    return render_template("about.html", total_places=total_places, total_users=total_users,
                           total_ratings=total_ratings, total_countries=total_countries)


@app.route("/profile")
@login_required
def profile():
    user_id = session["user_id"]
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = dict(cursor.fetchone())
    cursor.execute("""
        SELECT p.*, r.rating, r.review, r.created_at FROM places p
        JOIN ratings r ON p.id = r.place_id
        WHERE r.user_id = ? ORDER BY r.created_at DESC
    """, (user_id,))
    rated_places = [dict(row) for row in cursor.fetchall()]
    cursor.execute("SELECT * FROM user_preferences WHERE user_id = ?", (user_id,))
    preferences = cursor.fetchone()
    if preferences:
        preferences = dict(preferences)
    conn.close()
    return render_template("profile.html", user=user, rated_places=rated_places, preferences=preferences)


@app.route("/update_preferences", methods=["POST"])
@login_required
def update_preferences():
    user_id = session["user_id"]
    category = request.form.get("category", "").strip()
    country = request.form.get("country", "").strip()
    budget = request.form.get("budget", "").strip()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM user_preferences WHERE user_id = ?", (user_id,))
    cursor.execute(
        "INSERT INTO user_preferences (user_id, preferred_category, preferred_country, budget) VALUES (?, ?, ?, ?)",
        (user_id, category or None, country or None, budget or None)
    )
    conn.commit()
    conn.close()
    flash("Preferences updated successfully!", "success")
    return redirect(url_for("profile"))


@app.route("/api/places")
def api_places():
    country = request.args.get("country", "").strip()
    category = request.args.get("category", "").strip()
    search = request.args.get("search", "").strip().lower()

    conn = get_db()
    cursor = conn.cursor()
    query = "SELECT * FROM places WHERE 1=1"
    params = []
    if country:
        query += " AND country = ?"
        params.append(country)
    if category:
        query += " AND category = ?"
        params.append(category)
    if search:
        query += " AND (LOWER(name) LIKE ? OR LOWER(city) LIKE ?)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term])
    query += " ORDER BY rating DESC"
    cursor.execute(query, params)
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(results)


@app.route("/api/countries")
def api_countries():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT country FROM places ORDER BY country")
    countries = [row[0] for row in cursor.fetchall()]
    conn.close()
    return jsonify(countries)


@app.route("/api/categories")
def api_categories():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT category FROM places ORDER BY category")
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    return jsonify(categories)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
