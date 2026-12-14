# -*- coding: utf-8 -*-
# =====================================================================
# TP7 - PRAVAN - Persistance des données avec Flask + MySQL
# Exercice 16 : mini-application CRUD "Persons" (reprise du TP6, mais avec une vraie base de données)
# Fichier principal : app.py
# Notation des slides : "ch.6" = cours Chapitre 6 (Python/Flask), "ch.7" = cours Chapitre 7 (Base de données), "TP7" = énoncé du TP7
# Prérequis : MySQL démarré (port 3306), base db_persons et table person créées (voir database.sql)
# =====================================================================

import json  # Module json pour encoder les données en JSON (modules : ch.6 slides 46-50, JSON : ch.6 slide 33)
from flask import Flask, render_template, request, redirect  # Flask (ch.6 slide 98), render_template (ch.6 slide 113), request (ch.6 slide 132), redirect (ch.7 slides 108 et 110)
from flaskext.mysql import MySQL  # Le connecteur Flask-MySQL qui relie Flask à MySQL (ch.7 slides 94-99)

app = Flask(__name__)  # On instancie l'application Flask : notre serveur web (ch.6 slide 99)
mysql = MySQL()  # On crée une instance du connecteur Flask_MySQL (ch.7 slide 99)

app.config['MYSQL_DATABASE_HOST'] = 'localhost'  # Adresse de la machine où tourne MySQL (ch.7 slides 101-102)
app.config['MYSQL_DATABASE_PORT'] = 3306  # Port sur lequel MySQL écoute (ch.7 slides 101-102 et TP7 slide 2)
app.config['MYSQL_DATABASE_USER'] = 'root'  # Utilisateur MySQL demandé par l'énoncé (ch.7 slide 102 et TP7 slide 2)
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'  # Mot de passe MySQL demandé par l'énoncé (ch.7 slide 102 et TP7 slide 2)
app.config['MYSQL_DATABASE_DB'] = 'db_persons'  # Nom de la base de données à utiliser (ch.7 slides 101-102 et TP7 exercice 4)

mysql.init_app(app)  # On initialise le connecteur avec la configuration de l'application Flask (ch.7 slide 100)


def lire_personnes():  # Fonction qui lit toutes les lignes de la table person (fonctions : ch.6 slide 41)
    conn = mysql.connect()  # On se connecte à la base de données : conn est l'objet de connexion (ch.7 slide 103)
    cursor = conn.cursor()  # On crée un curseur : c'est lui qui exécute les requêtes SQL (ch.7 slide 103)
    cursor.execute("SELECT id, nom, prenom, points FROM person ORDER BY id")  # Requête SQL de lecture, triée par id (SELECT : TP7 exercice 10, ch.7 slide 103)
    data = cursor.fetchall()  # On récupère toutes les lignes : un tuple de tuples, ex. ((1, 'nom1', 'prenom1', 5.0), ...) (ch.7 slides 103-104)
    cursor.close()  # On ferme le curseur (ch.7 slide 103)
    conn.close()  # On ferme aussi la connexion pour ne pas laisser de connexions ouvertes (bonne pratique, non montrée dans les slides)
    return data  # La fonction renvoie les lignes lues (ch.6 slide 41)


def calculer_totaux(data):  # Fonction qui calcule le nombre de lignes et le total des points (ch.6 slide 41)
    lignes = len(data)  # len() donne le nombre de lignes lues dans la base (ch.6 slide 26)
    total = 0  # On initialise le total à 0 (variables : ch.6 slide 24)
    for d in data:  # Boucle for sur chaque ligne lue (boucles : ch.6 slide 38)
        total = total + d[3]  # d[3] est la colonne points de la ligne (accès par index d'un tuple : ch.6 slide 28)
    return lignes, total  # On renvoie les deux résultats (ch.6 slide 41)


def nombre_propre(valeur):  # Fonction qui transforme 5.0 en 5 pour un affichage plus propre (ch.6 slide 41)
    if valeur == int(valeur):  # Si le nombre n'a pas de partie décimale (conditions : ch.6 slides 35-36)
        return int(valeur)  # On renvoie un entier (5.0 devient 5)
    return valeur  # Sinon on garde le nombre décimal tel quel


@app.route("/")  # Route "/" : page d'accueil (ch.6 slides 105-108)
def index():  # Fonction appelée quand on visite localhost:5000 (ch.6 slide 102)
    data = lire_personnes()  # On lit les personnes dans MySQL (ch.7 slide 103)
    lignes, total = calculer_totaux(data)  # On calcule le nombre de lignes et le total des points (ch.6 slide 41)
    return render_template("index.html", data=data, lignes=lignes, points=nombre_propre(total))  # On envoie les données au template index.html (ch.7 slide 103, ch.6 slide 126)


@app.route("/formAdd")  # Route qui affiche le formulaire d'ajout (ch.6 slides 105-108)
def formAdd():  # Fonction associée à /formAdd
    return render_template("formAdd.html")  # On renvoie le template formAdd.html (ch.6 slide 113)


@app.route("/addPerson", methods=["POST"])  # Route qui reçoit le formulaire d'ajout, en POST (ch.6 slide 132, ch.7 slide 108)
def addPerson():  # Fonction associée à /addPerson
    nom = request.form["valNom"].strip()  # On lit le champ name="valNom" du formulaire ; strip() enlève les espaces autour (ch.6 slide 132)
    prenom = request.form["valPrenom"].strip()  # On lit le champ name="valPrenom" (ch.6 slide 132)
    points = request.form["valPoints"].strip().replace(",", ".")  # On lit le champ name="valPoints" ; on accepte la virgule décimale (ch.6 slide 132)
    if nom == "" or prenom == "" or not points.replace(".", "", 1).isdigit():  # Si un champ est vide ou si les points ne sont pas un nombre (conditions et opérateurs logiques : ch.6 slides 34-36)
        return redirect("/formAdd")  # On revient au formulaire sans rien insérer (redirect : ch.7 slide 108)

    conn = mysql.connect()  # On se connecte à la base de données (ch.7 slide 108)
    cursor = conn.cursor()  # On crée un curseur (ch.7 slide 108)

    cursor.execute("SELECT MAX(id) FROM person")  # On cherche le plus grand id existant : max(id) donne la valeur maximale de la colonne id (TP7 slide 33)
    max_id = cursor.fetchall()[0][0]  # Le résultat est un tuple de tuples : [0][0] récupère la première valeur (TP7 slide 33)
    if max_id is None:  # Si la table est vide, MAX(id) vaut None (conditions : ch.6 slide 35)
        max_id = 0  # Dans ce cas, on part de 0 pour que le premier id soit 1
    new_id = max_id + 1  # Le nouvel id est le dernier id + 1 (TP7 slide 33)

    cursor.execute("INSERT INTO person VALUES (%s, %s, %s, %s)", (new_id, nom, prenom, float(points)))  # Requête SQL d'insertion (INSERT : TP7 exercice 10). Les %s sont remplacés en toute sécurité par les valeurs du tuple : meilleure pratique que de concaténer du texte comme au slide 108, car cela évite les injections SQL
    conn.commit()  # On confirme la requête : sans commit, l'insertion n'est pas enregistrée dans la base (ch.7 slides 108 et 110)
    cursor.close()  # On ferme le curseur (ch.7 slide 108)
    conn.close()  # On ferme la connexion (bonne pratique)

    return redirect("/")  # Au lieu de renvoyer un template, on redirige vers la route "/" qui réaffiche le tableau à jour (ch.7 slides 108 et 110, schéma du TP7 slide 49)


@app.route("/formUpdate")  # Route qui affiche le formulaire de mise à jour (ch.6 slides 105-108)
def formUpdate():  # Fonction associée à /formUpdate
    return render_template("formUpdate.html")  # On renvoie le template formUpdate.html (ch.6 slide 113)


@app.route("/updatePerson", methods=["POST"])  # Route qui reçoit le formulaire de mise à jour, en POST (TP7 slide 37)
def updatePerson():  # Fonction associée à /updatePerson
    id_saisi = request.form["valId"].strip()  # On lit le champ name="valId" : l'id de la personne à modifier (ch.6 slide 132)
    nom = request.form["valNom"].strip()  # On lit le nouveau nom (ch.6 slide 132)
    prenom = request.form["valPrenom"].strip()  # On lit le nouveau prénom (ch.6 slide 132)
    points = request.form["valPoints"].strip().replace(",", ".")  # On lit les nouveaux points (ch.6 slide 132)
    if not id_saisi.isdigit() or nom == "" or prenom == "" or not points.replace(".", "", 1).isdigit():  # On vérifie que l'id est un entier, que les champs ne sont pas vides et que les points sont un nombre (ch.6 slides 34-36)
        return redirect("/formUpdate")  # Saisie invalide : on revient au formulaire (ch.7 slide 108)

    conn = mysql.connect()  # On se connecte à la base de données (TP7 slide 37)
    cursor = conn.cursor()  # On crée un curseur (TP7 slide 37)
    cursor.execute("UPDATE person SET nom=%s, prenom=%s, points=%s WHERE id=%s", (nom, prenom, float(points), int(id_saisi)))  # Requête SQL de modification : seule la ligne qui a cet id est changée (UPDATE : TP7 exercice 10)
    conn.commit()  # On confirme la modification (TP7 slide 37)
    cursor.close()  # On ferme le curseur (TP7 slide 37)
    conn.close()  # On ferme la connexion (bonne pratique)

    return redirect("/")  # On retourne à l'accueil, comme dans le schéma du TP7 (slide 49)


@app.route("/formDelete")  # Route qui affiche le formulaire de suppression (ch.6 slides 105-108)
def formDelete():  # Fonction associée à /formDelete
    return render_template("formDelete.html")  # On renvoie le template formDelete.html (ch.6 slide 113)


@app.route("/deletePerson", methods=["POST"])  # Route qui reçoit le formulaire de suppression, en POST (TP7 slide 41)
def deletePerson():  # Fonction associée à /deletePerson
    id_saisi = request.form["valId"].strip()  # On lit le champ name="valId" : l'id de la personne à supprimer (ch.6 slide 132)
    if not id_saisi.isdigit():  # Si ce n'est pas un entier (conditions : ch.6 slide 35)
        return redirect("/formDelete")  # On revient au formulaire sans rien supprimer (ch.7 slide 108)

    conn = mysql.connect()  # On se connecte à la base de données (TP7 slide 41)
    cursor = conn.cursor()  # On crée un curseur (TP7 slide 41)
    cursor.execute("DELETE FROM person WHERE id=%s", (int(id_saisi),))  # Requête SQL de suppression : seule la ligne qui a cet id est supprimée (DELETE : TP7 exercice 10)
    conn.commit()  # On confirme la suppression (TP7 slide 41)
    cursor.close()  # On ferme le curseur (TP7 slide 41)
    conn.close()  # On ferme la connexion (bonne pratique)

    return redirect("/")  # On retourne à l'accueil (TP7 slide 49)


@app.route("/dataJson")  # Route du bouton "Console Tableau" : affiche le contenu de la table en JSON (TP6 slide 9)
def dataJson():  # Fonction associée à /dataJson
    data = lire_personnes()  # On lit les personnes dans MySQL (ch.7 slide 103)
    lignes, total = calculer_totaux(data)  # Nombre de lignes et total des points (ch.6 slide 41)
    persons = []  # Liste vide qui contiendra un dictionnaire par personne (listes : ch.6 slide 26)
    for d in data:  # Boucle for sur chaque ligne lue (ch.6 slide 38)
        persons.append({"nom": d[1], "prenom": d[2], "points": nombre_propre(d[3])})  # On transforme chaque tuple en dictionnaire nom/prenom/points (dictionnaires : ch.6 slide 31)
    donnees = {"data": persons, "lignes": lignes, "points": nombre_propre(total)}  # Dictionnaire qui regroupe les 3 variables persons, lignes et points (ch.6 slides 31-32)
    data_json = json.dumps(donnees)  # json.dumps() transforme le dictionnaire en texte JSON (ch.6 slide 33)
    return render_template("dataJson.html", data_json=data_json)  # On envoie le texte JSON au template dataJson.html (ch.6 slides 126 et 128)


if __name__ == "__main__":  # Ce bloc s'exécute seulement quand on lance directement "py app.py" (structure d'un programme : ch.6 slide 56)
    app.run(debug=True)  # On démarre le serveur Flask sur le port 5000 (ch.6 slides 89-92 ; ch.7 slides 99-103)
