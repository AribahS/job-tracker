from flask import Flask, jsonify, request
from database import init_db, get_db

app=Flask(__name__)

@app.route('/')
def home():
    return "Backend working"

@app.route("/applications")
def get_applications():
    conn = get_db()
    rows=conn.execute("SELECT * FROM applications").fetchall()
    conn.close()
    applications = [dict(row) for row in rows]
    return jsonify(applications)

@app.route("/applications", methods=["POST"])
def add_application():
    data=request.json
    conn=get_db()
    conn.execute("""
                 INSERT INTO applications
                 (company, role, status, date_applied, notes)
                 VALUES (?,?,?,?,?)
                 """,
                 (
                 data["company"],
                 data["role"],
                 data["status"],
                 data["date_applied"],
                 data.get("notes")
                 ))
    conn.commit()
    conn.close()
    return jsonify({"message": "Application added successfully"}), 201

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
