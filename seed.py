from db import init_db, get_conn

# Edit these to match your area
COURSES = [
    ("H. Smith Richardson Golf Course", "Fairfield, CT"),
    ("Fairchild Wheeler Golf Course", "Fairfield, CT"),
    ("Longshore Golf Course", "Westport, CT"),
    ("Oak Hills Park Golf Course", "Norwalk, CT"),
]

def seed():
    init_db()
    with get_conn() as conn:
        # Avoid duplicates by clearing existing rows (simple for student project)
        conn.execute("DELETE FROM tee_times;")
        conn.execute("DELETE FROM courses;")

        for name, town in COURSES:
            conn.execute(
                "INSERT INTO courses (name, town) VALUES (?, ?)",
                (name, town),
            )
        conn.commit()

if __name__ == "__main__":
    seed()
    print("Seeded courses.")
    