import time






def logo():
    CYAN = "\033[96m"
    RESET = "\033[0m"
    RED = "\033[91m"
    print(f"{CYAN}")
    print(r"  ____    _    __  __  ___  ")
    print(r" / ___|  / \  |  \/  |/ _ \ ")
    print(r" \___ \ / _ \ | |\/| | | | |")
    print(r"  ___) / ___ \| |  | | |_| |")
    print(r" |____/_/   \_\_|  |_|\___/ ")
    print(f"{RED}      BOT FARM CLASH OF CLANS{RESET}\n")



def tuto():
    CYAN = "\033[96m"
    RESET = "\033[0m"
    RED = "\033[91m"
    print(f"{RED}A LIRE POUR QUE SA MARCHE {RESET}🎯 :\n")
    print(f"Resolution: 1600/900\n")
    print(f"Dezoomer un max quand vous etes dans le village besoin que au lancement du bot {RED}OBLIGATOIRE{RESET}!\n")
    print(f"Configurer le bot: Compo, Selectionner meilleur village en choisissanr min de ressources  !\n")
    print(f"Compo: Sort, Hero, Troupes  !\n")
    print(f"Choisissez le min de ressources pour que le bot attaque le village !\n")
    print(f"Mettez votre webhook discord pour etre notifier quand il a fini !\n")
    print(f"Surtout mettez votre bare de troupe au plus bas dnas les paramettres {RED}OBLIGATOIRE{RESET} !\n")
    time.sleep(5)


def menu(gold_min, elixir_min):
    # Couleurs pour le menu
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    RESET = "\033[0m"
    BOLD = "\033[1m"

    print(f"{YELLOW}--------------------------------------{RESET}")
    print(f"{YELLOW}Min Gold 🪙 : {gold_min} | Min Elixir 🟣 : {elixir_min}{RESET}")
    print(f"\n{BOLD}{YELLOW}--- ⚙️  MENU SAMOFARMBOT ---{RESET}")
    print(f"{BOLD}1.{RESET} Changer une ressource ⚙️​")
    print(f"{BOLD}2.{RESET} Montrer les ressources 👀​")
    print(f"{BOLD}3.{RESET} Rescanner les ressources 📟​")
    print(f"{BOLD}4.{RESET} Utiliser Webhook Discord 📩​")
    print(f"{BOLD}5.{RESET} Configurer les ressources min pour l'attaque {RED}(OBLIGATOIRE){RESET}​")
    print(f"{BOLD}6.{RESET} Configurer la compo pour l'attaque {RED}(OBLIGATOIRE){RESET}​")
    print(f"{GREEN}{BOLD}7. LANCER LE BOT 🚀{RESET}")
    print(f"{RED}7. q to exit{RESET} 💨​")
    print(f"{YELLOW}--------------------------------------{RESET}")


def menu_change_ressources(gold, elixir, m_gold, m_elixir):
    while True:
        valeur = None
        print("\n--- 💰 RÉGLAGE DES SEUILS 💰 ---")
        print(f"1. Or {gold}")
        print(f"2. Elixir {elixir}")
        print(f"3. Or Max {m_gold}")
        print(f"4. Elixir Max {m_elixir}")
        print("q. Revenir au menu principal ↩️")
        choix = input("Que voulez vous changer: ")
        if choix == "1":
            name = "or"
            valeur = int(input("Entrer la nouvelle valeur Or:"))
            gold = valeur
        elif choix == "2":
            name = "elixir"
            valeur = int(input("Entrer la nouvelle valeur elixir:"))
            elixir = valeur
        elif choix == "3":
            name = "or_max"
            valeur = int(input("Entrer la nouvelle valeur Or Max:"))
            m_gold = valeur
        elif choix == "4":
            name = "elixir_max"
            valeur = int(input("Entrer la nouvelle valeur elixir Max:"))
            m_elixir = valeur
        elif choix == "q":
            return gold, elixir, m_gold, m_elixir
            break

def menu_ressources(gold, elixir, m_gold, m_elixir):
        print("\n--- 💰🟣 VOICI LES RESSOURCES ACCTUEL 🟣💰 ---\n")
        print(f"Or🪙  : {gold}/{m_gold}\n​")
        print(f"Elexir🟣​ : {elixir}/{m_elixir}​\n​")


def menu_config_ressources(gold_min, elixir_min):
    while True:
        print("\n--- 🎯 CONFIGURATION DES SEUILS MINIMUMS 🎯 ---")
        print(f"1. Min Or 🟡​ : {gold_min}")
        print(f"2. Min Elixir 🟣 : {elixir_min}")
        print("q. Revenir au menu principal ↩️")
        
        choix = input("\nChoix : ")
        
        if choix == "1":
            gold_min = int(input("Entrer la nouvelle valeur Min Or : "))
            print(f"✅ Or minimum mis à jour à {gold_min}")
            
        elif choix == "2":
            elixir_min = int(input("Entrer la nouvelle valeur Min Elixir : "))
            print(f"✅ Elixir minimum mis à jour à {elixir_min}")
            
        elif choix == "q":
            # TRÈS IMPORTANT : On renvoie les nouvelles valeurs au main
            return gold_min, elixir_min


























# def menu():
#     print("--------------------------------------")
#     print("\n--- ⚙️ MENU SAMOFARMBOT ---")
#     print("1. Changer une ressources")
#     print("2. Montrer les ressources")
#     # print("10000. Configurer Compo & Héros ⚔️ (A FAIRE)")
#     print("3. Rescanner les ressources")
#     print("4. Utiliser Webhook Discord")
#     print("5. LANCER LE BOT 🚀")
#     print("6. q to exit")