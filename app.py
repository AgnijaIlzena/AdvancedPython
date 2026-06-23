import mysql.connector
from logger_config import get_logger
import sentry_sdk

logger = get_logger(__name__)

def get_connection():
    # On crée une fonction réutilisable qui ouvre une connexion à MySQL.
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="ynov-db",
        port=3306
    )

sentry_sdk.init(
    dsn="https://efdf6968d36b81646e0e9c3222df0c13@o4511615131385856.ingest.de.sentry.io/4511615222808656",
    # Add data like request headers and IP for users,
    # see https://docs.sentry.io/platforms/python/data-management/data-collected/ for more info
    send_default_pii=True,
)

SEUIL_STOCK_FAIBLE = 10


def list_products():
    connexion = get_connection()
    curseur = connexion.cursor(dictionary=True)
    curseur.execute("SELECT id, nom, prix, stock FROM produits")
    products = curseur.fetchall()
    curseur.close()
    connexion.close()
    logger.info("Récupération de la liste des produits (%d produits)", len(products))
    for product in products:
        if product["stock"] < SEUIL_STOCK_FAIBLE:
            logger.warning("Stock faible détecté pour le produit '%s' (stock : %d)", product["nom"], product["stock"])
    return products


def get_product_by_id(product_id):
    logger.debug("Début de la recherche du produit avec id=%s", product_id)
    connexion = get_connection()
    curseur = connexion.cursor(dictionary=True)
    curseur.execute("SELECT id, nom, prix, stock FROM produits WHERE id = %s", (product_id,))
    product = curseur.fetchone()
    curseur.close()
    connexion.close()
    if product:
        logger.info("Produit trouvé : %s", product)
        return product
    logger.error(
        "Produit introuvable : aucun produit avec l'identifiant %s n'existe dans la base de données. "
        "Vérifiez que l'identifiant est correct et que le produit n'a pas été supprimé.",
        product_id,
    )
    return None

def create_product(nom, prix, stock):
    connexion = get_connection()
    curseur = connexion.cursor()
    sql = "INSERT INTO produits (nom, prix, stock) VALUES (%s, %s, %s)"
    curseur.execute(sql, (nom, prix, stock))
    connexion.commit()
    curseur.close()
    connexion.close()

def read_products():
    connexion = get_connection()
    curseur = connexion.cursor()
    curseur.execute("SELECT id, nom, prix, stock FROM produits")
    produits = curseur.fetchall()
    curseur.close()
    connexion.close()
    return produits

def update_product(product_id, prix, stock):
    connexion = get_connection()
    curseur = connexion.cursor()
    sql = "UPDATE produits SET prix = %s, stock = %s WHERE id = %s"
    curseur.execute(sql, (prix, stock, product_id))
    connexion.commit()
    curseur.close()
    connexion.close()

def delete_product(product_id):
    connexion = get_connection()
    curseur = connexion.cursor()
    sql = "DELETE FROM produits WHERE id = %s"
    curseur.execute(sql, (product_id,))
    connexion.commit()
    curseur.close()
    connexion.close()

if __name__ == "__main__":
    logger.info("Démarrage de l'application")

    create_product("Souris", 19.99, 25)
    create_product("Clavier", 49.99, 15)
    create_product("Écran", 299.99, 8)

    logger.info("Consultation de la liste des produits")
    products = list_products()

    first_id = products[0]["id"]
    get_product_by_id(first_id)

    get_product_by_id(9999)