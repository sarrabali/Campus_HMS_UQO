from flask import Flask, render_template, request
import requests
import time

app = Flask(__name__, template_folder='.', static_folder='.', static_url_path='/static')
stats = {
    "total_requetes": 0,
    "requetes_reussies": 0,
    "requetes_echouees": 0,
    "temps_reponse": [],
    "requetes_par_type": {
        "cours": 0,
        "etudiant": 0,
        "professeur": 0,
        "specialite": 0
    }
}

ONTOP_SPARQL_URL = "http://localhost:8080/sparql"

PREFIX = """
PREFIX : <http://example.org/campus-hms#>
"""

def sparql_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')

def run_sparql(query: str):
    response = requests.get(
        ONTOP_SPARQL_URL,
        params={"query": PREFIX + query},
        headers={"Accept": "application/sparql-results+json"},
        timeout=15
    )
    response.raise_for_status()
    data = response.json()
    return data.get("results", {}).get("bindings", [])

def get_value(row, var_name):
    return row.get(var_name, {}).get("value", "")

def get_student_courses(code_etudiant: str):
    code = sparql_escape(code_etudiant)

    query = f"""
    SELECT ?codeCours ?nomCours ?noteFinale
    WHERE {{
      ?e a :Etudiant ;
         :aCodeEtudiant ?codeEtu ;
         :aInscription ?i .

      ?i :inscritDansCours ?c .

      OPTIONAL {{ ?i :aNoteFinale ?noteFinale . }}

      ?c :aCodeCours ?codeCours ;
         :aNomCours ?nomCours .

      FILTER(LCASE(STR(?codeEtu)) = LCASE("{code}"))
    }}
    ORDER BY ?codeCours
    """

    rows = run_sparql(query)

    cours_list = []
    for row in rows:
        code_cours = get_value(row, "codeCours")
        nom_cours = get_value(row, "nomCours")
        note_finale = get_value(row, "noteFinale")

        if note_finale:
            cours_list.append(f"{code_cours} - {nom_cours} - Note finale : {note_finale}")
        else:
            cours_list.append(f"{code_cours} - {nom_cours}")

    return cours_list

def search_cours(term: str):
    term_escaped = sparql_escape(term.strip())

    if len(term_escaped) < 2:
        return None

    query = f"""
    SELECT DISTINCT ?codeCours ?nomCours ?nomProf ?prenomProf
    WHERE {{
      ?c a :Cours ;
         :aCodeCours ?codeCours ;
         :aNomCours ?nomCours .

      ?p a :Professeur ;
         :enseigneCours ?c ;
         :aNom ?nomProf ;
         :aPrenom ?prenomProf .

      FILTER(
        CONTAINS(LCASE(STR(?codeCours)), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(STR(?nomCours)), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(STR(?nomProf)), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(STR(?prenomProf)), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(CONCAT(STR(?prenomProf), " ", STR(?nomProf))), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(CONCAT(STR(?nomProf), " ", STR(?prenomProf))), LCASE("{term_escaped}"))
      )
    }}
    ORDER BY ?codeCours
    """

    rows = run_sparql(query)

    if not rows:
        return None

    lignes = []

    for index, row in enumerate(rows, start=1):
        code_cours = get_value(row, "codeCours")
        nom_cours = get_value(row, "nomCours")
        nom_prof = get_value(row, "nomProf")
        prenom_prof = get_value(row, "prenomProf")

        lignes.extend([
            f"Cours {index}",
            f"Code : {code_cours}",
            f"Nom : {nom_cours}",
            f"Professeur : {prenom_prof} {nom_prof}",
            "--------------------"
        ])

    return {
        "titre": f"Résultat cours ({len(rows)} trouvé(s))",
        "lignes": lignes
    }

def search_etudiant(term: str):
    term_escaped = sparql_escape(term.strip())
    term_lower = term.strip().lower()

    if len(term_escaped) < 2 and term_lower not in ["master", "bachelor"]:
        return None

    if term_lower in ["master", "bachelor"]:
        filter_part = f'FILTER(LCASE(STR(?niveau)) = LCASE("{term_escaped}"))'
    else:
        filter_part = f"""
        FILTER(
          CONTAINS(LCASE(STR(?codeEtudiant)), LCASE("{term_escaped}")) ||
          CONTAINS(LCASE(STR(?nom)), LCASE("{term_escaped}")) ||
          CONTAINS(LCASE(STR(?prenom)), LCASE("{term_escaped}")) ||
          CONTAINS(LCASE(STR(?email)), LCASE("{term_escaped}")) ||
          CONTAINS(LCASE(CONCAT(STR(?prenom), " ", STR(?nom))), LCASE("{term_escaped}")) ||
          CONTAINS(LCASE(CONCAT(STR(?nom), " ", STR(?prenom))), LCASE("{term_escaped}"))
        )
        """

    query = f"""
    SELECT DISTINCT ?codeEtudiant ?nom ?prenom ?email ?niveau ?nomSpecialite
    WHERE {{
      ?e a :Etudiant ;
         :aCodeEtudiant ?codeEtudiant ;
         :aNom ?nom ;
         :aPrenom ?prenom ;
         :aEmail ?email ;
         :aNiveau ?niveau ;
         :appartientASpecialite ?s .

      ?s :aNomSpecialite ?nomSpecialite .

      {filter_part}
    }}
    ORDER BY ?nom ?prenom
    """

    rows = run_sparql(query)

    if not rows:
        return None

    lignes = []

    for index, row in enumerate(rows, start=1):
        code_etudiant = get_value(row, "codeEtudiant")
        nom = get_value(row, "nom")
        prenom = get_value(row, "prenom")
        email = get_value(row, "email")
        niveau = get_value(row, "niveau")
        specialite = get_value(row, "nomSpecialite")

        cours_list = get_student_courses(code_etudiant)

        lignes.extend([
            f"Étudiant {index}",
            f"Code étudiant : {code_etudiant}",
            f"Nom : {nom}",
            f"Prénom : {prenom}",
            f"Email : {email}",
            f"Niveau : {niveau}",
            f"Spécialité : {specialite}",
        ])

        if cours_list:
            lignes.append("Cours suivis :")
            for cours in cours_list:
                lignes.append(f"• {cours}")
        else:
            lignes.append("Cours suivis : Aucun")

        lignes.append("--------------------")

    return {
        "titre": f"Résultat étudiant ({len(rows)} trouvé(s))",
        "lignes": lignes
    }

def search_professeur(term: str):
    term_escaped = sparql_escape(term.strip())

    if len(term_escaped) < 2:
        return None

    query = f"""
    SELECT DISTINCT ?nom ?prenom ?email ?nomSpecialite ?codeCours ?nomCours
    WHERE {{
      ?p a :Professeur ;
         :aNom ?nom ;
         :aPrenom ?prenom ;
         :aEmail ?email ;
         :appartientASpecialite ?s ;
         :enseigneCours ?c .

      ?s :aNomSpecialite ?nomSpecialite .
      ?c :aCodeCours ?codeCours ;
         :aNomCours ?nomCours .

      FILTER(
        CONTAINS(LCASE(STR(?nom)), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(STR(?prenom)), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(STR(?email)), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(CONCAT(STR(?prenom), " ", STR(?nom))), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(CONCAT(STR(?nom), " ", STR(?prenom))), LCASE("{term_escaped}"))
      )
    }}
    ORDER BY ?nom ?prenom ?codeCours
    """

    rows = run_sparql(query)

    if not rows:
        return None

    profs = {}

    for row in rows:
        nom = get_value(row, "nom")
        prenom = get_value(row, "prenom")
        email = get_value(row, "email")
        specialite = get_value(row, "nomSpecialite")
        code_cours = get_value(row, "codeCours")
        nom_cours = get_value(row, "nomCours")

        key = (nom, prenom, email, specialite)

        if key not in profs:
            profs[key] = []

        if code_cours or nom_cours:
            cours_text = f"{code_cours} - {nom_cours}"
            if cours_text not in profs[key]:
                profs[key].append(cours_text)

    lignes = []

    for index, ((nom, prenom, email, specialite), cours_list) in enumerate(profs.items(), start=1):
        cours_text = ", ".join(cours_list) if cours_list else "Aucun"

        lignes.extend([
            f"Professeur {index}",
            f"Nom : {nom}",
            f"Prénom : {prenom}",
            f"Email : {email}",
            f"Spécialité : {specialite}",
            f"Cours enseignés : {cours_text}",
            "--------------------"
        ])

    return {
        "titre": f"Résultat professeur ({len(profs)} trouvé(s))",
        "lignes": lignes
    }

def search_specialite(term: str):
    term_escaped = sparql_escape(term.strip())

    if len(term_escaped) < 2:
        return None

    query_specialites = f"""
    SELECT DISTINCT ?codeSpecialite ?nomSpecialite
    WHERE {{
      ?s a :Specialite ;
         :aCodeSpecialite ?codeSpecialite ;
         :aNomSpecialite ?nomSpecialite .

      OPTIONAL {{
        ?e a :Etudiant ;
           :appartientASpecialite ?s ;
           :aPrenom ?prenomEtu ;
           :aNom ?nomEtu .
      }}

      OPTIONAL {{
        ?p a :Professeur ;
           :appartientASpecialite ?s ;
           :aPrenom ?prenomProf ;
           :aNom ?nomProf .
      }}

      FILTER(
        CONTAINS(LCASE(STR(?codeSpecialite)), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(STR(?nomSpecialite)), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(STR(COALESCE(?prenomEtu, ""))), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(STR(COALESCE(?nomEtu, ""))), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(CONCAT(STR(COALESCE(?prenomEtu, "")), " ", STR(COALESCE(?nomEtu, "")))), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(CONCAT(STR(COALESCE(?nomEtu, "")), " ", STR(COALESCE(?prenomEtu, "")))), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(STR(COALESCE(?prenomProf, ""))), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(STR(COALESCE(?nomProf, ""))), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(CONCAT(STR(COALESCE(?prenomProf, "")), " ", STR(COALESCE(?nomProf, "")))), LCASE("{term_escaped}")) ||
        CONTAINS(LCASE(CONCAT(STR(COALESCE(?nomProf, "")), " ", STR(COALESCE(?prenomProf, "")))), LCASE("{term_escaped}"))
      )
    }}
    ORDER BY ?codeSpecialite
    """

    specialites_rows = run_sparql(query_specialites)

    if not specialites_rows:
        return None

    lignes = []

    for index, row in enumerate(specialites_rows, start=1):
        code_specialite = get_value(row, "codeSpecialite")
        nom_specialite = get_value(row, "nomSpecialite")
        code_escaped = sparql_escape(code_specialite)

        query_etudiants = f"""
        SELECT DISTINCT ?prenom ?nom
        WHERE {{
          ?s a :Specialite ;
             :aCodeSpecialite ?code .

          ?e a :Etudiant ;
             :appartientASpecialite ?s ;
             :aPrenom ?prenom ;
             :aNom ?nom .

          FILTER(LCASE(STR(?code)) = LCASE("{code_escaped}"))
        }}
        ORDER BY ?nom ?prenom
        """

        query_professeurs = f"""
        SELECT DISTINCT ?prenom ?nom
        WHERE {{
          ?s a :Specialite ;
             :aCodeSpecialite ?code .

          ?p a :Professeur ;
             :appartientASpecialite ?s ;
             :aPrenom ?prenom ;
             :aNom ?nom .

          FILTER(LCASE(STR(?code)) = LCASE("{code_escaped}"))
        }}
        ORDER BY ?nom ?prenom
        """

        etudiants_rows = run_sparql(query_etudiants)
        professeurs_rows = run_sparql(query_professeurs)

        etudiants = [
            f"{get_value(r, 'prenom')} {get_value(r, 'nom')}".strip()
            for r in etudiants_rows
        ]
        professeurs = [
            f"{get_value(r, 'prenom')} {get_value(r, 'nom')}".strip()
            for r in professeurs_rows
        ]

        lignes.extend([
            f"Spécialité {index}",
            f"Code : {code_specialite}",
            f"Nom : {nom_specialite}",
            f"Étudiants liés : {', '.join(etudiants) if etudiants else 'Aucun'}",
            f"Professeurs liés : {', '.join(professeurs) if professeurs else 'Aucun'}",
            "--------------------"
        ])

    return {
        "titre": f"Résultat spécialité ({len(specialites_rows)} trouvé(s))",
        "lignes": lignes
    }


def enregistrer_requete(type_recherche, reussite, duree):
    stats["total_requetes"] += 1
    stats["temps_reponse"].append(duree)

    if reussite:
        stats["requetes_reussies"] += 1
    else:
        stats["requetes_echouees"] += 1

    if type_recherche in stats["requetes_par_type"]:
        stats["requetes_par_type"][type_recherche] += 1

def calculer_metriques():
    temps = [t for t in stats["temps_reponse"] if t is not None and t > 0]

    temps_moyen = sum(temps) / len(temps) if temps else 0
    temps_min = min(temps) if temps else 0
    temps_max = max(temps) if temps else 0
    taux_reussite = (
        stats["requetes_reussies"] / stats["total_requetes"] * 100
        if stats["total_requetes"] else 0
    )

    return {
        "total_requetes": stats["total_requetes"],
        "requetes_reussies": stats["requetes_reussies"],
        "requetes_echouees": stats["requetes_echouees"],
        "taux_reussite": round(taux_reussite, 2),
        "temps_moyen": round(temps_moyen, 3),
        "temps_min": round(temps_min, 3),
        "temps_max": round(temps_max, 3),
        "requetes_par_type": stats["requetes_par_type"]
    }
@app.route("/")
def accueil():
    return render_template(
        "page.html",
        type_recherche="",
        valeur_recherche="",
        resultat=None,
        erreur=""
    )

@app.route("/rechercher")
def rechercher():
    type_recherche = request.args.get("type", "").strip()
    valeur = request.args.get("q", "").strip()

    debut = time.perf_counter_ns()

    if not type_recherche or not valeur:
        fin = time.perf_counter_ns()
        duree = (fin - debut) / 1_000_000
        enregistrer_requete(type_recherche, False, duree)

        return render_template(
            "page.html",
            type_recherche=type_recherche,
            valeur_recherche=valeur,
            resultat=None,
            erreur="Veuillez choisir un type de recherche et entrer une valeur."
        )

    try:
        if type_recherche == "cours":
            resultat = search_cours(valeur)
        elif type_recherche == "etudiant":
            resultat = search_etudiant(valeur)
        elif type_recherche == "professeur":
            resultat = search_professeur(valeur)
        elif type_recherche == "specialite":
            resultat = search_specialite(valeur)
        else:
            fin = time.perf_counter_ns()
            duree = (fin - debut) / 1_000_000
            enregistrer_requete(type_recherche, False, duree)

            return render_template(
                "page.html",
                type_recherche=type_recherche,
                valeur_recherche=valeur,
                resultat=None,
                erreur="Pour l’instant, ce type n’est pas encore connecté à Ontop."
            )

        if not resultat:
            fin = time.perf_counter_ns()
            duree = (fin - debut) / 1_000_000
            enregistrer_requete(type_recherche, False, duree)

            return render_template(
                "page.html",
                type_recherche=type_recherche,
                valeur_recherche=valeur,
                resultat=None,
                erreur="Aucun résultat trouvé."
            )

        fin = time.perf_counter_ns()
        duree = (fin - debut) / 1_000_000
        enregistrer_requete(type_recherche, True, duree)

        return render_template(
            "page.html",
            type_recherche=type_recherche,
            valeur_recherche=valeur,
            resultat=resultat,
            erreur=""
        )

    except requests.exceptions.RequestException as e:
        fin = time.perf_counter_ns()
        duree = (fin - debut) / 1_000_000
        enregistrer_requete(type_recherche, False, duree)

        return render_template(
            "page.html",
            type_recherche=type_recherche,
            valeur_recherche=valeur,
            resultat=None,
            erreur=f"Erreur de connexion à Ontop : {e}"
        )

    except Exception as e:
        fin = time.perf_counter_ns()
        duree = (fin - debut) / 1_000_000
        enregistrer_requete(type_recherche, False, duree)

        return render_template(
            "page.html",
            type_recherche=type_recherche,
            valeur_recherche=valeur,
            resultat=None,
            erreur=f"Erreur : {e}"
        )
    
@app.route("/metriques")
def metriques():
    m = calculer_metriques()
    return render_template("metriques.html", metriques=m)

if __name__ == "__main__":
    app.run(debug=True)