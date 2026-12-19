from datetime import datetime, timedelta

from data_base.connect import Database


class AnalysisDb(Database):
    def __init__(self, db_name="gestion_stock"):
        super().__init__(db_name)

    # Run a query and return results (empty list on error)
    def _fetch(self, sql, params=()):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred in the analysis query: {e}")
            return []
        finally:
            conn.close()

    # Return a full stock and movement report for the last `days`
    def getReport(self, days=30):
        since = datetime.now() - timedelta(days=days)

        rows = self._fetch(
            "SELECT p.id_produit, p.reference, p.designation, c.libelle, "
            "p.quantite_stock, p.seuil_alerte, p.prix_achat, p.prix_vente, "
            "COALESCE(SUM(CASE WHEN m.type_mouvement = 'entree' AND m.date_mouvement >= %s "
            "THEN m.quantite END), 0) AS entrees, "
            "COALESCE(SUM(CASE WHEN m.type_mouvement = 'sortie' AND m.date_mouvement >= %s "
            "THEN m.quantite END), 0) AS sorties, "
            "COALESCE(SUM(CASE WHEN m.type_mouvement = 'ajustement' AND m.date_mouvement >= %s "
            "THEN 1 END), 0) AS ajustements, "
            "MAX(CASE WHEN m.type_mouvement = 'sortie' THEN m.date_mouvement END) AS derniere_sortie "
            "FROM produit p "
            "LEFT JOIN categorie c ON c.id_categorie = p.id_categorie "
            "LEFT JOIN mouvement_stock m ON m.id_produit = p.id_produit "
            "GROUP BY p.id_produit, p.reference, p.designation, c.libelle, "
            "p.quantite_stock, p.seuil_alerte, p.prix_achat, p.prix_vente "
            "ORDER BY p.designation", (since, since, since))

        products = []
        for r in rows:
            qty = int(r[4])
            sold = int(r[9])
            avg = sold / days
            products.append({
                "id": r[0], "ref": r[1], "name": r[2], "category": r[3] or "",
                "qty": qty, "threshold": int(r[5]),
                "buy": float(r[6]), "sell": float(r[7]),
                "entries": int(r[8]), "sold": sold, "adjustments": int(r[10]),
                "last_exit": str(r[11])[:10] if r[11] else "never",
                "avg_daily": round(avg, 3),
                "coverage_days": round(qty / avg, 1) if avg > 0 else None,
                "stock_value": round(qty * float(r[6]), 2),
            })

        adjRows = self._fetch(
            "SELECT m.date_mouvement, p.designation, m.quantite, m.motif "
            "FROM mouvement_stock m JOIN produit p ON p.id_produit = m.id_produit "
            "WHERE m.type_mouvement = 'ajustement' AND m.date_mouvement >= %s "
            "ORDER BY m.date_mouvement DESC LIMIT 10", (since,))
        adjustments = [{"date": str(a[0])[:10], "name": a[1], "qty": int(a[2]), "motif": a[3] or ""}
                       for a in adjRows]

        totals = {
            "products": len(products),
            "units": sum(p["qty"] for p in products),
            "value": round(sum(p["stock_value"] for p in products), 2),
            "entries": sum(p["entries"] for p in products),
            "exits": sum(p["sold"] for p in products),
            "adjustments": sum(p["adjustments"] for p in products),
        }
        return {"days": days, "products": products, "adjustments": adjustments, "totals": totals}