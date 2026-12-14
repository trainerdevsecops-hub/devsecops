import os
import pickle
import sqlite3
from flask import Flask, request, jsonify
from flasgger import Swagger

app = Flask(__name__)

SECRET_KEY = "super-secret-dev-key-12345"
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
DATABASE_URL = "sqlite:////tmp/capstone.db"

app.config["SECRET_KEY"] = SECRET_KEY
app.config["DEBUG"] = True

def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            job TEXT NOT NULL
        )
    """)
    conn.execute("INSERT OR IGNORE INTO users (username, job) VALUES (?, ?)", ("alice", "trainer"))
    conn.execute("INSERT OR IGNORE INTO users (username, job) VALUES (?, ?)", ("bob", "trainee"))
    conn.commit()

def get_db_connection():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    init_db(conn)
    return conn


@app.route("/user/<username>")
def get_user(username):
    """
    Get user by username
    ---
    tags:
      - Users
    parameters:
      - in: path
        name: username
        type: string
        required: true
        description: Username to look up
    responses:
      200:
        description: A list of matching users
        schema:
          type: array
          items:
            type: object
    """
    conn = get_db_connection()
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    try:
        result = conn.execute(query).fetchall()
    except sqlite3.OperationalError:
        result = []
    conn.close()
    return jsonify([dict(r) for r in result])


@app.route("/import", methods=["POST"])
def import_data():
    """
    Import serialized data
    ---
    tags:
      - Import
    consumes:
      - application/octet-stream
    parameters:
      - in: body
        name: body
        required: true
        description: Pickle-serialized object to import
        schema:
          type: object
    responses:
      200:
        description: Imported object representation
        schema:
          type: object
          properties:
            imported:
              type: string
    """
    data = request.get_data()
    obj = pickle.loads(data)
    return jsonify({"imported": str(obj)})


@app.route("/file")
def read_file():
    """
    Read file content
    ---
    tags:
      - File
    parameters:
      - in: query
        name: f
        type: string
        required: false
        default: .env
        description: Filename to read
    responses:
      200:
        description: File content
        schema:
          type: object
          properties:
            content:
              type: string
      404:
        description: File not found or unreadable
        schema:
          type: object
          properties:
            error:
              type: string
    """
    filename = request.args.get("f", ".env")
    base = ("/app")
    path = os.path.join(base, filename)
    try:
        with open(path, "r") as fh:
            content = fh.read()
    except Exception as exc:
        return jsonify({"error": str(exc)}), 404
    return jsonify({"content": content})


@app.route("/debug/env")
def debug_env():
    """
    Debug environment info
    ---
    tags:
      - Debug
    responses:
      200:
        description: Environment variables and secrets
        schema:
          type: object
          properties:
            SECRET_KEY:
              type: string
            AWS_ACCESS_KEY_ID:
              type: string
            DATABASE_URL:
              type: string
            ENV:
              type: object
    """
    return jsonify({
        "SECRET_KEY": SECRET_KEY,
        "AWS_ACCESS_KEY_ID": AWS_ACCESS_KEY_ID,
        "DATABASE_URL": DATABASE_URL,
        "ENV": dict(os.environ),
    })


@app.route("/admin/users")
def admin_users():
    """
    List all users
    ---
    tags:
      - Admin
    responses:
      200:
        description: A list of all users
        schema:
          type: array
          items:
            type: object
    """
    conn = get_db_connection()
    users = conn.execute("SELECT * FROM users").fetchall()
    conn.close()
    return jsonify([dict(u) for u in users])


@app.route("/health")
def health():
    """
    Health check
    ---
    tags:
      - Health
    responses:
      200:
        description: Service is healthy
        schema:
          type: object
          properties:
            status:
              type: string
    """
    return jsonify({"status": "ok"})

swagger = Swagger(app, parse=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)