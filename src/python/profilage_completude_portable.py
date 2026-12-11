"""Profilage portable en lecture seule des sources; journal historique non modifie."""
import csv
import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from references_historiques import arguments_reference

PROJET = Path(__file__).resolve().parents[2]
COLONNES = ['Colonne', 'Nb_lignes', 'Nb_manquants', 'Pct_manquants']


def profil(source):
    with source.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, strict=True)
        noms = next(reader)
        if not noms or len(set(noms)) != len(noms) or any(not n for n in noms):
            raise ValueError('Entete vide ou dupliquee')
        compteurs = [0] * len(noms)
        total = 0
        for row in reader:
            if len(row) != len(noms):
                raise ValueError(f'Largeur incoherente, ligne CSV {reader.line_num}')
            total += 1
            for i, valeur in enumerate(row):
                # SQL historique : NULLIF(TRIM(valeur), '') IS NULL.
                # TRIM SQL sans argument retire les espaces ordinaires.
                compteurs[i] += not valeur.strip(' ')
    return total, dict(zip(noms, compteurs))


def comparer(total, compteurs, reference):
    with reference.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')
        if reader.fieldnames != COLONNES:
            raise ValueError('Entete reference inattendue')
        rows = list(reader)
    noms = [r['Colonne'] for r in rows]
    if len(noms) != len(set(noms)) or set(noms) != set(compteurs):
        raise ValueError('Colonnes source/reference differentes ou dupliquees')
    ecarts = []
    for row in rows:
        n = row['Colonne']
        attendu = int(row['Nb_manquants'])
        if not 0 <= attendu <= total or int(row['Nb_lignes']) != total:
            raise ValueError('Effectif reference incoherent : '+n)
        if compteurs[n] != attendu:
            ecarts.append((n, attendu, compteurs[n]))
    return ecarts


def main():
    args, dimensions = arguments_reference('DQ02 - Profilage de completude', 'dq02')
    config = json.loads((PROJET/'config/paths.local.json').read_text(encoding='utf-8-sig'))
    source = Path(config['home_credit_raw_dir'])/'application_train.csv'
    sorties = PROJET/'data/outputs'
    total, compteurs = profil(source)
    colonnes = len(compteurs)
    if total != dimensions['lignes'] or colonnes != dimensions['colonnes']:
        raise ValueError(f'Perimetre inattendu : {total} lignes, {colonnes} colonnes')
    ecarts = comparer(total, compteurs, args.csv_reference_dq02)
    if ecarts:
        for n, attendu, observe in ecarts:
            print(f'ECART {n}: attendu={attendu}, observe={observe}')
        raise ValueError('Non-regression KO : aucun export candidat publie')
    run = datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'_'+uuid4().hex[:8]
    dest = sorties/'socle_portable'/run
    dest.mkdir(parents=True, exist_ok=False)
    with (dest/f'DQ-02_{colonnes}_colonnes.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f,delimiter=';'); w.writerow(COLONNES)
        for n,m in compteurs.items():
            w.writerow([n,total,m,round(100*m/total,4)])
    print('D4.5.3 - PROFILAGE PORTABLE')
    print('Lignes :',total,'| Colonnes :',colonnes)
    print(f'Concordance des effectifs : {colonnes}/{colonnes}')
    if 'AMT_GOODS_PRICE' in compteurs:
        print('AMT_GOODS_PRICE absent :',compteurs['AMT_GOODS_PRICE'])
    print('Candidat :',dest)
    print('VERDICT : PASS - REFERENCE HISTORIQUE NON MODIFIEE')


if __name__ == '__main__':
    main()
