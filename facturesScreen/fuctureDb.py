from data_base.connect import Database
from datetime import datetime


class FactureDb(Database):
    def __init__(self, db_name="gestion_stock"):
        super().__init__(db_name)

        #----> bringing the factures with the client name

    def getInvoices(self):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT f.id_facture, f.numero_facture, f.date_facture, f.id_commande, "
                "cl.nom, f.montant_total, f.mode_paiement, f.statut_paiement "
                "FROM facture f "
                "JOIN commande c ON f.id_commande = c.id_commande "
                "LEFT JOIN client cl ON c.id_client = cl.id_client "
                "ORDER BY f.date_facture DESC, f.id_facture DESC")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching invoices: {e}")
            return []
        finally:
            conn.close()

        # ----> bringing the lines of a specific invoice
    def getInvoiceLines(self, idFacture):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT p.designation, l.quantite, l.prix_unitaire, "
                "(l.quantite * l.prix_unitaire) AS sous_total "
                "FROM facture f "
                "JOIN ligne_commande l ON l.id_commande = f.id_commande "
                "LEFT JOIN produit p ON l.id_produit = p.id_produit "
                "WHERE f.id_facture = %s ORDER BY l.id_ligne",
                (idFacture,))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching invoice lines: {e}")
            return []
        finally:
            conn.close()

        # ------> bringing the billable orders where the statut (validee, livree)
    def getBillableOrders(self):
        conn = self.connect()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT c.id_commande, cl.nom, c.total "
                "FROM commande c LEFT JOIN client cl ON c.id_client = cl.id_client "
                "WHERE c.statut IN ('validee', 'livree') "
                "AND NOT EXISTS (SELECT 1 FROM facture f WHERE f.id_commande = c.id_commande) "
                "ORDER BY c.id_commande")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error occurred while fetching billable orders: {e}")
            return []
        finally:
            conn.close()
        
        #-----> generate the next invoice number
    def _nextNumber(self, cursor):
        prefix = f"FAC-{datetime.now().year}-"
        cursor.execute("SELECT MAX(numero_facture) FROM facture WHERE numero_facture LIKE %s",
                       (prefix + "%",))
        last = cursor.fetchone()[0]
        number = int(last[-4:]) + 1 if last else 1
        return f"{prefix}{number:04d}"
    
    #----->  bringing the number of the next invoice
    def nextInvoiceNumber(self):
        conn = self.connect()
        if not conn:
            return ""
        try:
            return self._nextNumber(conn.cursor())
        except Exception as e:
            print(f"Error occurred while computing the invoice number: {e}")
            return ""
        finally:
            conn.close()

    # save the invoice in the same transaction
    def createInvoice(self, idCommande, remise, modePaiement, statutPaiement):
        if remise < 0 or remise > 100:
            return False, "The discount must be between 0 and 100."

        conn = self.connect()
        if not conn:
            return False, "Database connection failed."
        try:
            cursor = conn.cursor()

            # 1) lock the order and read its status and total
            cursor.execute("SELECT statut, total FROM commande WHERE id_commande = %s FOR UPDATE",
                           (idCommande,))
            order = cursor.fetchone()
            if order is None:
                conn.rollback()
                return False, "Order not found."

            # 2) check the order status
            if order[0] not in ("validee", "livree"):
                conn.rollback()
                return False, "Only validated or delivered orders can be invoiced."

            cursor.execute("SELECT 1 FROM facture WHERE id_commande = %s", (idCommande,))
            if cursor.fetchone():
                conn.rollback()
                return False, "This order already has an invoice."

            # 3) calculate the invoice amount
            total = float(order[1])
            montant = round(total - total * remise / 100, 2)

            # 4) get the next invoice number
            number = self._nextNumber(cursor)

            # 5) insert the invoice
            cursor.execute(
                "INSERT INTO facture (numero_facture, date_facture, id_commande, montant_total, "
                "statut_paiement, remise, mode_paiement) VALUES (%s, CURDATE(), %s, %s, %s, %s, %s)",
                (number, idCommande, montant, statutPaiement, remise, modePaiement))
            idFacture = cursor.lastrowid

            conn.commit()
            return True, (idFacture, number)
        except Exception as e:
            conn.rollback()
            print(f"Error occurred while creating the invoice: {e}")
            return False, "Failed to create the invoice."
        finally:
            conn.close()

    # ---> update the payment status of an invoice
    def updatePayment(self, idFacture, statutPaiement):
        if statutPaiement not in ("non_paye", "partiel", "paye"):
            return False, "Invalid payment status."

        conn = self.connect()
        if not conn:
            return False, "Database connection failed."
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM facture WHERE id_facture = %s", (idFacture,))
            if cursor.fetchone() is None:
                return False, "Invoice not found."

            cursor.execute("UPDATE facture SET statut_paiement = %s WHERE id_facture = %s",
                           (statutPaiement, idFacture))
            conn.commit()
            return True, ""
        except Exception as e:
            conn.rollback()
            print(f"Error occurred while updating the payment status: {e}")
            return False, "Failed to update the payment status."
        finally:
            conn.close()


        # get the head of the fucture 
    def getInvoiceData(self, idFacture):
        conn = self.connect()
        if not conn:
            return None
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT f.numero_facture, f.date_facture, f.id_commande, cl.nom, cl.telephone, "
                "cl.email, cl.adresse, f.remise, f.montant_total, f.mode_paiement, f.statut_paiement "
                "FROM facture f "
                "JOIN commande c ON f.id_commande = c.id_commande "
                "LEFT JOIN client cl ON c.id_client = cl.id_client "
                "WHERE f.id_facture = %s", (idFacture,))
            row = cursor.fetchone()
            if row is None:
                return None
            return {"number": row[0], "date": str(row[1]), "order_id": row[2],
                    "client": row[3] or "", "phone": row[4] or "", "email": row[5] or "",
                    "address": row[6] or "", "remise": float(row[7]),
                    "total": float(row[8]), "method": row[9], "status": row[10]}
        except Exception as e:
            print(f"Error occurred while fetching the invoice data: {e}")
            return None
        finally:
            conn.close()
