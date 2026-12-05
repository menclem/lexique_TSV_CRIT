# Lexique de transcriptions TSV

Script Python qui compte les mots de chaque fichier d'un corpus de transcriptions (TSV ou TXT) et repère :
- les mots de chaque fichier et leur fréquence ;
- les mots communs à tous les fichiers ;
- les mots spécifiques, qu'on ne trouve que dans un seul fichier.

## Ce qu'il produit
- `<fichier>_lexique_<date>_<initiales>.csv` : tous les mots du fichier et leur fréquence ;
- `CEM_commun_<date>_<initiales>.csv` : les mots présents dans tous les fichiers ;
- `<fichier>_specifique_<date>_<initiales>.csv` : les mots qu'on ne trouve que dans ce fichier.

## Format des fichiers d'entrée
- **TSV** : une ligne par mot ; le locuteur en 4e colonne, le lemme en 9e colonne, la forme du mot en dernière colonne.
- **TXT** : une ligne par tour de parole, au format `locuteur code début fin : texte`.

Pour un autre format, il suffit d'adapter les fonctions `lire_tsv` et `lire_txt`.

## Utilisation
1. Ouvrir `lexique_TSV_CRIT.py` et remplir en haut : `date_du_jour`, `initiales`, `dossier` (le dossier qui contient les fichiers).
2. Lancer : `python lexique_TSV_CRIT.py`
3. Les CSV sont créés dans le dossier depuis lequel on lance le script.

Réglages possibles : `EXTENSION` (.tsv ou .txt), `COLONNE` (forme ou lemme), `GARDER_ENQ` (compter ou non l'enquêteur ou l'enquêtrice), `MOTS_A_IGNORER`, `MOTS_VIDES`.

## Contexte
Script créé pour le projet d'anonymisation du laboratoire CRIT (Université de Besançon), sur le corpus d'entretiens CEM. Les fichiers lexique (`_lexique_`) servent à la classification des fichiers selon leur niveau d'identifiabilité (critère des thèmes sensibles).

## Confidentialité
Les corpus de transcriptions et les CSV de sortie peuvent contenir des données personnelles. Ils restent en local et ne sont jamais mis sur ce dépôt (voir `.gitignore`).

Auteure : Melissa Mencle (M2 Sciences du langage, parcours Analyse et Traitement Linguistique, Université d'Orléans)
