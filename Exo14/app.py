# ==========================================================================
# Exercice 14 - Ajout, modification et suppression avec MySQL
# Cours slides 97-108 : Flask, MySQL, formulaires POST et requêtes SQL
# TP7 slides 32-40 : insertion, mise à jour et suppression
# ==========================================================================

# Import Flask (Cours slide 97)
from flask import Flask, render_template, request, redirect
# Import Flask-MySQL (Cours slide 98)
from flaskext.mysql import MySQL

app = Flask(__name__)  # Serveur Web Flask (Cours slide 97)
mysql = MySQL()        # Connecteur MySQL (Cours slide 99)

# Connexion obligatoires (Cours slides 101-102)
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'
mysql.init_app(app)  # Liaison Flask/MySQL (Cours slide 100)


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
    cursor.execute(
        "INSERT INTO person VALUES (%s, %s, %s, %s)",
        (new_id, nom, prenom, points)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return redirect('/formAdd')


@app.route('/formUpdate')
def formUpdate():
    return render_template('formUpdate.html')


@app.route('/updatePerson', methods=['POST'])
def doUpdatePerson():
    person_id = request.form['valId']
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE person SET nom=%s, prenom=%s, points=%s WHERE id=%s",
        (nom, prenom, points, person_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return redirect('/formUpdate')


@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')


@app.route('/deletePerson', methods=['POST'])
def deletePerson():
    person_id = request.form['valId']

    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM person WHERE id=%s", (person_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect('/formDelete')


# Lancement du serveur Flask (Cours slide 97)
if __name__ == '__main__':
    app.run(port=5000, debug=True)
