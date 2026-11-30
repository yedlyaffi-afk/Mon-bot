#Bot WhatsApp - Boutique Belone - Version FINALE
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# --- TES NOUVELLES INFOS - INSTANCE AUTORISÉE ---
ID_INSTANCE = "710722818248"
API_TOKEN = "1314b220073c4b51a291bb77861efbd9f57120e9dd3345ca86"
API_URL = "https://7107.api.greenapi.com"
NUMERO_WAVE = "05 05 32 65 42"

CATALOGUE = {
    "1": {"nom": "Robe Rouge", "prix": 5000},
    "2": {"nom": "Perruque Brésilienne", "prix": 15000},
    "3": {"nom": "Jus de Gingembre", "prix": 1000},
    "4": {"nom": "Huile pour Cheveux", "prix": 7500},
}

clients = {}

def envoyer_message(numero, texte):
    url = f"{API_URL}/waInstance{ID_INSTANCE}/sendMessage/{API_TOKEN}"
    data = {"chatId": f"{numero}@c.us", "message": texte}
    requests.post(url, json=data)

@app.route("/webhook", methods=["POST"])
def recevoir():
    data = request.get_json()
    try:
        message_data = data.get("messageData", {})
        if message_data.get("typeMessage") != "textMessage":
            return jsonify({"status": "ok"}), 200
        numero = data["senderData"]["chatId"].replace("@c.us", "")
        texte = message_data["textMessageData"]["textMessage"].strip().lower()
        etape = clients.get(numero, {}).get("etape", "accueil")

        if texte in ["bonjour", "salut", "hello", "bjr", "cc"] or etape == "accueil":
            clients[numero] = {"etape": "menu"}
            envoyer_message(numero, "Bonjour et bienvenue chez Boutique Belone 👗✨\n\nJe suis le robot de la boutique, 24h/24.\n\nTape *1* pour Voir le Catalogue\nTape *2* pour Passer une Commande\nTape *3* pour Parler à la patronne")
        elif texte == "1" or texte == "2":
            msg_cat = "Voici notre catalogue :\n\n"
            for cle, p in CATALOGUE.items():
                msg_cat += f"*{cle}* - {p['nom']} : {p['prix']}F\n"
            msg_cat += "\nTape le numéro du produit pour commander. Ex: 1"
            envoyer_message(numero, msg_cat)
            clients[numero]["etape"] = "choix_produit"
        elif etape == "choix_produit" and texte in CATALOGUE:
            produit = CATALOGUE[texte]
            clients[numero] = {"etape": "quartier", "produit": produit}
            envoyer_message(numero, f"Super choix ! {produit['nom']} à {produit['prix']}F ✅\n\nTu es dans quel quartier ? Ex: Yopougon, Cocody...")
        elif etape == "quartier":
            clients[numero]["quartier"] = texte
            clients[numero]["etape"] = "paiement"
            produit = clients[numero]["produit"]
            total = produit['prix'] + 1000
            envoyer_message(numero, f"Livraison à {texte} : 1000F\nTotal : *{total}F*\n\nTu paies comment ? Tape *WAVE* ou *ORANGE MONEY*\nEnvoie sur ce numéro Wave : {NUMERO_WAVE}")
        elif etape == "paiement":
            clients[numero]["etape"] = "fini"
            envoyer_message(numero, "Merci beaucoup ! 🙏 Ta commande est enregistrée.\nEnvoie la capture de ton paiement et on te livre demain à 10h.")
            print(f"NOUVELLE COMMANDE: {clients[numero]} de {numero}")
        elif texte == "3":
            envoyer_message(numero, "Pas de soucis, la patronne va te répondre bientôt. Laisse ton message, elle te répond dans quelques minutes 🙏")
            clients[numero]["etape"] = "fini"
    except Exception as e:
        print("Erreur:", e)
    return jsonify({"status": "ok"}), 200

@app.route("/", methods=["GET"])
def home():
    return "Bot Belone est en ligne !"

if __name__ == "__main__":
    app.run(port=5000)
