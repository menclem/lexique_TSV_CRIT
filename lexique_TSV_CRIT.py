import os
import csv
from collections import Counter

#Fichiers
date_du_jour = "17112026"
initiales = "MM"
# Chemin du dossier qui contient les fichiers .tsv (à adapter sur chaque ordinateur)
dossier = r"C:\chemin\vers\CorpusDexmlise"

# Réglages
EXTENSION = ".tsv"          # ".tsv" (conseillé) ou ".txt"
COLONNE = "forme"           # TSV seulement : "forme" (le mot tel quel) ou "lem" (le lemme)
GARDER_ENQ = False          # False = on ne compte que les mots du participant, pas ceux de l'enquêtrice

# Mots qui ne disent rien du thème : bruits, mots inaudibles, balises <Event ...>
MOTS_A_IGNORER = {"x", "xx", "xxx", "xxxx", "xxxxx", "euh", "mh", "hum", "ben", "bah",
                  "<", ">", "/", "=", '"', "event", "desc", "type", "noise",
                  "extent", "instantaneous", "rire"}

# Mots outils (articles, pronoms, prépositions...) : ils sont partout et cachent le thème.
# Mettre UTILISER_MOTS_VIDES = False pour les garder. Vous pouvez compléter la liste.
UTILISER_MOTS_VIDES = True
MOTS_VIDES = set("""
le la les l un une des du de d au aux ce cet cette ces c ça ca cela
je j tu il elle on nous vous ils elles me m te t se s lui leur leurs y en
moi toi soi eux mon ma mes ton ta tes son sa ses notre nos votre vos
qui que qu quoi dont où ou et mais donc or ni car si comme quand
à a dans par pour sur sous avec sans chez entre vers depuis pendant
est être été suis es sommes êtes sont était étais étaient ai as avons avez ont avait avais
avoir fait faire va vais
ne n pas plus non oui ouais bon bien alors voilà enfin après avant aussi très tout tous toute toutes
""".split())

liste_des_resultats = []
noms_des_fichiers = []


# nettoyer un mot (le texte est déjà découpé en mots dans le TSV et le TXT)
def nettoyer(mot):
    mot = mot.replace("’", "'").lower().strip()
    mot = mot.rstrip("'")                     # "c'" devient "c", "j'" devient "j"
    # on enlève les signes seuls : ? ! , . ( ) etc.
    if mot == "" or not any(lettre.isalnum() for lettre in mot):
        return None
    if mot in MOTS_A_IGNORER:
        return None
    # les petits nombres seuls ("00", "32") viennent des minutages dans les balises
    if mot.isdigit() and len(mot) <= 2:
        return None
    if UTILISER_MOTS_VIDES and mot in MOTS_VIDES:
        return None
    return mot


# lire un fichier TSV : une ligne = un mot
def lire_tsv(chemin):
    mots = []
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            colonnes = ligne.rstrip("\n").split("\t")
            # on saute l'en-tête et les lignes vides (séparation entre deux tours)
            if len(colonnes) < 8 or colonnes[0] == "doc":
                continue
            locuteur = colonnes[3]
            if locuteur == "ENQ" and not GARDER_ENQ:
                continue
            # la forme est toujours la DERNIÈRE colonne, le lemme la 9e (index 8)
            # (le TSV a une tabulation en trop avant le POS, donc on ne compte pas depuis la fin pour le lemme)
            if COLONNE == "forme":
                mot = colonnes[-1]
            else:
                mot = colonnes[8]
            mots.append(mot)
    return mots


# lire un fichier TXT : une ligne = un tour "who code start end : texte"
def lire_txt(chemin):
    mots = []
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            if " : " not in ligne:
                continue
            debut, texte = ligne.split(" : ", 1)
            locuteur = debut.split()[0]
            if locuteur == "ENQ" and not GARDER_ENQ:
                continue
            mots.extend(texte.split())
    return mots

        ### I. Un fichier de sortie par transcription, avec la fréquence des mots ###

# Aller chercher tous les fichiers du dossier
for fichier in sorted(os.listdir(dossier)):
    if fichier.endswith(EXTENSION):
        print("Traitement du fichier :", fichier)
        chemin_fichier = os.path.join(dossier, fichier)

        if EXTENSION == ".tsv":
            mots_bruts = lire_tsv(chemin_fichier)
        else:
            mots_bruts = lire_txt(chemin_fichier)

        mots_du_fichier = []
        for un_mot in mots_bruts:
            propre = nettoyer(un_mot)
            if propre is not None:
                mots_du_fichier.append(propre)

        # On compte les mots ici
        compteur_frequences = Counter(mots_du_fichier)
        liste_des_resultats.append(compteur_frequences)
        noms_des_fichiers.append(fichier)

        # créer les fichiers de sortie csv
        racine = fichier.replace(EXTENSION, "")          # ex : CEM_E06_NRD
        nom_fichier = f"{racine}_lexique_{date_du_jour}_{initiales}.csv"

        with open(nom_fichier, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["Mot", "Frequence"])
            for mot, nombre in compteur_frequences.most_common():
                writer.writerow([mot, nombre])

        print("Fichier individuel", nom_fichier, "prêt !")

        ### II. Les mots communs à tous les fichiers ###

print("Recherche de concordances dans les fichiers...")

mots_communs = set(liste_des_resultats[0].keys())
for compteur in liste_des_resultats:
    mots_communs = mots_communs.intersection(set(compteur.keys()))

grand_compteur_commun = Counter()
for compteur in liste_des_resultats:
    for mot in mots_communs:
        grand_compteur_commun[mot] = grand_compteur_commun[mot] + compteur[mot]

with open(f"CEM_commun_{date_du_jour}_{initiales}.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f, delimiter=";")
    writer.writerow(["Mot_Commun", "Frequence_Totale"])
    for mot, total in grand_compteur_commun.most_common():
        writer.writerow([mot, total])

print("Le fichier des mots communs a été créé !")

        ### III. Les mots qu'on ne trouve que dans un seul fichier ###

print("Recherche des mots apparaissant dans un seul fichier...")

for index in range(len(liste_des_resultats)):
    compteur_actuel = liste_des_resultats[index]
    mots_uniques = set(compteur_actuel.keys())

    # soustraire les mots de tous les AUTRES fichiers (on les repère par leur numéro)
    for autre_index in range(len(liste_des_resultats)):
        if autre_index != index:
            mots_uniques = mots_uniques.difference(set(liste_des_resultats[autre_index].keys()))

    compteur_final = Counter()
    for mot in mots_uniques:
        compteur_final[mot] = compteur_actuel[mot]

    racine = noms_des_fichiers[index].replace(EXTENSION, "")
    nom_csv = f"{racine}_specifique_{date_du_jour}_{initiales}.csv"

    with open(nom_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Mot_unique", "Frequence"])
        for mot, total in compteur_final.most_common():
            writer.writerow([mot, total])

    print("Fichier", nom_csv, "créé !")

nb = len(liste_des_resultats)
print(f"\nLes {2 * nb + 1} fichiers ont été créés.")
