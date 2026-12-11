"""Références de recette fournies par l'opérateur, sans valeur implicite."""
import argparse
import json
from pathlib import Path


def arguments_reference(description, section):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--reference-historique', required=True, type=Path,
                        help='JSON de référence privé, préparé avant le run')
    if section == 'dq02':
        parser.add_argument('--csv-reference-dq02', required=True, type=Path,
                            help='CSV privé de complétude de référence')
    args = parser.parse_args()

    try:
        document = json.loads(args.reference_historique.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as exc:
        parser.error(f'Reference historique illisible ou JSON invalide : {exc}')
    reference = document.get(section) if isinstance(document, dict) else None
    champs = ('lignes', 'colonnes') if section == 'dq02' else (
        'lignes', 'absents_amt_payment', 'absents_days_entry_payment')
    if not isinstance(reference, dict) or set(reference) != set(champs):
        parser.error(f'Section {section} attendue avec les champs {", ".join(champs)}')
    if any(type(reference[champ]) is not int for champ in champs):
        parser.error(f'Section {section} : tous les effectifs doivent etre des entiers')
    if reference['lignes'] <= 0:
        parser.error(f'Section {section} : lignes doit etre strictement positif')
    if section == 'dq02':
        if reference['colonnes'] <= 0:
            parser.error('Section dq02 : colonnes doit etre strictement positif')
        if not args.csv_reference_dq02.is_file():
            parser.error('CSV historique DQ02 introuvable')
    else:
        for champ in champs[1:]:
            if not 0 <= reference[champ] <= reference['lignes']:
                parser.error(f'Section paiements : {champ} doit etre compris entre 0 et lignes')

    return args, reference
