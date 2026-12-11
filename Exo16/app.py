# ==========================================================================
# Exercice 16 - Mini-application CRUD complète avec MySQL
# Cours slides 97-113 : Flask, Flask-MySQL, lecture et opérations CRUD
# TP7 slides 48-49 : mini-application CRUD complète
# L'interface reprend les fonctions du TP6 : recherche, impression, JSON et boutons
# ==========================================================================

from flask import Flask, render_template, request, redirect
from flaskext.mysql import MySQL

app = Flask(__name__)  # Cours slide 97
mysql = MySQL()        # Cours slide 99

app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'
mysql.init_app(app)  # Cours slide 100


def lire_personnes():
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM person ORDER BY id")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data


@app.route('/')
def index():
    data = lire_personnes()
    total = sum(person[3] or 0 for person in data)
    return render_template('index.html', data=data, lignes=len(data), total=total)


@app.route('/formAdd')
def formAdd():
    return render_template('formAdd.html')


@app.route('/addPerson', methods=['POST'])
def doAddPerson():
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM person")
    new_id = cursor.fetchone()[0]
    cursor.execute("INSERT INTO person VALUES (%s, %s, %s, %s)", (new_id, nom, prenom, points))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect('/')


@app.route('/formUpdate')
@app.route('/formUpdate/<int:person_id>')
def formUpdate(person_id=None):
    person = None
    if person_id is not None:
        conn = mysql.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM person WHERE id=%s", (person_id,))
        person = cursor.fetchone()
        cursor.close()
        conn.close()
    return render_template('formUpdate.html', person=person)


@app.route('/updatePerson', methods=['POST'])
def doUpdatePerson():
    person_id = request.form['valId']
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE person SET nom=%s, prenom=%s, points=%s WHERE id=%s", (nom, prenom, points, person_id))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect('/')


@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')


@app.route('/deletePerson', methods=['POST'])
def deletePerson():
    ids = request.form.getlist('ids')
    if not ids:
        single_id = request.form.get('valId')
        ids = [single_id] if single_id else []

    if ids:
        conn = mysql.connect()
        cursor = conn.cursor()
        placeholders = ','.join(['%s'] * len(ids))
        cursor.execute(f"DELETE FROM person WHERE id IN ({placeholders})", tuple(ids))
        conn.commit()
        cursor.close()
        conn.close()
    return redirect('/')


@app.route('/dataJson')
def dataJson():
    persons = lire_personnes()
    data = [{"id": p[0], "nom": p[1], "prenom": p[2], "points": p[3]} for p in persons]
    return render_template('dataJson.html', data=data)


if __name__ == '__main__':
    app.run(port=5000, debug=True)
