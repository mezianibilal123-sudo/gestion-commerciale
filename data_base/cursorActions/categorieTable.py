from data_base.connect import Database


class categories(Database):
    def __init__(self, db_name="gestion_stock"):
        super().__init__(db_name)

    def getCategories(self):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT 	id_categorie, libelle, description FROM categorie ORDER BY libelle")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching categories: {e}")
            return []
        finally:
            conn.close()

    def addCategorie(self, name, descrip):
        conn = self.connect()
        if not conn:
            return False
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO categorie (libelle, description) VALUES (%s, %s)",
                           (name, descrip))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error occurred while adding category: {e}")
            return False
        finally:
            conn.close()

    def updateCategorie(self, id, name, descrip):
        conn = self.connect()
        if not conn:
            return False
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE categorie SET libelle = %s, description = %s WHERE 	id_categorie = %s",
                           (name, descrip, id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error occurred while updating category: {e}")
            return False
        finally:
            conn.close()

    def deleteCategorie(self, id):
        conn = self.connect()
        if not conn:
            return False
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM categorie WHERE id_categorie = %s", (id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error occurred while deleting category: {e}")
            return False
        finally:
            conn.close()
    def searchCategories(self, keyword):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id_categorie, libelle, description FROM categorie "
                "WHERE libelle LIKE %s ORDER BY libelle",
                (f"%{keyword}%",))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while searching categories: {e}")
            return []
        finally:
            conn.close()