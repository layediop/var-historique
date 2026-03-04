# 📉 Calculateur de VaR Historique 1D

Application Streamlit pour calculer la **Value at Risk historique 1 jour** sur un portefeuille d'actions.

## 🚀 Lancement rapide

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Lancer l'application
streamlit run app.py
```

L'application s'ouvre automatiquement sur `http://localhost:8501`

---

## ✅ Fonctionnalités

### Paramètres utilisateur
| Paramètre | Détail |
|---|---|
| **Actions** | 10 à 20 actions issues de CAC40 / S&P500 / Eurostoxx50 / SBF120 |
| **Montant investi** | En euros |
| **Quantile VaR** | De 90% à 99% (curseur) |
| **Période** | Date de début et de fin des historiques |
| **Pondérations** | Mode équipondéré ou personnalisé (somme = 1 contrôlée) |

### Résultats affichés
- **VaR 1J** en euros et en pourcentage
- **CVaR** (Expected Shortfall / Conditional VaR)
- **Distribution** des rendements avec zone de perte
- **Évolution** de la valeur du portefeuille + drawdown
- **Rendements annuels** en histogramme
- **Contribution individuelle** de chaque action à la VaR
- **Matrice de corrélation** des rendements
- **Statistiques** : volatilité annualisée, rendement annualisé, Sharpe, Max Drawdown
- **Export CSV** du tableau de synthèse

---

## 📐 Méthodologie VaR Historique

```
1. Téléchargement des prix via Yahoo Finance
2. Calcul des rendements journaliers : r_t = (P_t - P_{t-1}) / P_{t-1}
3. Rendement du portefeuille : r_p = Σ wᵢ · rᵢ
4. VaR = -Quantile(r_p, 1-α) × Montant
5. CVaR = -Moyenne(r_p | r_p ≤ VaR_pct) × Montant
```

---

## 🗂️ Structure

```
var_project/
├── app.py            # Application principale
├── requirements.txt  # Dépendances Python
└── README.md         # Documentation
```

---

## ⚠️ Avertissement

Cette application est développée à des fins **académiques uniquement**.  
Les données proviennent de Yahoo Finance et peuvent être incomplètes.  
Ne pas utiliser pour des décisions d'investissement réelles.
