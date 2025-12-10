import requests
import random
from rapidfuzz import fuzz
from bs4 import BeautifulSoup

# -----------------------
# phrases météo
# -----------------------
phrases_meteo = {
    "clear": [
        "il fait beau aujourd'hui",
        "on a du soleil ce matin",
        "ciel dégagé, ça fait plaisir",
        "quelle belle journée ensoleillée"
    ],
    "rain": [
        "il pleut un peu là",
        "temps bien humide aujourd'hui",
        "prévois un parapluie",
        "c'est la grisaille et la pluie"
    ],
    "clouds": [
        "c'est nuageux",
        "le ciel est assez gris",
        "pas beaucoup de soleil pour l'instant",
        "temps couvert aujourd'hui"
    ]
}

# -----------------------
# météo scraping
# -----------------------
def get_weather():
    """Scrappe la météo actuelle d'Auxerre"""
    try:
        url = "https://www.timeanddate.com/weather/france/auxerre"
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(r.text, "html.parser")
    
        qlook = soup.find("div", {"id": "qlook"})
        if qlook:
            text = qlook.get_text().lower()
            if "sun" in text or "clear" in text or "fair" in text:
                return "clear"
            elif "rain" in text or "shower" in text or "drizzle" in text:
                return "rain"
            else:
                return "clouds"
        return "clouds"
    except Exception as e:
        print(f"[Erreur météo: {e}]")
        return "clouds"


# -----------------------
# humeur avec fuzzy matching
# -----------------------
humeurs = {
    "heureux": ["content", "joyeux", "happy", "bien", "super", "génial", "top"],
    "triste": ["mal", "déprime", "chagrin", "triste", "malheureux", "pas bien", "down"],
    "stressé": ["stress", "pression", "angoisse", "anxieux", "tendu", "nerveux"],
    "fatigué": ["crevé", "épuisé", "fatigue", "las", "mort", "naze"]
}

def detect_humeur(txt):
    """Détecte l'humeur avec fuzzy matching pour tolérer les fautes"""
    txt_low = txt.lower()
    meilleur = None
    score_max = 0
    
    for humeur, mots in humeurs.items():
        for m in mots:
            s = fuzz.partial_ratio(txt_low, m)
            if s > score_max:
                score_max = s
                meilleur = humeur
    
    if score_max > 65:
        return meilleur
    return None


# -----------------------
# scraping citations (quotes.toscrape.com)
# -----------------------
def scrape_citation_humeur(humeur):
    """Scrappe une citation selon l'humeur détectée"""
    try:
        tags_humeur = {
            "heureux": ["happiness", "inspirational", "life"],
            "triste": ["life", "inspirational", "hope"],
            "stressé": ["inspirational", "life", "simpler"],
            "fatigué": ["life", "time", "inspirational"]
        }
        
        tag = random.choice(tags_humeur.get(humeur, ["inspirational"]))
        url = f"https://quotes.toscrape.com/tag/{tag}/"
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(r.text, "html.parser")
        
        quotes = soup.find_all("span", class_="text")
        if quotes:
            citation = random.choice(quotes).get_text().strip()
            citation = citation.replace('"', '').replace('"', '')
            return citation
        return "Accroche-toi, ça va aller !"
    except Exception as e:
        print(f"[Erreur scraping citation: {e}]")
        return "Garde le cap, tu vas y arriver !"


def scrape_citation_categorie(categorie):
    """Scrappe une citation selon une catégorie choisie"""
    try:
        cats = {
            "amour": "love",
            "inspiration": "inspirational",
            "inspi": "inspirational",
            "motivation": "inspirational",
            "sagesse": "wisdom",
            "vie": "life",
            "humour": "humor",
            "friendship": "friendship",
            "amitié": "friendship"
        }
        
        tag = cats.get(categorie.lower(), "inspirational")
        url = f"https://quotes.toscrape.com/tag/{tag}/"
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(r.text, "html.parser")
        
        quotes = soup.find_all("span", class_="text")
        authors = soup.find_all("small", class_="author")
        
        if quotes and authors:
            idx = random.randint(0, min(len(quotes), len(authors)) - 1)
            citation = quotes[idx].get_text().strip().replace('"', '').replace('"', '')
            auteur = authors[idx].get_text().strip()
            return f"{citation} - {auteur}"
        return "Aucune citation trouvée pour cette catégorie."
    except Exception as e:
        print(f"[Erreur scraping: {e}]")
        return "Erreur lors de la recherche de citation."


# -----------------------
# scraping livre (books.toscrape.com)
# -----------------------
def recherche_livre(query):
    """Recherche des livres et génère du HTML"""
    try:
        url = "https://books.toscrape.com/catalogue/"
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(r.text, "html.parser")
        
        livres = soup.find_all("article", class_="product_pod")
        
        resultats = []
        query_low = query.lower()
        
        for livre in livres:
            titre_tag = livre.find("h3").find("a")
            if titre_tag:
                titre = titre_tag.get("title", "")
                if fuzz.partial_ratio(query_low, titre.lower()) > 50:
                    prix_tag = livre.find("p", class_="price_color")
                    prix = prix_tag.get_text() if prix_tag else "N/A"
                    resultats.append({"titre": titre, "prix": prix})
        
        html = "<html><head><meta charset='utf-8'><style>"
        html += "body {font-family: Arial, sans-serif; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);}"
        html += "h2 {color: white; text-align: center; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);}"
        html += "ul {list-style: none; padding: 0; max-width: 800px; margin: 20px auto;}"
        html += "li {background: white; margin: 15px 0; padding: 20px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.2);}"
        html += ".titre {font-weight: bold; color: #2c3e50; font-size: 18px; margin-bottom: 8px;}"
        html += ".prix {color: #27ae60; font-size: 16px; font-weight: bold;}"
        html += ".none {text-align: center; color: white; font-size: 18px;}"
        html += "</style></head><body>"
        html += f"<h2> Résultats pour '{query}'</h2>"
        
        if resultats:
            html += "<ul>"
            for livre in resultats[:10]:
                html += f"<li><div class='titre'>{livre['titre']}</div>"
                html += f"<div class='prix'>{livre['prix']}</div></li>"
            html += "</ul>"
        else:
            html += "<p class='none'>Aucun livre trouvé pour cette recherche</p>"
        
        html += "</body></html>"
        
        with open("resultats_livres.html", "w", encoding="utf-8") as f:
            f.write(html)
        
        return "✅ Résultats sauvegardés dans 'resultats_livres.html' (ouvre-le dans ton navigateur !)"
    except Exception as e:
        print(f"[Erreur recherche livre: {e}]")
        return "❌ Erreur lors de la recherche de livres."


# -----------------------
# bonus personnalisé
# -----------------------
def bonus_actu_tech():
    """Bonus: Actualités tech du jour (personnalisable selon tes intérêts)"""
    try:
        url = "https://news.ycombinator.com/"
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(r.text, "html.parser")
        
        print("\n" + "=" * 50)
        print("🚀 ACTUALITÉS TECH DU JOUR (Hacker News)")
        print("=" * 50)
        
        titres = soup.find_all("span", class_="titleline")
        
        if titres:
            for i, titre in enumerate(titres[:7], 1):
                lien = titre.find("a")
                if lien:
                    print(f"\n{i}. {lien.get_text()}")
        else:
            print("Aucune actualité trouvée.")
        
        print("\n" + "=" * 50)
    except Exception as e:
        print(f"[Erreur bonus: {e}]")
        print("❌ Impossible de récupérer les actus du jour.")


# -----------------------
# chatbot principal
# -----------------------
def chatbot():
    
    meteo = get_weather()
    phrase = random.choice(phrases_meteo[meteo])
    
    print(f"\n🤖 Bonjour ! {phrase}, comment vas-tu ?")
    humeur_txt = input("👤 > ")
    
    humeur = detect_humeur(humeur_txt)
    
    if humeur:
        print(f"\n💭 J'ai détecté que tu es {humeur}...")
        citation = scrape_citation_humeur(humeur)
        print(f"📜 Citation pour toi : \"{citation}\"")
    else:
        print("\n💭 Je ne saisis pas trop ton humeur, mais je suis là pour toi !")
    
    continuer = True
    while continuer:
        print("MENU - Que veux-tu faire ?")
        print("1.  Avoir une citation (amour, inspiration, motivation...)")
        print("2.  Voir la météo actuelle")
        print("3.  Rechercher un livre")
        print("4.  BONUS : Actualités tech du jour")
        print("5.  Quitter")
        
        choix = input("Choix : ").strip()
        
        if choix == "1":
            cat = input("Catégorie (amour/inspiration/motivation/sagesse/vie/humour/amitié) : ").strip()
            print("\n🔍 Recherche d'une citation...")
            citation = scrape_citation_categorie(cat)
            print(f"\n📜 {citation}")
            
        elif choix == "2":
            print(f"\n  Météo actuelle : {meteo}")
            if meteo == "clear":
                print("☀️ Il fait beau !")
            elif meteo == "rain":
                print("🌧️ Il pleut !")
            else:
                print("☁️ C'est nuageux !")
                
        elif choix == "3":
            q = input("Rechercher un livre (mot-clé) : ").strip()
            print("\n🔍 Recherche en cours...")
            resultat = recherche_livre(q)
            print(f"\n{resultat}")
            
        elif choix == "4":
            bonus_actu_tech()
            
        elif choix == "5":
            continuer = False
            print("\n👋 À bientôt ! Passe une excellente journée !")
            
        else:
            print("❌ Option non reconnue, réessaie !")


if __name__ == "__main__":
    chatbot()