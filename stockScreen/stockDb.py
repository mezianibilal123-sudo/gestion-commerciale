from data_base.connect import Database


class StockDb(Database):
    def __init__(self, db_name="gestion_stock"):
        super().__init__(db_name)

    def getStock(self):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id_produit, reference, designation, quantite_stock, seuil_alerte "
                "FROM produit ORDER BY designation")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching stock: {e}")
            return []
        finally:
            conn.close()
            
    def getMovements(self):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT m.id_mouvement, p.designation, m.date_mouvement, "
                "m.type_mouvement, m.quantite, m.motif "
                "FROM mouvement_stock m "
                "LEFT JOIN produit p ON m.id_produit = p.id_produit "
                "ORDER BY m.date_mouvement DESC, m.id_mouvement DESC")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching movements: {e}")
            return []
        finally:
            conn.close()

    def addMovement(self, idProduit, typeMouvement, quantite, motif):
        if typeMouvement not in ("entree", "sortie"):
            return False, "Invalid movement type."

        conn = self.connect()
        if not conn:
            return False, "Database connection failed."
        try:
            cursor = conn.cursor()

            if typeMouvement == "entree":
                cursor.execute(
                    "UPDATE produit SET quantite_stock = quantite_stock + %s "
                    "WHERE id_produit = %s",
                    (quantite, idProduit))
            else:
                cursor.execute(
                    "UPDATE produit SET quantite_stock = quantite_stock - %s "
                    "WHERE id_produit = %s AND quantite_stock >= %s",
                    (quantite, idProduit, quantite))
                if cursor.rowcount == 0:
                    conn.rollback()
                    return False, "Not enough stock for this output."

            cursor.execute(
                "INSERT INTO mouvement_stock (id_produit, type_mouvement, quantite, motif) "
                "VALUES (%s, %s, %s, %s)",
                (idProduit, typeMouvement, quantite, motif or None))

            conn.commit()
            return True, ""
        except Exception as e:
            conn.rollback()
            print(f"Error occurred while adding movement: {e}")
            return False, "Failed to save the movement."
        finally:
            conn.close()

