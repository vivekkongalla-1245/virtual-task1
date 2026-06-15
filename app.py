from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

DB = "notes.db"


# =========================
# DATABASE
# =========================

def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS notes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        category TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


init_db()


# =========================
# HOME
# =========================

@app.route("/")
def home():
    return render_template("index.html")


# =========================
# GET NOTES
# =========================

@app.route("/notes")
def notes():

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    cur = conn.cursor()

    cur.execute("""
    SELECT *
    FROM notes
    ORDER BY id DESC
    """)

    rows = [dict(row) for row in cur.fetchall()]

    conn.close()

    return jsonify(rows)


# =========================
# SAVE NOTE
# =========================

@app.route("/save", methods=["POST"])
def save():

    data = request.get_json()

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()
    category = data.get("category", "Personal")
    note_id = data.get("id")

    if not title:
        return jsonify({
            "success": False,
            "message": "Title is required"
        })

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    # UPDATE
    if note_id:

        cur.execute("""
        UPDATE notes
        SET
            title=?,
            content=?,
            category=?
        WHERE id=?
        """, (
            title,
            content,
            category,
            note_id
        ))

    # INSERT
    else:

        created_at = datetime.now().strftime(
            "%d %b %Y %I:%M %p"
        )

        cur.execute("""
        INSERT INTO notes
        (
            title,
            content,
            category,
            created_at
        )
        VALUES
        (
            ?,?,?,?
        )
        """, (
            title,
            content,
            category,
            created_at
        ))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Note saved successfully"
    })


# =========================
# DELETE NOTE
# =========================

@app.route("/delete/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
    DELETE FROM notes
    WHERE id=?
    """, (note_id,))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Note deleted"
    })


# =========================
# DASHBOARD STATS
# =========================

@app.route("/stats")
def stats():

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    # total notes
    cur.execute("""
    SELECT COUNT(*)
    FROM notes
    """)
    total_notes = cur.fetchone()[0]

    # work notes
    cur.execute("""
    SELECT COUNT(*)
    FROM notes
    WHERE category='Work'
    """)
    work = cur.fetchone()[0]

    # personal notes
    cur.execute("""
    SELECT COUNT(*)
    FROM notes
    WHERE category='Personal'
    """)
    personal = cur.fetchone()[0]

    # study notes
    cur.execute("""
    SELECT COUNT(*)
    FROM notes
    WHERE category='Study'
    """)
    study = cur.fetchone()[0]

    conn.close()

    return jsonify({
        "total": total_notes,
        "work": work,
        "personal": personal,
        "study": study
    })


# =========================
# SEARCH API
# =========================

@app.route("/search")
def search():

    query = request.args.get("q", "")

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    cur = conn.cursor()

    cur.execute("""
    SELECT *
    FROM notes
    WHERE
        title LIKE ?
        OR content LIKE ?
    ORDER BY id DESC
    """, (
        f"%{query}%",
        f"%{query}%"
    ))

    rows = [dict(row) for row in cur.fetchall()]

    conn.close()

    return jsonify(rows)


# =========================
# RECENT NOTES
# =========================

@app.route("/recent")
def recent():

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    cur = conn.cursor()

    cur.execute("""
    SELECT *
    FROM notes
    ORDER BY id DESC
    LIMIT 5
    """)

    rows = [dict(row) for row in cur.fetchall()]

    conn.close()

    return jsonify(rows)


# =========================
# CATEGORY FILTER
# =========================

@app.route("/category/<name>")
def category(name):

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    cur = conn.cursor()

    cur.execute("""
    SELECT *
    FROM notes
    WHERE category=?
    ORDER BY id DESC
    """, (name,))

    rows = [dict(row) for row in cur.fetchall()]

    conn.close()

    return jsonify(rows)


# =========================
# EXPORT NOTES
# =========================

@app.route("/export")
def export_notes():

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    cur = conn.cursor()

    cur.execute("""
    SELECT *
    FROM notes
    ORDER BY id DESC
    """)

    notes = [dict(row) for row in cur.fetchall()]

    conn.close()

    return jsonify({
        "exported_at":
            datetime.now().strftime(
                "%d-%m-%Y %H:%M"
            ),
        "notes": notes
    })


# =========================
# HEALTH CHECK
# =========================

@app.route("/health")
def health():

    return jsonify({
        "status": "running",
        "app": "Notes Pro Enterprise"
    })


# =========================
# MAIN
# =========================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )