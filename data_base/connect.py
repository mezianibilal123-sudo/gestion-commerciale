import mysql.connector
from mysql.connector import Error


class Database:
    def __init__(self, db_name="gestion_stock"):
        self.db_name = db_name
        self.host = "localhost"
        self.database = "gestion_stock"
        self.user = "root"
        self.password = ""
        self.conn = None
        self.cursor = None

    # ======== def to start the connection with the database =======
    def connect(self):
        try:
            self.conn = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
            )
            self.cursor = self.conn.cursor()
            if self.conn.is_connected():
                print("the connection is established")
                return self.conn

        except Error as e:
            print("error occurred:", e)
            return None

        # ======== def to close the connection with the database ====

    def close(self):
        if self.conn and self.conn.is_connected():
            self.conn.close()

        # ========= def for runing all the Querys  =======

    def runTheQuery(self, query, tableName):
        try:
            if not self.conn or not self.conn.is_connected():
                self.connect()
                
            self.cursor.execute(query)
            self.conn.commit()
            print(f"Table '{tableName}' created successfully!")
        except mysql.connector.Error as err:
            print(f"Error creating table {tableName}: {err}")


            # ============== the tables creation functions ===========

            # ---- categorietable ++

    def categorieTable(self):
        query = """ 
                CREATE TABLE IF NOT EXISTS categorie (
                id_categorie INT AUTO_INCREMENT PRIMARY KEY,
                libelle      VARCHAR(100) NOT NULL UNIQUE,
                description  TEXT NULL
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4; """
        self.runTheQuery(query, "categorie")

            # ----- produit table ++

    def produitTable(self):
        query = """CREATE TABLE IF NOT EXISTS produit (
                id_produit     INT AUTO_INCREMENT PRIMARY KEY,
                reference      VARCHAR(50)   NOT NULL UNIQUE,
                designation    VARCHAR(150)  NOT NULL,
                prix_achat     DECIMAL(10,2) NOT NULL DEFAULT 0.00,
                prix_vente     DECIMAL(10,2) NOT NULL DEFAULT 0.00,
                quantite_stock INT           NOT NULL DEFAULT 0,
                seuil_alerte   INT           NOT NULL DEFAULT 5,
                id_categorie   INT           NOT NULL,
                CONSTRAINT fk_produit_categorie
                FOREIGN KEY (id_categorie) REFERENCES categorie(id_categorie)
                ON UPDATE CASCADE
                ON DELETE RESTRICT
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4; """
        self.runTheQuery(query, "produit")

            #----------- the client table ++

    def clientTable(self):
        query = """CREATE TABLE IF NOT EXISTS client (
                id_client INT AUTO_INCREMENT PRIMARY KEY,
                nom       VARCHAR(100) NOT NULL,
                telephone VARCHAR(20)  NULL,
                email     VARCHAR(150) NULL UNIQUE,
                adresse   VARCHAR(255) NULL 
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4; """
        self.runTheQuery(query, "client")

            # ------------ the commande table ++
    def commandeTable(self):
        query = """ CREATE TABLE IF NOT EXISTS commande (
                id_commande   INT AUTO_INCREMENT PRIMARY KEY, 
                date_commande DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                id_client     INT NOT NULL,
                statut        ENUM('en_attente','validee','livree','annulee') NOT NULL DEFAULT 'en_attente',
                total         DECIMAL(12,2) NOT NULL DEFAULT 0.00,
                CONSTRAINT fk_commande_client
                FOREIGN KEY (id_client) REFERENCES client(id_client)
                ON UPDATE CASCADE
                ON DELETE RESTRICT
        )  ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;  """
        self.runTheQuery(query, "commande")
    
           # ------------- ligne_commande table ++

    def ligne_commandeTable(self):
        query = """
                CREATE TABLE IF NOT EXISTS ligne_commande (
                id_ligne      INT AUTO_INCREMENT PRIMARY KEY,
                id_commande   INT NOT NULL,
                id_produit    INT NOT NULL,
                quantite      INT NOT NULL CHECK (quantite > 0),
                prix_unitaire DECIMAL(10,2) NOT NULL,
                CONSTRAINT fk_ligne_commande
                FOREIGN KEY (id_commande) REFERENCES commande(id_commande)
                ON UPDATE CASCADE
                ON DELETE CASCADE,
                CONSTRAINT fk_ligne_produit
                FOREIGN KEY (id_produit) REFERENCES produit(id_produit)
                ON UPDATE CASCADE
                ON DELETE RESTRICT
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                 """
        self.runTheQuery(query, "ligne_commande")

            # -------------- facture table ++

    def factureTable(self):
        query = """
            CREATE TABLE IF NOT EXISTS facture (
            id_facture      INT AUTO_INCREMENT PRIMARY KEY,
            numero_facture  VARCHAR(30) NOT NULL UNIQUE,
            date_facture    DATE NOT NULL,
            id_commande     INT NOT NULL UNIQUE,
            montant_total   DECIMAL(12,2) NOT NULL,
            statut_paiement ENUM('non_paye','partiel','paye') NOT NULL DEFAULT 'non_paye',
            remise          DECIMAL(5,2) NOT NULL DEFAULT 0.00,
            mode_paiement   ENUM('especes','carte','cheque','virement') NULL DEFAULT NULL,
            montant_paye    DECIMAL(12,2) NOT NULL DEFAULT 0.00,
            CONSTRAINT fk_facture_commande
            FOREIGN KEY (id_commande) REFERENCES commande(id_commande)
            ON UPDATE CASCADE
            ON DELETE RESTRICT
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        self.runTheQuery(query, "facture")

        #------------- mouvement_stock ++

    def mouvement_stockTable(self):
        query = """
                CREATE TABLE IF NOT EXISTS mouvement_stock (
                id_mouvement   INT AUTO_INCREMENT PRIMARY KEY,
                id_produit     INT NOT NULL,
                date_mouvement DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                type_mouvement ENUM('entree','sortie','ajustement') NOT NULL,
                quantite       INT NOT NULL,
                motif          VARCHAR(255) NULL,
                CONSTRAINT fk_mouvement_produit
                FOREIGN KEY (id_produit) REFERENCES produit(id_produit)
                ON UPDATE CASCADE
                ON DELETE RESTRICT
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4; """
        self.runTheQuery(query, "mouvement_stock")












