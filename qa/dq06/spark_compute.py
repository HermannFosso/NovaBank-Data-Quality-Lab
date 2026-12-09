"""Computational core extracted from the synthetic 06I notebook."""

def evaluate(raw_df, explain=False):
    import time
    from decimal import Decimal
    from pyspark.sql import functions as F

    debut = time.perf_counter()

    bronze = raw_df

    cles = [
        "SK_ID_PREV",
        "NUM_INSTALMENT_VERSION",
        "NUM_INSTALMENT_NUMBER"
    ]

    champs = cles + [
        "SK_ID_CURR",
        "DAYS_INSTALMENT",
        "AMT_INSTALMENT",
        "DAYS_ENTRY_PAYMENT",
        "AMT_PAYMENT"
    ]

    assert set(bronze.columns) == set(champs)

    # 1. Conservation du tuple original et typage

    expressions = []

    for c in champs:

        brut = F.trim(F.col(c))

        if c.startswith("AMT_"):
            valeur = brut.try_cast("decimal(38,18)")
        else:
            valeur = F.regexp_replace(
                brut, r"\.0+$", ""
            ).try_cast("bigint")

        expressions.append(valeur.alias(c))

    df = bronze.select(
        *expressions,
        F.struct(*[F.col(c) for c in champs]).alias("_raw")
    )

    nb_source = df.count()

    valide = (
        F.col(cles[0]).isNotNull() &
        F.col(cles[1]).isNotNull() &
        F.col(cles[2]).isNotNull()
    )

    df_valides = df.filter(valide)


    # 2. Agregation au grain candidat

    groupes = df_valides.groupBy(*cles).agg(

        F.count("*").alias("n"),

        F.countDistinct("_raw").alias("n_distinct"),

        F.count("SK_ID_CURR").alias("n_clients"),
        F.min("SK_ID_CURR").alias("client_min"),
        F.max("SK_ID_CURR").alias("client_max"),

        F.count("DAYS_INSTALMENT").alias("n_dates"),
        F.min("DAYS_INSTALMENT").alias("date_min"),
        F.max("DAYS_INSTALMENT").alias("date_max"),

        F.count("AMT_INSTALMENT").alias("n_prevus"),
        F.min("AMT_INSTALMENT").alias("prevu_min"),
        F.max("AMT_INSTALMENT").alias("prevu_max"),
        F.sum("AMT_INSTALMENT").alias("prevu_lignes"),

        F.count("DAYS_ENTRY_PAYMENT").alias("n_dates_p"),
        F.min("DAYS_ENTRY_PAYMENT").alias("date_p_min"),
        F.max("DAYS_ENTRY_PAYMENT").alias("date_p_max"),

        F.count("AMT_PAYMENT").alias("n_paiements"),
        F.min("AMT_PAYMENT").alias("paiement_min"),
        F.sum("AMT_PAYMENT").alias("paye_total")
    )

    n = F.col("n")

    surplus = n - F.col("n_distinct")

    # 3. Conditions d'eligibilite financiere

    stable = (
        (F.col("n_clients") == n) &
        (F.col("client_min") == F.col("client_max")) &

        (F.col("n_dates") == n) &
        (F.col("date_min") == F.col("date_max")) &
        (F.col("date_max") <= 0) &

        (F.col("n_prevus") == n) &
        (F.col("prevu_min") == F.col("prevu_max")) &
        (F.col("prevu_min") >= 0) &

        (F.col("n_dates_p") == n) &
        (F.col("date_p_max") <= 0) &

        (F.col("n_paiements") == n) &
        (F.col("paiement_min") >= 0) &

        (surplus == 0)
    )

    paye = F.col("paye_total")
    prevu = F.col("prevu_min")

    conditions = {
        "groupes_multilignes": n > 1,

        "groupes_repetitions_exactes": surplus > 0,

        "groupes_clients_divergents":
            F.col("client_min") != F.col("client_max"),

        "groupes_dates_echeance_divergentes":
            F.col("date_min") != F.col("date_max"),

        "groupes_montants_prevus_divergents":
            F.col("prevu_min") != F.col("prevu_max"),

        "groupes_plusieurs_dates_paiement":
            F.col("date_p_min") != F.col("date_p_max"),

        "groupes_paiement_incomplet":
            (F.col("n_dates_p") != n) |
            (F.col("n_paiements") != n),

        "groupes_financiers_eligibles": stable,

        "groupes_financiers_inferieur": stable & (paye < prevu),

        "groupes_financiers_egal": stable & (paye == prevu),

        "groupes_financiers_superieur": stable & (paye > prevu)
    }

    agregats = [
        F.count("*").alias("groupes"),

        F.sum("n").alias("lignes_groupees"),

        F.sum(
            F.when(n > 1, n).otherwise(0)
        ).alias("lignes_groupes_multilignes"),

        F.sum(surplus).alias(
            "lignes_repetitions_excedentaires"
        ),

        F.sum(
            F.when(stable, n).otherwise(0)
        ).alias("lignes_financieres_eligibles"),

        F.sum(
            F.when(stable, F.col("prevu_lignes"))
        ).alias("prevu_somme_lignes"),

        F.sum(
            F.when(stable, prevu)
        ).alias("prevu_une_fois_par_groupe"),

        F.sum(
            F.when(stable, paye)
        ).alias("paiements_enregistres")
    ]

    for nom, condition in conditions.items():

        agregats.append(
            F.count(F.when(condition, 1)).alias(nom)
        )


    # 4. Resultats par multiplicite

    distribution = groupes.groupBy("n").agg(
        *agregats
    ).collect()

    observes_dq06 = {}

    for nom in distribution[0].asDict():

        if nom != "n":

            observes_dq06[nom] = sum(
                r[nom] if r[nom] is not None else 0
                for r in distribution
            )

    for r in distribution:

        observes_dq06[
            f"multiplicite_{r['n']}"
        ] = r["groupes"]

    observes_dq06["maximum_lignes_par_groupe"] = max(
        r["n"] for r in distribution
    )


    # 5. Investigation des versions

    versions = df_valides.groupBy(
        "SK_ID_PREV",
        "NUM_INSTALMENT_NUMBER"
    ).agg(
        F.countDistinct("NUM_INSTALMENT_VERSION").alias("versions")
    )

    bilan_versions = versions.agg(
        F.count("*").alias("total"),

        F.count(
            F.when(F.col("versions") > 1, 1)
        ).alias("multiples")
    ).first()

    observes_dq06["groupes_sans_version"] = bilan_versions["total"]

    observes_dq06["groupes_plusieurs_versions"] = bilan_versions["multiples"]

    observes_dq06["lignes_source"] = nb_source

    observes_dq06["lignes_cle_non_interpretable"] = (
        nb_source - observes_dq06["lignes_groupees"]
    )

    observes_dq06["lignes_excedentaires_grain_candidat"] = (
        observes_dq06["lignes_groupees"] -
        observes_dq06["groupes"]
    )

    observes_dq06["ecart_conditionnel"] = (
        observes_dq06["prevu_somme_lignes"] -
        observes_dq06["prevu_une_fois_par_groupe"]
    )
    if explain:
        groupes.explain("formatted")
        versions.explain("formatted")
    return observes_dq06
