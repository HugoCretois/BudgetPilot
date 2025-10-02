"""
BudgetPilot - Simulateur de revenu disponible en France
-------------------------------------------------------

Projet en cours de construction.

L’application permet déjà de saisir un salaire brut ou net, 
d’ajouter des revenus complémentaires et de calculer un revenu 
disponible mensuel estimé. 
Le calcul prend en compte le barème fiscal lorsque le salaire brut est utilisé,
avec une conversion brut -> net basée sur les cotisations sociales réelles en France (2025).
"""

import streamlit as st

# --------------------------
# Conversion brut -> net (avec total cotisations)
# --------------------------
def brut_to_net(salaire_brut_mensuel):
    plafond_secu = 3864  # Plafond mensuel de la Sécurité Sociale (PMSS 2025)

    # Assurance maladie
    cot_maladie = salaire_brut_mensuel * 0.0075

    # Assurance vieillesse
    cot_vieillesse_plaf = min(salaire_brut_mensuel, plafond_secu) * 0.069
    cot_vieillesse_tot = salaire_brut_mensuel * 0.004

    # Retraite complémentaire (Agirc-Arrco tranche 1 et 2)
    cot_retraite1 = min(salaire_brut_mensuel, plafond_secu) * 0.0315
    cot_retraite2 = max(0, salaire_brut_mensuel - plafond_secu) * 0.0864

    # CSG/CRDS (appliquées sur 98,25 % du brut)
    base_csg = salaire_brut_mensuel * 0.9825
    csg_deductible = base_csg * 0.068
    csg_non_deductible = base_csg * 0.029
    crds = base_csg * 0.005

    # Total cotisations salariales
    total_cotisations = (
        cot_maladie + cot_vieillesse_plaf + cot_vieillesse_tot +
        cot_retraite1 + cot_retraite2 +
        csg_deductible + csg_non_deductible + crds
    )

    salaire_net = salaire_brut_mensuel - total_cotisations
    return round(salaire_net, 2), round(total_cotisations, 2)


# --------------------------
# Fonctions principales
# --------------------------
def calcul_depuis_brut(salaire_brut, revenus_complementaires, parts=1):
    salaire_net_mensuel, total_cotisations = brut_to_net(salaire_brut)
    salaire_net_annuel = salaire_net_mensuel * 12
    revenus_complementaires_annuels = revenus_complementaires * 12

    # Abattement frais pro
    abattement = max(472, min(salaire_net_annuel * 0.10, 14157))
    revenu_imposable = salaire_net_annuel - abattement + revenus_complementaires_annuels

    # Barème impôt 2025
    qf = revenu_imposable / parts
    tranches = [
        (0, 11294, 0.0),
        (11295, 28797, 0.11),
        (28798, 82341, 0.30),
        (82342, 177106, 0.41),
        (177107, float("inf"), 0.45)
    ]

    impot_part = 0
    for bas, haut, taux in tranches:
        if qf > bas:
            impot_part += (min(qf, haut) - bas) * taux

    impot_total_annuel = impot_part * parts
    revenu_disponible_annuel = (salaire_net_annuel + revenus_complementaires_annuels) - impot_total_annuel

    impot_mensuel = impot_total_annuel / 12
    revenu_disponible_mensuel = revenu_disponible_annuel / 12

    return salaire_net_mensuel, impot_mensuel, revenu_disponible_mensuel, total_cotisations


def calcul_depuis_net(salaire_net, revenus_complementaires):
    revenu_disponible = salaire_net + revenus_complementaires
    return salaire_net, 0.0, revenu_disponible, 0.0


# --------------------------
# Interface Streamlit
# --------------------------
st.markdown("<h1 style='text-align: center;'>Accueil - BudgetPilot</h1>", unsafe_allow_html=True)
st.subheader("Entrez vos revenus mensuels")

# Sélecteur type de salaire
choix_salaire = st.selectbox(
    "Choisissez le type de salaire que vous souhaitez saisir :",
    ["Salaire net", "Salaire brut"]
)

# Champs en fonction du choix
salaire_net = 0.0
salaire_brut = 0.0

if choix_salaire == "Salaire net":
    salaire_net = st.number_input("Salaire net mensuel (€)", min_value=0.0, step=100.0)
elif choix_salaire == "Salaire brut":
    salaire_brut = st.number_input("Salaire brut mensuel (€)", min_value=0.0, step=100.0)

# Revenus complémentaires
revenus_complementaires = st.number_input("Revenus complémentaires nets (€)", min_value=0.0, step=50.0)

# Parts fiscales (seulement pour le brut)
parts = 1.0
if choix_salaire == "Salaire brut":
    parts = st.number_input("Nombre de parts fiscales", min_value=0.5, step=0.5, value=1.0)

# --------------------------
# Bouton de calcul
# --------------------------
if st.button("Calculer mon revenu disponible"):
    if choix_salaire == "Salaire net" and salaire_net > 0:
        salaire_net_mensuel, impot_mensuel, dispo_mensuel, cotisations = calcul_depuis_net(salaire_net, revenus_complementaires)

        st.metric("Salaire net mensuel saisi", f"{salaire_net_mensuel:,.0f} €")
        st.metric("Revenu disponible mensuel", f"{dispo_mensuel:,.0f} €")

    elif choix_salaire == "Salaire brut" and salaire_brut > 0:
        salaire_net_mensuel, impot_mensuel, dispo_mensuel, total_cotisations = calcul_depuis_brut(salaire_brut, revenus_complementaires, parts)

        st.metric("Salaire brut mensuel", f"{salaire_brut:,.0f} €")
        st.metric("Cotisations sociales mensuelles", f"-{total_cotisations:,.0f} €")
        st.metric("Salaire net avant impôt", f"{salaire_net_mensuel:,.0f} €")
        st.metric("Impôt sur le revenu mensuel", f"-{impot_mensuel:,.0f} €")
        st.metric("Revenu disponible mensuel", f"{dispo_mensuel:,.0f} €")

    else:
        st.error("Veuillez entrer un montant de salaire valide.")
