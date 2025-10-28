from playwright.sync_api import sync_playwright
import pandas as pd
import os


# ======================================================
# 📁 Sauvegarde des résultats
# ======================================================
def save_to_csv(input_data: dict):
    df = pd.DataFrame(input_data, index=[0])
    if os.path.exists("outputs_null.csv"):
        df.to_csv("outputs_null.csv", index=False, mode="a", header=False)
    else:
        df.to_csv("outputs_null.csv", index=False)
    print(f"💾 Sauvegardé : {input_data}")


# ======================================================
# 💾 Sauvegarde / lecture de la progression
# ======================================================
def save_index(index_number: int) -> None:
    with open("progress.txt", "w") as f:
        f.write(f"{index_number}")


def get_index() -> int:
    try:
        with open("progress.txt", "r") as f:
            return int(f.read())
    except Exception:
        return 0


# ======================================================
# 🚀 Fonction principale
# ======================================================
def load_page():
    print("🟢 Démarrage du scraper (adresse uniquement, XXXVIDEXXX si non trouvée)")

    # Lire les adresses depuis le CSV
    df = pd.read_csv("input_null.csv")
    data = df["original_address"].tolist()
    total = len(data)
    print(f"📂 Fichier chargé : {total} adresses détectées")

    # Reprendre la progression
    current_idx = get_index()
    print(f"↩️ Reprise à l'index {current_idx}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=300)
        page = browser.new_page()

        print("🌍 Ouverture de Google Maps...")
        page.goto("https://www.google.com/maps", timeout=60000)
        print(f"✅ Google Maps ouvert : {page.title()}")

        error_count = 0

        for idx, address in enumerate(data[current_idx:], start=current_idx):
            print("\n" + "=" * 60)
            print(f"📍 [{idx + 1}/{total}] Recherche de : {address}")
            print("=" * 60)

            try:
                # Attendre que le champ soit visible avant de le remplir
                search_input = page.locator('input[id="searchboxinput"]').first
                page.wait_for_selector(
                    'input[id="searchboxinput"]', state="visible", timeout=15000
                )

                # Nettoyer et remplir
                search_input.fill("")
                page.wait_for_timeout(300)
                search_input.fill(address)
                page.wait_for_timeout(500)

                # Clic sur le bouton de recherche
                page.locator('button[id="searchbox-searchbutton"]').click()

            except Exception as e:
                print(f"⚠️ Erreur pendant la recherche : {e}")
                error_count += 1
                if error_count >= 3:
                    print(
                        "🔄 Trop d’erreurs consécutives → rechargement de Google Maps..."
                    )
                    try:
                        page.goto("https://www.google.com/maps", timeout=60000)
                        error_count = 0
                    except Exception as reload_error:
                        print(f"❌ Erreur pendant le rechargement : {reload_error}")
                        browser.close()
                        browser = p.chromium.launch(headless=False, slow_mo=300)
                        page = browser.new_page()
                        page.goto("https://www.google.com/maps", timeout=60000)
                        error_count = 0
                continue

            error_count = 0
            page.wait_for_timeout(5000)

            # Vérifier si une liste de résultats apparaît
            first_result = page.locator("a.hfpxzc").first
            try:
                if first_result.is_visible(timeout=5000):
                    print("📋 Liste détectée → clic sur le premier résultat.")
                    first_result.click()
                    page.wait_for_timeout(5000)
            except Exception:
                pass

            # Recherche de l’adresse complète
            possible_address_selectors = [
                'div[data-tooltip="Copier l\'adresse"]',
                "span.DkEaL",
                'button[data-item-id="address"]',
                'div[aria-label^="Adresse:"]',
                'div[aria-label^="Address:"]',
            ]

            full_address = None
            for selector in possible_address_selectors:
                node = page.locator(selector).first
                try:
                    if node.is_visible(timeout=2000):
                        full_address = node.text_content().strip()
                        print(f"✅ Adresse trouvée via {selector}: {full_address}")
                        break
                except Exception:
                    continue

            # Gérer les valeurs manquantes
            if not full_address:
                full_address = "XXXVIDEXXX"
                print("⚠️ Adresse non trouvée → marqué comme XXXVIDEXXX")

            # Sauvegarde
            save_to_csv(
                {
                    "original_address": address,
                    "scraped_address": full_address,
                }
            )

            save_index(idx + 1)
            page.wait_for_timeout(2500)

        print("\n🎉 Scraping terminé avec succès !")
        browser.close()


# ======================================================
# ▶️ Lancement
# ======================================================
if __name__ == "__main__":
    load_page()
