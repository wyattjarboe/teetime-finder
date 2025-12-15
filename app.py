# Create a virtual environment (macOS/Linux)

# python3 -m venv .venv

# source .venv/bin/activate



# If on Windows (PowerShell)

# python -m venv .venv

# .\.venv\Scripts\Activate.ps1



# Upgrade pip and install Flask

# python -m pip install --upgrade pip

# pip install Flask



from flask import Flask, render_template, request, redirect, url_for
from urllib.parse import urlencode
from db import init_db, get_conn

app = Flask(__name__)

# Initialize DB when the app starts
init_db()

# ---------- Helpers ----------
def fetch_courses():
    with get_conn() as conn:
        return conn.execute("SELECT * FROM courses ORDER BY town, name").fetchall()

def fetch_teetimes(course_id=None, date=None, status=None):
    query = """
        SELECT t.*, c.name AS course_name, c.town AS course_town
        FROM tee_times t
        JOIN courses c ON c.id = t.course_id
        WHERE 1=1
    """
    params = []

    if course_id:
        query += " AND t.course_id=?"
        params.append(int(course_id))
    if date:
        query += " AND t.date=?"
        params.append(date)
    if status:
        query += " AND t.status=?"
        params.append(status)

    query += " ORDER BY t.date, t.time"

    with get_conn() as conn:
        return conn.execute(query, params).fetchall()

def golfnow_search_url(location: str, date: str, players: int, radius: int) -> str:
    """
    Redirect user to GolfNow search page with query params.
    NOTE: This does NOT scrape GolfNow; it only opens their official results page.
    """
    base = "https://www.golfnow.com/tee-times/search"
    params = {
        "q": location,       # town/zip text search
        "date": date,        # YYYY-MM-DD
        "players": players,  # 1-4
        "radius": radius     # miles
    }
    return f"{base}?{urlencode(params)}"

# ---------- Routes ----------
@app.route("/")
def index():
    courses = fetch_courses()

    course_id = request.args.get("course_id") or None
    date = request.args.get("date") or None
    status = request.args.get("status") or None

    teetimes = fetch_teetimes(course_id=course_id, date=date, status=status)

    # Defaults for GolfNow form (edit if you want)
    default_location = "Fairfield, CT"
    default_radius = 15
    default_players = 2

    return render_template(
        "index.html",
        courses=courses,
        teetimes=teetimes,
        default_location=default_location,
        default_radius=default_radius,
        default_players=default_players,
    )

@app.route("/golfnow")
def golfnow():
    location = request.args.get("location", "Fairfield, CT")
    date = request.args.get("date", "")
    players = int(request.args.get("players", 2))
    radius = int(request.args.get("radius", 15))

    # basic guardrails
    players = max(1, min(players, 4))
    radius = max(1, min(radius, 100))

    if not date:
        # if no date provided, go back home
        return redirect(url_for("index"))

    return redirect(golfnow_search_url(location, date, players, radius))

@app.route("/add", methods=["GET", "POST"])
def add_teetime():
    courses = fetch_courses()

    if request.method == "POST":
        course_id = int(request.form["course_id"])
        date = request.form["date"]
        time = request.form["time"]
        players = int(request.form["players"])
        status = request.form.get("status", "open")
        notes = request.form.get("notes", "")

        # Simple validation
        players = max(1, min(players, 4))
        status = status if status in ("open", "taken") else "open"

        with get_conn() as conn:
            conn.execute(
                """
                INSERT INTO tee_times (course_id, date, time, players, status, notes)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (course_id, date, time, players, status, notes),
            )
            conn.commit()

        return redirect(url_for("index"))

    return render_template("add_teetime.html", courses=courses)

@app.route("/toggle/<int:teetime_id>", methods=["POST"])
def toggle(teetime_id: int):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT status FROM tee_times WHERE id=?",
            (teetime_id,),
        ).fetchone()

        if row:
            new_status = "taken" if row["status"] == "open" else "open"
            conn.execute(
                "UPDATE tee_times SET status=? WHERE id=?",
                (new_status, teetime_id),
            )
            conn.commit()

    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
