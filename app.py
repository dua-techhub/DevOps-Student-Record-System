import os
import sqlite3
from contextlib import closing
from flask import Flask, request, jsonify
import psycopg

def create_app():
    app = Flask(__name__)
    def db():
        url = os.getenv("DATABASE_URL")
        return psycopg.connect(url) if url else sqlite3.connect(os.getenv("SQLITE_PATH", "students.db"))
    def sql(query):
        return query.replace("?", "%s") if os.getenv("DATABASE_URL") else query
    with closing(db()) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS students (roll VARCHAR(40) PRIMARY KEY, name VARCHAR(100) NOT NULL)")
        conn.commit()
    @app.get("/")
    def home():
        return jsonify(service="Student Record System")
    @app.get("/health")
    def health():
        with closing(db()) as conn:
            conn.execute("SELECT 1")
        return jsonify(status="ok")
    @app.get("/students")
    def students():
        with closing(db()) as conn:
            rows = conn.execute("SELECT roll, name FROM students ORDER BY roll").fetchall()
        return jsonify([dict(roll=r[0], name=r[1]) for r in rows])
    @app.post("/students")
    def add():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Invalid JSON"), 400
        roll, name = data.get("roll"), data.get("name")
        if not isinstance(roll, str) or not isinstance(name, str) or not roll.strip() or not name.strip() or len(roll)>40 or len(name)>100:
            return jsonify(error="Invalid student"), 400
        with closing(db()) as conn:
            try:
                conn.execute(sql("INSERT INTO students VALUES (?, ?)"), (roll, name))
                conn.commit()
            except (sqlite3.IntegrityError, psycopg.IntegrityError):
                return jsonify(error="Duplicate roll"), 409
        return jsonify(roll=roll, name=name), 201
    @app.delete("/students/<roll>")
    def delete(roll):
        with closing(db()) as conn:
            result = conn.execute(sql("DELETE FROM students WHERE roll=?"), (roll,))
            conn.commit()
            return ("", 204) if result.rowcount else (jsonify(error="Not found"), 404)
    return app
