from flask import Flask, jsonify, request
from database import init_db, get_db

app=Flask(__name__)

@app.route('/')
def home():
    return "Backend working"

@app.route("/applications")
def get_applications():
    search=request.args.get('search', '')
    status=request.args.get('status', '')
    conn = get_db()
    query="SELECT * FROM applications WHERE 1 = 1"
    params=[]
    if search:
        query+=" AND company LIKE ?"
        params.append(f"%{search}%")
    if status:
        query+=" AND status = ?"
        params.append(status)
    query+=" ORDER BY date_applied DESC"
    rows=conn.execute(query, params).fetchall()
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

@app.route("/applications/<int:id>", methods=["PUT"])
def update_application(id):
    data=request.get_json()
    db=get_db()
    db.execute(
        'UPDATE applications SET status=?, notes=? WHERE id=?',
        (data.get('status'), data.get('notes'), id)
    )
    db.commit()
    db.close()
    return jsonify({'message': 'Updated successfully'})

@app.route("/applications/<int:id>", methods=['DELETE'])
def delete_application(id):
    db=get_db()
    db.execute(
        'DELETE FROM applications WHERE id=?',
        (id,)
    )
    db.commit()
    db.close()
    return jsonify({'message': 'Deleted successfully'})

@app.route('/dashboard', methods=['GET'])
def dashboard():
    db=get_db()
    row=db.execute(
        'SELECT status, COUNT(*) as count '
        'FROM applications '
        'GROUP BY status '
    ).fetchall()
    db.close()
    return jsonify([dict(r) for r in row])

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
