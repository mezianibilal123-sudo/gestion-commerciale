from data_base.connect import Database
from datetime import datetime, date

# Allowed status transitions
ALLOWED = {"en_attente": ("validee", "annulee"),
           "validee":    ("livree", "annulee"),
           "livree":     (),
           "annulee":    ()}

class CommandDb(Database):
    def __init__(self, db_name="gestion_stock"):
        super().__init__(db_name)

    # Get all orders with client name (newest first)
    def getOrders(self):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT c.id_commande, c.date_commande, cl.nom, c.statut, c.total "
                "FROM commande c LEFT JOIN client cl ON c.id_client = cl.id_client "
                "ORDER BY c.date_commande DESC, c.id_commande DESC")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching orders: {e}")
            return []
        finally:
            conn.close()

    # Change the status and update the stock in the same transaction
    def updateStatus(self, idCommande, newStatus):
        conn = self.connect()
        if not conn:
            return False, "Database connection failed."
        try:
            cursor = conn.cursor()

            # 1) Current status (with row lock)
            cursor.execute("SELECT statut FROM commande WHERE id_commande = %s FOR UPDATE",
                           (idCommande,))
            row = cursor.fetchone()
            if row is None:
                conn.rollback()
                return False, "Order not found."
            oldStatus = row[0]

            # 2) Check if the status change is allowed
            if newStatus not in ALLOWED.get(oldStatus, ()):
                conn.rollback()
                return False, f"Cannot change status from {oldStatus} to {newStatus}."

            # 3) Order items
            cursor.execute(
                "SELECT l.id_produit, l.quantite, p.designation "
                "FROM ligne_commande l JOIN produit p ON l.id_produit = p.id_produit "
                "WHERE l.id_commande = %s", (idCommande,))
            lines = cursor.fetchall()

            # 4) Stock update
            if newStatus == "validee":
                for idProduit, quantite, designation in lines:
                    cursor.execute(
                        "UPDATE produit SET quantite_stock = quantite_stock - %s "
                        "WHERE id_produit = %s AND quantite_stock >= %s",
                        (quantite, idProduit, quantite))
                    if cursor.rowcount == 0:
                        conn.rollback()
                        return False, f"Not enough stock for '{designation}'."
                    cursor.execute(
                        "INSERT INTO mouvement_stock (id_produit, type_mouvement, quantite, motif) "
                        "VALUES (%s, 'sortie', %s, %s)",
                        (idProduit, quantite, f"Commande #{idCommande}"))

            elif newStatus == "annulee" and oldStatus == "validee":
                for idProduit, quantite, designation in lines:
                    cursor.execute(
                        "UPDATE produit SET quantite_stock = quantite_stock + %s "
                        "WHERE id_produit = %s", (quantite, idProduit))
                    cursor.execute(
                        "INSERT INTO mouvement_stock (id_produit, type_mouvement, quantite, motif) "
                        "VALUES (%s, 'entree', %s, %s)",
                        (idProduit, quantite, f"Annulation commande #{idCommande}"))

            # 5) Save the new status
            cursor.execute("UPDATE commande SET statut = %s WHERE id_commande = %s",
                           (newStatus, idCommande))

            conn.commit()
            return True, ""
        except Exception as e:
            conn.rollback()
            print(f"Error occurred while updating the order status: {e}")
            return False, "Failed to update the status."
        finally:
            conn.close()

    # Get items for a specific order with product name
    def getOrderLines(self, idCommande):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT p.designation, l.quantite, l.prix_unitaire, "
                "(l.quantite * l.prix_unitaire) AS sous_total "
                "FROM ligne_commande l LEFT JOIN produit p ON l.id_produit = p.id_produit "
                "WHERE l.id_commande = %s ORDER BY l.id_ligne",
                (idCommande,))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching order lines: {e}")
            return []
        finally:
            conn.close()

    def createOrder(self, idClient, lines, orderDate=None):

        if not lines:
            return False, "the order had no lines"

        conn = self.connect()
        if not conn:
            return False, "Database connection failed."
        
        try:
            cursor = conn.cursor()
            total = round(sum(line[4] for line in lines), 2)
            # Chosen day + current time
            orderDateTime = datetime.combine(orderDate or date.today(),
                                             datetime.now().time().replace(microsecond=0))
            cursor.execute(
                "INSERT INTO commande (date_commande, id_client, statut, total) "
                "VALUES (%s, %s, %s, %s)",
                (orderDateTime, idClient, "en_attente", total))
            idCommande = cursor.lastrowid

            cursor.executemany(
                "INSERT INTO ligne_commande (id_commande, id_produit, quantite, prix_unitaire) "
                "VALUES (%s, %s, %s, %s)",
                [(idCommande, line[0], line[2], line[3]) for line in lines])
            
            conn.commit()
            return True, idCommande
        except Exception as e:
            conn.rollback()
            print(f"Error occurred while creating the order: {e}")
            return False, "Failed to save the order."
        finally:
            conn.close()