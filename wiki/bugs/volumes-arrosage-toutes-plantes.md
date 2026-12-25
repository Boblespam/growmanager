---
type: bug
status: corrigé
discovered: 2026-12-16
fixed: 2026-12-16
sources: [backend/app/routers/cultures.py, backend/app/db_init.py, frontend/src/local/handlers/cultures.ts, frontend/src/local/db.ts, frontend/src/local/schema.ts]
---

# Bug : volumes des arrosages « toutes les plantes » comptés N fois

**Signalé le 2026-12-16** par Pik : l'onglet Stats d'une culture affichait 90 à 117 L par jour d'arrosage pour 10 à 13 L réellement versés.

## Symptôme

- Stats culture, graphique « Arrosages (L par jour) » : volume journalier multiplié par le nombre de plantes (ex. 20/09 : 100 L pour 10 L et 10 plantes).
- Déduction du stock d'engrais : chaque arrosage engrais « toutes les plantes » décomptait le stock N fois.
- Calendrier : détail des produits d'un arrosage engrais gonflé ×N (quantités totales stockées sur chaque action, puis multipliées par nb_plantes à l'affichage).
- Les arrosages saisis en cochant les plantes une par une n'étaient pas touchés.

## Cause

`ArrosageModal` en mode « toutes les plantes » envoie une seule action globale avec `volume_l` = total. `create_action` (backend et handler local) l'éclate en une action par plante active, mais recopiait les `parametres` tels quels : chaque action par plante portait le **total** dans `volume_l` (et les `produits_calcules` totaux). Or la convention des actions par plante est `volume_l` = volume par plante. Le calcul de coût culture contournait déjà le problème (préférence pour `volume_par_plante_l`, commentaire « bug de stockage »), mais pas `get_stats`, ni la déduction de stock.

## Correctif

1. **Création** : `_params_arrosage_par_plante()` (backend, `cultures.py`) et `paramsArrosageParPlante()` (local) normalisent les paramètres à l'éclatement : `volume_l` = `volume_par_plante_l` = total / nb plantes ciblées, `volume_total_l` = total, `nb_plantes`, `produits_calcules` ramenés à 1 plante. Sans effet si `volume_total_l` est déjà présent ou si l'action n'est pas un arrosage.
2. **Stats** (`get_stats` backend + handler local) : pour une action par plante, `volume_par_plante_l` fait foi, sinon `volume_l`.
3. **Migration des données** : `_fix_volumes_arrosage_par_plante()` dans `db_init.run_migrations()` et `SCHEMA_VERSION` 7 côté SQLite local. Cible les arrosages par plante sans `volume_total_l` dont `volume_l` > `volume_par_plante_l` × 1,05 : `volume_total_l` = ancien `volume_l`, `volume_l` = `volume_par_plante_l`, produits divisés par le ratio. Idempotent. Testé sur une copie des données de prod (culture 12 : 19 jours touchés, retour à 10 à 13 L/jour).

## Non traité

Le stock d'engrais déjà décompté en trop n'est **pas** recrédité automatiquement (Pik a pu réajuster ses stocks à la main). Calcul de l'excédent par produit possible à la demande.

## À retenir

Toute action éclatée par plante doit porter des valeurs **par plante**. Un nouveau type d'action avec volume ou quantité doit passer par la même normalisation à l'éclatement.

## See Also

- [[architecture/patterns]]
