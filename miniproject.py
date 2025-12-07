import sqlite3
import mysql.connector
from abc import ABC, abstractmethod

class Produit:
    def __init__(self, id=None, nom=None, prix=None):
        self.id = id
        self.nom = nom
        self.prix = prix
    
    def __str__(self):
        return f"Produit(id={self.id}, nom='{self.nom}', prix={self.prix})"

class Client:
    def __init__(self, id=None, nom=None, email=None):
        self.id = id
        self.nom = nom
        self.email = email
    
    def __str__(self):
        return f"Client(id={self.id}, nom='{self.nom}', email='{self.email}')"
class DatabaseDAO(ABC):
    @abstractmethod
    def ajouter_produit(self, produit):
        pass
    
    @abstractmethod
    def ajouter_client(self, client):
        pass
    
    @abstractmethod
    def lister_produits(self):
        pass
    
    @abstractmethod
    def lister_clients(self):
        pass
    
    @abstractmethod
    def rechercher_client_par_email(self, email):
        pass
    
    @abstractmethod
    def modifier_prix_produit(self, produit_id, nouveau_prix):
        pass
    
    @abstractmethod
    def creer_tables(self):
        pass
class SQLiteDAO(DatabaseDAO):
    def __init__(self, db_name="boutique.db"):
        self.db_name = db_name
        self.connection = None
        self.connect()
        self.creer_tables()
    
    def connect(self):
        try:
            self.connection = sqlite3.connect(self.db_name)
            self.connection.row_factory = sqlite3.Row
            print(f" Connexion à SQLite établie: {self.db_name}")
        except sqlite3.Error as e:
            print(f"Erreur SQLite: {e}")
    
    def creer_tables(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS produits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    prix REAL NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS clients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL
                )
            ''')
            self.connection.commit()
            print("✓ Tables créées/verifiées")
        except sqlite3.Error as e:
            print(f"Erreur création tables: {e}")
    
    def ajouter_produit(self, produit):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO produits (nom, prix) VALUES (?, ?)
            ''', (produit.nom, produit.prix))
            self.connection.commit()
            produit.id = cursor.lastrowid
            print(f"✓ Produit ajouté: {produit}")
            return produit.id
        except sqlite3.Error as e:
            print(f"Erreur ajout produit: {e}")
            return None
    
    def ajouter_client(self, client):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO clients (nom, email) VALUES (?, ?)
            ''', (client.nom, client.email))
            self.connection.commit()
            client.id = cursor.lastrowid
            print(f"✓ Client ajouté: {client}")
            return client.id
        except sqlite3.Error as e:
            print(f"Erreur ajout client: {e}")
            return None
    
    def lister_produits(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM produits')
            rows = cursor.fetchall()
            produits = []
            for row in rows:
                produit = Produit(id=row['id'], nom=row['nom'], prix=row['prix'])
                produits.append(produit)
            return produits
        except sqlite3.Error as e:
            print(f"Erreur liste produits: {e}")
            return []
    
    def lister_clients(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM clients')
            rows = cursor.fetchall()
            clients = []
            for row in rows:
                client = Client(id=row['id'], nom=row['nom'], email=row['email'])
                clients.append(client)
            return clients
        except sqlite3.Error as e:
            print(f"Erreur liste clients: {e}")
            return []
    
    def rechercher_client_par_email(self, email):
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM clients WHERE email = ?', (email,))
            row = cursor.fetchone()
            if row:
                return Client(id=row['id'], nom=row['nom'], email=row['email'])
            return None
        except sqlite3.Error as e:
            print(f"Erreur recherche client: {e}")
            return None
    
    def modifier_prix_produit(self, produit_id, nouveau_prix):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                UPDATE produits SET prix = ? WHERE id = ?
            ''', (nouveau_prix, produit_id))
            self.connection.commit()
            if cursor.rowcount > 0:
                print(f"✓ Prix du produit {produit_id} modifié: {nouveau_prix}")
                return True
            else:
                print(f"✗ Produit {produit_id} non trouvé")
                return False
        except sqlite3.Error as e:
            print(f"Erreur modification prix: {e}")
            return False
    
    def __del__(self):
        if self.connection:
            self.connection.close()
class MySQLDAO(DatabaseDAO):
    def __init__(self, host="localhost", user="root", password="", database="boutique"):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.connect()
        self.creer_tables()
    
    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            print(f"✓ Connexion à MySQL établie: {self.database}")
        except mysql.connector.Error as e:
            print(f"Erreur MySQL: {e}")
            print("Veuillez créer la base de données MySQL avec:")
            print("CREATE DATABASE boutique;")
            print("USE boutique;")
    
    def creer_tables(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS produits (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nom VARCHAR(255) NOT NULL,
                    prix DECIMAL(10, 2) NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS clients (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nom VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL
                )
            ''')
            self.connection.commit()
            print("✓ Tables créées/verifiées")
        except mysql.connector.Error as e:
            print(f"Erreur création tables: {e}")
    
    def ajouter_produit(self, produit):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO produits (nom, prix) VALUES (%s, %s)
            ''', (produit.nom, produit.prix))
            self.connection.commit()
            produit.id = cursor.lastrowid
            print(f"✓ Produit ajouté: {produit}")
            return produit.id
        except mysql.connector.Error as e:
            print(f"Erreur ajout produit: {e}")
            return None
    
    def ajouter_client(self, client):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO clients (nom, email) VALUES (%s, %s)
            ''', (client.nom, client.email))
            self.connection.commit()
            client.id = cursor.lastrowid
            print(f"✓ Client ajouté: {client}")
            return client.id
        except mysql.connector.Error as e:
            print(f"Erreur ajout client: {e}")
            return None
    
    def lister_produits(self):
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute('SELECT * FROM produits')
            rows = cursor.fetchall()
            produits = []
            for row in rows:
                produit = Produit(id=row['id'], nom=row['nom'], prix=row['prix'])
                produits.append(produit)
            return produits
        except mysql.connector.Error as e:
            print(f"Erreur liste produits: {e}")
            return []
    
    def lister_clients(self):
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute('SELECT * FROM clients')
            rows = cursor.fetchall()
            clients = []
            for row in rows:
                client = Client(id=row['id'], nom=row['nom'], email=row['email'])
                clients.append(client)
            return clients
        except mysql.connector.Error as e:
            print(f"Erreur liste clients: {e}")
            return []
    
    def rechercher_client_par_email(self, email):
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute('SELECT * FROM clients WHERE email = %s', (email,))
            row = cursor.fetchone()
            if row:
                return Client(id=row['id'], nom=row['nom'], email=row['email'])
            return None
        except mysql.connector.Error as e:
            print(f"Erreur recherche client: {e}")
            return None
    
    def modifier_prix_produit(self, produit_id, nouveau_prix):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                UPDATE produits SET prix = %s WHERE id = %s
            ''', (nouveau_prix, produit_id))
            self.connection.commit()
            if cursor.rowcount > 0:
                print(f"✓ Prix du produit {produit_id} modifié: {nouveau_prix}")
                return True
            else:
                print(f"✗ Produit {produit_id} non trouvé")
                return False
        except mysql.connector.Error as e:
            print(f"Erreur modification prix: {e}")
            return False
    
    def __del__(self):
        if self.connection:
            self.connection.close()
def afficher_menu():
    print("\n" + "="*50)
    print("SYSTÈME DE GESTION DE BOUTIQUE")
    print("="*50)
    print("1. Ajouter un produit")
    print("2. Ajouter un client")
    print("3. Lister tous les produits")
    print("4. Lister tous les clients")
    print("5. Rechercher un client par email")
    print("6. Modifier le prix d'un produit")
    print("7. Changer de base de données")
    print("8. Quitter")
    print("="*50)

def choisir_base():
    print("\n" + "="*50)
    print("CHOIX DE LA BASE DE DONNÉES")
    print("="*50)
    print("1. SQLite (local)")
    print("2. MySQL (distant)")
    print("="*50)
    
    choix = input("Votre choix (1-2): ")
    if choix == "1":
        return SQLiteDAO()
    elif choix == "2":
        host = input("Host (localhost): ") or "localhost"
        user = input("User (root): ") or "root"
        password = input("Password: ")
        database = input("Database (boutique): ") or "boutique"
        return MySQLDAO(host=host, user=user, password=password, database=database)
    else:
        print("Choix invalide, utilisation de SQLite par défaut")
        return SQLiteDAO()

def main():
    print("=== MINI-PROJET: GESTION DE BOUTIQUE ===")
    dao = choisir_base()
    
    while True:
        afficher_menu()
        choix = input("\nVotre choix (1-8): ")
        
        if choix == "1":
            print("\n--- AJOUTER UN PRODUIT ---")
            nom = input("Nom du produit: ")
            try:
                prix = float(input("Prix: "))
                produit = Produit(nom=nom, prix=prix)
                dao.ajouter_produit(produit)
            except ValueError:
                print("Erreur: Prix invalide")
        
        elif choix == "2":
            print("\n--- AJOUTER UN CLIENT ---")
            nom = input("Nom du client: ")
            email = input("Email: ")
            client = Client(nom=nom, email=email)
            dao.ajouter_client(client)
        
        elif choix == "3":
            print("\n--- LISTE DES PRODUITS ---")
            produits = dao.lister_produits()
            if produits:
                for produit in produits:
                    print(f"  {produit}")
            else:
                print("Aucun produit trouvé")
        
        elif choix == "4":
            print("\n--- LISTE DES CLIENTS ---")
            clients = dao.lister_clients()
            if clients:
                for client in clients:
                    print(f"  {client}")
            else:
                print("Aucun client trouvé")
        
        elif choix == "5":
            print("\n--- RECHERCHER UN CLIENT ---")
            email = input("Email du client: ")
            client = dao.rechercher_client_par_email(email)
            if client:
                print(f"Client trouvé: {client}")
            else:
                print(f"Aucun client avec l'email: {email}")
        
        elif choix == "6":
            print("\n--- MODIFIER LE PRIX D'UN PRODUIT ---")
            try:
                produit_id = int(input("ID du produit: "))
                nouveau_prix = float(input("Nouveau prix: "))
                dao.modifier_prix_produit(produit_id, nouveau_prix)
            except ValueError:
                print("Erreur: ID ou prix invalide")
        
        elif choix == "7":
            print("\nChangement de base de données...")
            dao = choisir_base()
        
        elif choix == "8":
            print("\nAu revoir!")
            break
        
        else:
            print("\nChoix invalide. Veuillez choisir entre 1 et 8.")
        
        input("\nAppuyez sur Entrée pour continuer...")

def tests_automatiques():
    print(" TESTS AUTOMATIQUES ")
    
    print("\n Test avec SQLite ")
    sqlite_dao = SQLiteDAO("test_boutique.db")
    
    produit1 = Produit(nom="Ordinateur Portable", prix=999.99)
    produit2 = Produit(nom="Souris Sans Fil", prix=29.99)
    sqlite_dao.ajouter_produit(produit1)
    sqlite_dao.ajouter_produit(produit2)
    
    client1 = Client(nom="Alice Dupont", email="alice@email.com")
    client2 = Client(nom="Bob Martin", email="bob@email.com")
    sqlite_dao.ajouter_client(client1)
    sqlite_dao.ajouter_client(client2)
    
    print("\nListe des produits SQLite:")
    produits = sqlite_dao.lister_produits()
    for p in produits:
        print(f"  {p}")
    
    print("\nListe des clients SQLite:")
    clients = sqlite_dao.lister_clients()
    for c in clients:
        print(f"  {c}")
    
    print("\nRecherche client par email:")
    client = sqlite_dao.rechercher_client_par_email("alice@email.com")
    if client:
        print(f"  Trouvé: {client}")
    
    print("\nModification prix produit:")
    if produits:
        sqlite_dao.modifier_prix_produit(produits[0].id, 1099.99)
    
    try:
        print("\n--- Test avec MySQL ---")
        mysql_dao = MySQLDAO(database="test_boutique")
        
        produit3 = Produit(nom="Clavier Mécanique", prix=89.99)
        mysql_dao.ajouter_produit(produit3)
        
        client3 = Client(nom="Charlie Brown", email="charlie@email.com")
        mysql_dao.ajouter_client(client3)
        
        print("\nListe des produits MySQL:")
        produits_mysql = mysql_dao.lister_produits()
        for p in produits_mysql:
            print(f"  {p}")
        
    except Exception as e:
        print(f"MySQL non disponible: {e}")
        print("(Assurez-vous que MySQL est installé et configuré)")
if __name__ == "__main__":
    import sys
    import os
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        tests_automatiques()
    else:
        main()
    if os.path.exists("test_boutique.db"):
        os.remove("test_boutique.db")
        print("\nBase de test SQLite nettoyée")