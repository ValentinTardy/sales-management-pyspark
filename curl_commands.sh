# Test de l'ingestion des ventes (POST)
curl -X 'POST' \
  'http://127.0.0.1:8000/sales' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '[
  {
    "id_vente": 1,
    "region": "Auvergne",
    "prix_HT": 100.0,
    "taux_TVA": 0.2
  },
  {
    "id_vente": 2,
    "region": "Auvergne",
    "prix_HT": 10.0,
    "taux_TVA": 0.2
  }
]'

# Test de santé (GET)
curl -X 'GET' 'http://127.0.0.1:8000/health' -H 'accept: application/json'