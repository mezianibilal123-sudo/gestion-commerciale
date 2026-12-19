from data_base.connect import Database

class clientDb(Database):
    def __init__(self, dbName = "gestion_stock"):
        super().__init__(dbName)

    def addClient(self, name, phone, email, address):
        conn = self.connect()

        if not conn:
            return False

        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO client (nom, telephone, email, adresse) VALUES (%s, %s, %s, %s)", (name, phone, email, address))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error occurred while adding client: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def getClients(self):
        conn = self.connect()

        if not conn:
            return []
        
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id_client, nom, telephone, email, adresse FROM client")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching clients: {e}")
            return []
        finally:
            if conn:
                conn.close()

    def updateClient(self, client_id, nom, telephone, email, adresse):
        conn = self.connect()

        if not conn:
            return False

        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE client SET nom = %s, telephone = %s, email = %s, adresse = %s WHERE id_client = %s", (nom, telephone, email, adresse, client_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error occurred while updating client: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def deleteClient(self, client_id):
        conn = self.connect()

        if not conn:
            return False

        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM client WHERE id_client = %s", (client_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error occurred while deleting client: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def searchClients(self, search_term):
        conn = self.connect()

        if not conn:
            return []

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id_client, nom, telephone, email, adresse FROM client WHERE nom LIKE %s OR email LIKE %s", (f"%{search_term}%", f"%{search_term}%"))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while searching clients: {e}")
            return []
        finally:
            if conn:
                conn.close()