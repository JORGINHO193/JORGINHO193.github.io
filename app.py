from flask import Flask, render_template, request, redirect, url_for, flash, send_file
import sqlite3
import csv
import io
import os

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "scouting.db")

app = Flask(__name__)
app.secret_key = "k7-secret-key"

# ---------------- DB ----------------
def crear_tabla():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS jugadores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            edad INTEGER,
            posicion TEXT,
            nacionalidad TEXT,
            club TEXT
        )
    """)
    con.commit()
    con.close()

def query_all(posicion=None, edad=None):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    query = "SELECT * FROM jugadores WHERE 1=1"
    params = []
    if posicion:
        query += " AND posicion LIKE ?"
        params.append(f"%{posicion}%")
    if edad:
        query += " AND edad = ?"
        params.append(edad)
    query += " ORDER BY id DESC"
    cur.execute(query, params)
    rows = cur.fetchall()
    con.close()
    return rows

def insert_jugador(data):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""
        INSERT INTO jugadores (nombre, edad, posicion, nacionalidad, club)
        VALUES (?, ?, ?, ?, ?)
    """, data)
    con.commit()
    con.close()

def get_jugador(jid):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("SELECT * FROM jugadores WHERE id = ?", (jid,))
    row = cur.fetchone()
    con.close()
    return row

def update_jugador(jid, data):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""
        UPDATE jugadores
        SET nombre = ?, edad = ?, posicion = ?, nacionalidad = ?, club = ?
        WHERE id = ?
    """, data + (jid,))
    con.commit()
    con.close()

def delete_jugador(jid):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("DELETE FROM jugadores WHERE id = ?", (jid,))
    con.commit()
    con.close()

# ---------------- RUTAS ----------------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        edad = request.form.get("edad", "").strip()
        posicion = request.form.get("posicion", "").strip()
        nacionalidad = request.form.get("nacionalidad", "").strip()
        club = request.form.get("club", "").strip()

        if not nombre:
            flash("El nombre es obligatorio.", "warning")
            return redirect(url_for("index"))

        edad_val = int(edad) if edad.isdigit() else None
        insert_jugador((nombre, edad_val, posicion, nacionalidad, club))
        flash("Jugador agregado.", "success")
        return redirect(url_for("index"))

    # GET
    posicion = request.args.get("posicion", "").strip()
    edad = request.args.get("edad", "").strip()
    jugadores = query_all(posicion, edad)
    return render_template("index.html", jugadores=jugadores, posicion=posicion, edad=edad)

@app.route("/edit/<int:jugador_id>", methods=["GET", "POST"])
def edit(jugador_id):
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        edad = request.form.get("edad", "").strip()
        posicion = request.form.get("posicion", "").strip()
        nacionalidad = request.form.get("nacionalidad", "").strip()
        club = request.form.get("club", "").strip()

        if not nombre:
            flash("El nombre es obligatorio.", "warning")
            return redirect(url_for("edit", jugador_id=jugador_id))

        edad_val = int(edad) if edad.isdigit() else None
        update_jugador(jugador_id, (nombre, edad_val, posicion, nacionalidad, club))
        flash("Jugador actualizado.", "success")
        return redirect(url_for("index"))

    row = get_jugador(jugador_id)
    if not row:
        flash("Jugador no encontrado.", "danger")
        return redirect(url_for("index"))
    return render_template("edit.html", jugador=row)

@app.route("/delete/<int:jugador_id>", methods=["POST"])
def delete(jugador_id):
    delete_jugador(jugador_id)
    flash("Jugador eliminado.", "success")
    return redirect(url_for("index"))

@app.route("/export-csv")
def export_csv():
    rows = query_all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "nombre", "edad", "posicion", "nacionalidad", "club"])
    for r in rows:
        writer.writerow(r)
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode("utf-8")),
        mimetype="text/csv",
        as_attachment=True,
        download_name="k7_scouting_export.csv"
    )

if __name__ == "__main__":
    crear_tabla()
    app.run(host="0.0.0.0", port=5000, debug=True)

