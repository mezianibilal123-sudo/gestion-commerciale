from data_base.connect import Database

class ProductDb(Database):
    def __init__(self, dbName = "gestion_stock"):
        super().__init__(dbName)

    def getPro(self):
        conn = self.connect()

        if not conn:
            return[]
        try:
            cursor = conn.cursor()
            sql = "SELECT p.id_produit, p.reference, p.designation, p.prix_achat," \
                " p.prix_vente, p.quantite_stock, p.seuil_alerte, c.libelle" \
                " FROM produit p " \
                "LEFT JOIN categorie c on p.id_categorie = c.id_categorie" \
                " ORDER BY p.reference"
            cursor.execute(sql)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching products: {e}")
            return []
        finally:
            conn.close()


    def UpdatePro(self, productId, newReference, newDesignation, newPrixV, newPrixCH, newStock, newSeuil, newCategories):
        conn = self.connect()
        if not conn:
            return False
        try:
            cursor = conn.cursor()
            #the sql is not like the database=======
            sql = "UPDATE produit SET reference = %s, designation = %s, prix_achat = %s, prix_vente = %s, quantite_stock = %s, seuil_alerte = %s, id_categorie = %s WHERE id_produit = %s"
            cursor.execute(sql, (newReference, newDesignation, newPrixCH, newPrixV, newStock, newSeuil, newCategories, productId))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error occurred while updating product: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def searchPro(self, keyword):
        conn = self.connect()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            sql = "SELECT p.id_produit, p.reference, p.designation, " \
            "p.prix_achat, p.prix_vente, p.quantite_stock, p.seuil_alerte, c.libelle" \
            " FROM produit p " \
            "LEFT JOIN categorie c on p.id_categorie = c.id_categorie " \
            "WHERE p.reference LIKE %s OR p.designation LIKE %s"
            cursor.execute(sql, (f"%{keyword}%", f"%{keyword}%"))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while searching products: {e}")
            return []
        finally:
            conn.close()

    def addPro(self, reference, designation, prix_achat, prix_vente, seuil_alerte, quantite_stock, id_categorie):
        conn = self.connect()
        if not conn :
            return False
        try:
            cursor = conn.cursor()
            sql = "INSERT INTO produit (reference, designation, prix_achat, prix_vente, quantite_stock, seuil_alerte, id_categorie) VALUES (%s, %s, %s, %s, %s, %s, %s)"
            cursor.execute(sql, (reference, designation, prix_achat, prix_vente, quantite_stock,  seuil_alerte, id_categorie))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error occurred while adding product: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

    def proDelete(self, productId):
        conn = self.connect()
        if not conn :
            return False
        try:
            cursor = conn.cursor()
            sql = "DELETE FROM produit WHERE id_produit = %s"
            cursor.execute(sql, (productId,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error occurred while deleting product: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()