from data_base.connect import Database


class StatsDb(Database):
    def __init__(self, db_name="gestion_stock"):
        super().__init__(db_name)

    # Runs a query and returns the rows (empty list on error)
    def _fetch(self, sql, params=()):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred in the statistics query: {e}")
            return []
        finally:
            conn.close()

    # Filter for validated or delivered orders (alias: c)
    def _orderWhere(self, since, idClient):
        where = ["c.statut IN ('validee', 'livree')"]
        params = []
        if since:
            where.append("c.date_commande >= %s")
            params.append(since)
        if idClient:
            where.append("c.id_client = %s")
            params.append(idClient)
        return " AND ".join(where), params

    # Filter for invoices (aliases: f and c)
    def _invoiceWhere(self, since, idClient):
        where = ["1 = 1"]
        params = []
        if since:
            where.append("f.date_facture >= %s")
            params.append(since.date())
        if idClient:
            where.append("c.id_client = %s")
            params.append(idClient)
        return " AND ".join(where), params

    # Returns (revenue, order count, margin)
    def getSummary(self, since=None, idClient=None):
        where, params = self._orderWhere(since, idClient)
        rev = self._fetch(f"SELECT COALESCE(SUM(c.total), 0), COUNT(*) "
                          f"FROM commande c WHERE {where}", params)
        mar = self._fetch("SELECT COALESCE(SUM(l.quantite * (l.prix_unitaire - p.prix_achat)), 0) "
                          "FROM commande c "
                          "JOIN ligne_commande l ON l.id_commande = c.id_commande "
                          "JOIN produit p ON p.id_produit = l.id_produit "
                          f"WHERE {where}", params)
        revenue = float(rev[0][0]) if rev else 0.0
        count = int(rev[0][1]) if rev else 0
        margin = float(mar[0][0]) if mar else 0.0
        return revenue, count, margin

    # Returns (total invoices, paid amount)
    def getCollection(self, since=None, idClient=None):
        where, params = self._invoiceWhere(since, idClient)
        rows = self._fetch("SELECT COALESCE(SUM(f.montant_total), 0), "
                           "COALESCE(SUM(CASE WHEN f.statut_paiement = 'paye' "
                           "THEN f.montant_total ELSE 0 END), 0) "
                           "FROM facture f JOIN commande c ON c.id_commande = f.id_commande "
                           f"WHERE {where}", params)
        return (float(rows[0][0]), float(rows[0][1])) if rows else (0.0, 0.0)

    # Returns (out of stock count, low stock count)
    def getStockAlerts(self):
        rows = self._fetch("SELECT COALESCE(SUM(quantite_stock <= 0), 0), "
                           "COALESCE(SUM(quantite_stock > 0 AND quantite_stock <= seuil_alerte), 0) "
                           "FROM produit")
        return (int(rows[0][0]), int(rows[0][1])) if rows else (0, 0)

    # Returns (12-month revenue, 12-month margin) for the current year
    def getMonthly(self, idClient=None):
        extra = " AND c.id_client = %s" if idClient else ""
        params = [idClient] if idClient else []
        base = ("c.statut IN ('validee', 'livree') "
                "AND YEAR(c.date_commande) = YEAR(CURDATE())" + extra)

        revRows = self._fetch("SELECT MONTH(c.date_commande), SUM(c.total) FROM commande c "
                              f"WHERE {base} GROUP BY MONTH(c.date_commande)", params)
        marRows = self._fetch("SELECT MONTH(c.date_commande), "
                              "SUM(l.quantite * (l.prix_unitaire - p.prix_achat)) "
                              "FROM commande c "
                              "JOIN ligne_commande l ON l.id_commande = c.id_commande "
                              "JOIN produit p ON p.id_produit = l.id_produit "
                              f"WHERE {base} GROUP BY MONTH(c.date_commande)", params)

        revenue = [0.0] * 12
        margin = [0.0] * 12
        for month, value in revRows:
            revenue[int(month) - 1] = float(value)
        for month, value in marRows:
            margin[int(month) - 1] = float(value)
        return revenue, margin

    # Returns (totals by payment method, totals by payment status)
    def getPayments(self, since=None, idClient=None):
        where, params = self._invoiceWhere(since, idClient)
        base = ("FROM facture f JOIN commande c ON c.id_commande = f.id_commande "
                f"WHERE {where} ")
        methods = self._fetch(f"SELECT f.mode_paiement, SUM(f.montant_total) {base}"
                              "GROUP BY f.mode_paiement", params)
        statuses = self._fetch(f"SELECT f.statut_paiement, SUM(f.montant_total) {base}"
                               "GROUP BY f.statut_paiement", params)
        return ({key: float(value) for key, value in methods},
                {key: float(value) for key, value in statuses})

    # Top 5 best-selling products
    def getTopProducts(self, since=None, idClient=None):
        where, params = self._orderWhere(since, idClient)
        return self._fetch(
            "SELECT p.designation, SUM(l.quantite) AS qte, p.prix_vente, "
            "SUM(l.quantite * l.prix_unitaire) AS ca, "
            "SUM(l.quantite * (l.prix_unitaire - p.prix_achat)) AS marge "
            "FROM ligne_commande l "
            "JOIN commande c ON c.id_commande = l.id_commande "
            "JOIN produit p ON p.id_produit = l.id_produit "
            f"WHERE {where} "
            "GROUP BY p.id_produit, p.designation, p.prix_vente "
            "ORDER BY qte DESC, ca DESC LIMIT 5", params)

    # Top 5 clients (by total purchases)
    def getTopClients(self, since=None, idClient=None):
        where, params = self._orderWhere(since, idClient)
        return self._fetch(
            "SELECT cl.nom, COUNT(*), SUM(c.total), MAX(c.date_commande) "
            "FROM commande c JOIN client cl ON cl.id_client = c.id_client "
            f"WHERE {where} "
            "GROUP BY c.id_client, cl.nom "
            "ORDER BY SUM(c.total) DESC LIMIT 5", params)