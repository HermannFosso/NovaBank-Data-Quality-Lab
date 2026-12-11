"""NovaBank DQ-06 — grain candidat des echeances. CSV sources en lecture seule.
Les partitions temporaires sont supprimees automatiquement, meme en cas d'erreur.
Aucune deduplication ni modification des donnees sources.
"""
import csv
import json
import shutil
import tempfile
import time
from collections import Counter, defaultdict
from contextlib import ExitStack
from decimal import Decimal, InvalidOperation
from pathlib import Path
from dq_exports_paiements import export_dq06
from references_historiques import arguments_reference

COLS = ('SK_ID_PREV', 'NUM_INSTALMENT_VERSION', 'NUM_INSTALMENT_NUMBER',
        'SK_ID_CURR', 'DAYS_INSTALMENT', 'AMT_INSTALMENT',
        'DAYS_ENTRY_PAYMENT', 'AMT_PAYMENT')
PARTITIONS = 64


def nombre(s, entier=False):
    if not s.strip():
        return None
    try:
        x = Decimal(s)
    except InvalidOperation:
        return None
    if not x.is_finite() or (entier and x != x.to_integral_value()):
        return None
    return x


def entier(s):
    try:
        return int(s)
    except ValueError:
        x = nombre(s, entier=True)
        return int(x) if x is not None else None


def cle(ligne):
    return tuple(entier(s) for s in ligne[:3])


def analyser_groupes(groupes):
    c = Counter()
    tailles = Counter()
    sans_version = Counter()
    finances = Counter()
    for k, lignes in groupes.items():
        n = len(lignes)
        c['groupes'] += 1
        c['lignes_groupees'] += n
        tailles[n] += 1
        sans_version[k[0], k[2]] += 1
        if n > 1:
            c['groupes_multilignes'] += 1
            c['lignes_groupes_multilignes'] += n
        # Doublon exact des 8 champs lus, sans suppression automatique.
        surplus = n - len(set(lignes))
        if surplus:
            c['groupes_repetitions_exactes'] += 1
            c['lignes_repetitions_excedentaires'] += surplus
        clients = {entier(r[3]) for r in lignes}
        jours = {nombre(r[4], True) for r in lignes}
        prevus = [nombre(r[5]) for r in lignes]
        dates_p = [nombre(r[6], True) for r in lignes]
        montants_p = [nombre(r[7]) for r in lignes]
        c['groupes_clients_divergents'] += len(clients - {None}) > 1
        c['groupes_dates_echeance_divergentes'] += len(jours - {None}) > 1
        c['groupes_montants_prevus_divergents'] += len(set(prevus) - {None}) > 1
        c['groupes_plusieurs_dates_paiement'] += len(set(dates_p) - {None}) > 1
        c['groupes_paiement_incomplet'] += any(x is None or y is None for x,y in zip(dates_p,montants_p))
        # Sous-population prudente pour illustration financiere, pas une validation metier.
        stable = (len(clients) == 1 and None not in clients and
                  len(jours) == 1 and None not in jours and next(iter(jours)) <= 0 and
                  len(set(prevus)) == 1 and prevus[0] is not None and prevus[0] >= 0 and
                  all(x is not None and x <= 0 for x in dates_p) and
                  all(x is not None and x >= 0 for x in montants_p) and surplus == 0)
        if stable:
            c['groupes_financiers_eligibles'] += 1
            c['lignes_financieres_eligibles'] += n
            a = prevus[0]
            p = sum(montants_p, Decimal(0))
            finances['prevu_somme_lignes'] += a * n
            finances['prevu_une_fois_par_groupe'] += a
            finances['paiements_enregistres'] += p
            c['groupes_financiers_inferieur' if p < a else 'groupes_financiers_superieur' if p > a else 'groupes_financiers_egal'] += 1
    c['groupes_sans_version'] = len(sans_version)
    c['groupes_plusieurs_versions'] = sum(n > 1 for n in sans_version.values())
    return c, tailles, finances


def synthetique():
    # Un groupe fractionne, une version differente, un doublon exact,
    # une date/une somme prevue divergentes, un paiement absent.
    a=('1','1','1','10','-10','100','-11','40')
    b=('1','1','1','10','-10','100','-9','60')
    v=('1','2','1','10','-8','80','-8','80')
    d=('2','1','1','20','-20','50','-20','50')
    e=('3','1','1','30','-30','100','-30','40')
    f=('3','1','1','30','-31','120','-31','60')
    m=('4','1','1','40','-40','50','','')
    groupes=defaultdict(list)
    for ligne in (a,b,v,d,d,e,f,m):
        groupes[cle(ligne)].append(ligne)
    c,t,f=analyser_groupes(groupes)
    return {
        'Cle numerique et absence': cle(('1','1.0','2')) == (1,1,2) and None in cle(('1','','2')),
        'Multiplicite synthetique': c['groupes']==5 and c['lignes_groupees']==8 and t=={2:3,1:2},
        'Versions distinctes': c['groupes_sans_version']==4 and c['groupes_plusieurs_versions']==1,
        'Repetitions exactes': c['groupes_repetitions_exactes']==1 and c['lignes_repetitions_excedentaires']==1,
        'Conflits et paiement incomplet': c['groupes_dates_echeance_divergentes']==1 and c['groupes_montants_prevus_divergents']==1 and c['groupes_paiement_incomplet']==1,
        'Paiement fractionne': c['groupes_financiers_eligibles']==2 and c['groupes_financiers_egal']==2 and f['prevu_somme_lignes']==280 and f['prevu_une_fois_par_groupe']==180 and f['paiements_enregistres']==180,
    }


def main():
    _, reference = arguments_reference('DQ06 - Grain des echeances', 'paiements')
    debut=time.perf_counter()
    tests=synthetique()
    if not all(tests.values()):
        print(tests); raise SystemExit(1)
    racine=Path(__file__).resolve().parents[2]
    with (racine/'config'/'paths.local.json').open(encoding='utf-8-sig') as f:
        source=Path(json.load(f)['home_credit_raw_dir'])/'installments_payments.csv'
    sortie=racine/'data'/'outputs'
    sortie.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(sortie).free < 3*source.stat().st_size + 256*1024**2:
        raise SystemExit('Espace disque insuffisant pour les partitions temporaires.')
    print('===== DQ-06 / B2.2 - GRANULARITE DES ECHEANCES =====',flush=True)
    n=0; rejet=0; c=Counter(); tailles=Counter(); finances=Counter()
    with tempfile.TemporaryDirectory(prefix='dq06_tmp_',dir=sortie) as tmp:
        fichiers=[Path(tmp)/f'p{i:02}.csv' for i in range(PARTITIONS)]
        print('Partitionnement du fichier source...',flush=True)
        with ExitStack() as stack:
            writers=[csv.writer(stack.enter_context(p.open('w',encoding='utf-8',newline=''))) for p in fichiers]
            with source.open(encoding='utf-8-sig',newline='') as f:
                lecteur=csv.reader(f); entetes=next(lecteur)
                idx=[entetes.index(x) for x in COLS]
                for ligne in lecteur:
                    n+=1
                    r=tuple(ligne[i] for i in idx)
                    k=cle(r)
                    if None in k:
                        rejet+=1
                    else:
                        writers[k[0]%PARTITIONS].writerow(r)
                    if n%3000000==0: print('Lignes lues :',n,flush=True)
        print('Analyse des partitions...',flush=True)
        for i,p in enumerate(fichiers,1):
            groupes=defaultdict(list)
            with p.open(encoding='utf-8',newline='') as f:
                for ligne in csv.reader(f):
                    r=tuple(ligne); groupes[cle(r)].append(r)
            cc,tt,ff=analyser_groupes(groupes)
            c.update(cc); tailles.update(tt); finances.update(ff)
            del groupes
            if i%8==0: print(f'Partitions analysees : {i}/{PARTITIONS}',flush=True)
    print('\n===== EFFECTIFS ET GRAIN CANDIDAT =====')
    print('Lignes source :',n); print('Lignes cle non interpretable :',rejet)
    for nom in ('lignes_groupees','groupes','groupes_multilignes','lignes_groupes_multilignes','groupes_sans_version','groupes_plusieurs_versions'):
        print(nom,':',c[nom])
    print('Lignes excedentaires si une ligne par groupe :',c['lignes_groupees']-c['groupes'])
    print('\n===== DISTRIBUTION DU NOMBRE DE LIGNES PAR GROUPE =====')
    for lib,nb in [('1',tailles[1]),('2',tailles[2]),('3',tailles[3]),('4-10',sum(v for k,v in tailles.items() if 4<=k<=10)),('11+',sum(v for k,v in tailles.items() if k>=11))]: print(lib,':',nb)
    print('Maximum :',max(tailles,default=0))
    print('\n===== POINTS A QUALIFIER (GROUPES) =====')
    for nom in ('groupes_repetitions_exactes','lignes_repetitions_excedentaires','groupes_clients_divergents','groupes_dates_echeance_divergentes','groupes_montants_prevus_divergents','groupes_plusieurs_dates_paiement','groupes_paiement_incomplet'):
        print(nom,':',c[nom])
    print('\n===== PRE-ANALYSE FINANCIERE CONDITIONNELLE =====')
    for nom in ('groupes_financiers_eligibles','lignes_financieres_eligibles','groupes_financiers_inferieur','groupes_financiers_egal','groupes_financiers_superieur'):
        print(nom,':',c[nom])
    for nom in ('prevu_somme_lignes','prevu_une_fois_par_groupe','paiements_enregistres'):
        print(nom,':',format(finances[nom],'f'))
    tests.update({
        'Effectif source':n==reference['lignes'],
        'Reconciliation lignes':c['lignes_groupees']+rejet==n,
        'Reconciliation groupes':sum(tailles.values())==c['groupes'],
        'Reconciliation multiplicites':sum(k*v for k,v in tailles.items())==c['lignes_groupees'],
        'Reconciliation groupes multiples':sum(v for k,v in tailles.items() if k>1)==c['groupes_multilignes'],
        'Reconciliation finances':sum(c['groupes_financiers_'+s] for s in ('inferieur','egal','superieur'))==c['groupes_financiers_eligibles'],
        'Somme prevue repetee >= somme unique':finances['prevu_somme_lignes']>=finances['prevu_une_fois_par_groupe'],
    })
    print('\n===== TESTS =====')
    for nom,ok in tests.items():print(nom,':','PASS' if ok else 'FAIL')
    print(f'Tests reussis : {sum(tests.values())}/{len(tests)}')
    print(f'Duree totale : {time.perf_counter()-debut:.3f} s')
    if not all(tests.values()):raise SystemExit(1)
    destination = export_dq06(racine, n, rejet, c, tailles, finances, tests)
    print("EXPORTS STRUCTURES :", destination)


if __name__=='__main__':
    main()
