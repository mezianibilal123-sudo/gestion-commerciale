from data_base.connect import Database


class VentesDb(Database):
    def __init__(self, db_name="gestion_stock"):
        super().__init__(db_name)

# --> bring sales data just valideted and delivered
    def getSales(self, since=None, keyword=""):
        conn = self.connect()
        if not conn:
            return []
        try:
            where, params = self._where(since, keyword)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT c.id_commande, c.date_commande, cl.nom, c.statut, c.total, "
                "COALESCE(SUM(l.quantite * (l.prix_unitaire - p.prix_achat)), 0) AS marge "
                "FROM commande c "
                "LEFT JOIN client cl ON c.id_client = cl.id_client "
                "LEFT JOIN ligne_commande l ON l.id_commande = c.id_commande "
                "LEFT JOIN produit p ON p.id_produit = l.id_produit "
                f"WHERE {where} "
                "GROUP BY c.id_commande, c.date_commande, cl.nom, c.statut, c.total "
                "ORDER BY c.date_commande DESC, c.id_commande DESC", params)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching sales: {e}")
            return []
        finally:
            conn.close()

    def getTopProducts(self, since=None, keyword=""):
        conn = self.connect()
        if not conn:
            return []
        try:
            where, params = self._where(since, keyword)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT p.designation, SUM(l.quantite) AS qte, "
                "SUM(l.quantite * l.prix_unitaire) AS ca, "
                "SUM(l.quantite * (l.prix_unitaire - p.prix_achat)) AS marge "
                "FROM ligne_commande l "
                "JOIN commande c ON c.id_commande = l.id_commande "
                "LEFT JOIN client cl ON c.id_client = cl.id_client "
                "JOIN produit p ON p.id_produit = l.id_produit "
                f"WHERE {where} "
                "GROUP BY p.id_produit, p.designation "
                "ORDER BY qte DESC, ca DESC", params)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching top products: {e}")
            return []
        finally:
            conn.close()

        # 
    def _where(self, since, keyword):
        where = ["c.statut IN ('validee', 'livree')"]
        params = []
        if since:
            where.append("c.date_commande >= %s")
            params.append(since)
        if keyword:
            where.append("cl.nom LIKE %s")
            params.append(f"%{keyword}%")
        return " AND ".join(where), params