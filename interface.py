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
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    RESET = "\033[0m"
    BOLD = "\033[1m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    ORANGE = "\033[33m"
    PURPLE = "\033[95m"
    print(f"{ORANGE}A LIRE POUR QUE SA MARCHE {RESET}🎯 :\n")
    print(f"Resolution: 1600/900\n")
    print(f"Dezoomer un max quand vous etes dans le village besoin que au lancement du bot {RED}OBLIGATOIRE{RESET}!\n")
    print(f"Configurer le bot: Compo, Selectionner meilleur village en choisissanr min de ressources  !\n")
    print(f"Compo: Sort, Hero, Troupes  !\n")
    print(f"Choisissez le min de ressources pour que le bot attaque le village !\n")
    print(f"Mettez votre webhook discord pour etre notifier quand il a fini !\n")
    print(f"Surtout mettez votre bare de troupe au plus bas dnas les paramettres {RED}OBLIGATOIRE{RESET} !\n")
    time.sleep(5)


def menu(gold_min, elixir_min, gold_str, maxgold_str, elixir_str, maxelixir_str, gold, m_gold, elixir, m_elixir):
    # Couleurs pour le menu
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    RESET = "\033[0m"
    BOLD = "\033[1m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    ORANGE = "\033[33m"
    PURPLE = "\033[95m"
    print(f"{YELLOW}--------------------------------------{RESET}")
    print(f"{YELLOW}Or 🪙   : {gold_str} / {maxgold_str}{RESET}" + (f" {RED}❗PLEINE❗{RESET}" if gold >= (m_gold*0.98) else ""))
    print(f"{PURPLE}Elixir 🟣 : {elixir_str} / {maxelixir_str}{RESET}" + (f" {RED}❗PLEINE❗{RESET}" if elixir >= (m_elixir*0.98) else ""))
    print(f"{YELLOW}--------------------------------------{RESET}\n")

    print(f"{YELLOW}--------------------------------------{RESET}")
    print(f"{YELLOW}Min Gold 🪙 : {gold_min} | Min Elixir 🟣 : {elixir_min}{RESET}\n")
    print(f"\n{BOLD}{YELLOW}--- ⚙️  MENU SAMOFARMBOT ---{RESET}\n")
    print(f"{BOLD}1.{RESET} Changer une ressource ⚙️\n​")
    print(f"{BOLD}2.{RESET} Montrer les ressources 👀\n​")
    print(f"{BOLD}3.{RESET} Rescanner les ressources 📟\n​")
    print(f"{BOLD}4.{RESET} Utiliser Webhook Discord 📩\n​")
    print(f"{BOLD}5.{RESET} Configurer les ressources min pour l'attaque {MAGENTA}(RECOMANDER){RESET}\n​")
    print(f"{BOLD}6.{RESET} Configurer la compo pour l'attaque {RED}(OBLIGATOIRE){RESET}\n​")
    print(f"{GREEN}{BOLD}7. LANCER LE BOT 🚀{RESET}\n")
    print(f"{RED}8. q to exit{RESET} 💨\n​")
    print(f"{YELLOW}--------------------------------------{RESET}")


def menu_compo():
    quitter = False
    # On initialise avec des valeurs par défaut cohérentes
    slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin = 1, 200, 1, 0, False, True, 0, False
    
    while True:
        YELLOW, GREEN, RED, RESET = "\033[93m", "\033[92m", "\033[91m", "\033[0m"
        
        print(f"\n{YELLOW}--- 💀 Compo 💀 ---{RESET}")
        print(f"1. Slot de troupes : {slot}")
        print(f"2. Capacité max des camps : {max_camp}")
        print(f"3. Type de troupe : {troupe}")
        print(f"4. Nombre de Héros : {hero}")
        print(f"5. Sort de foudre : {'oui' if sort else 'non'}")
        print(f"6. Engin de siege: {'oui' if engin else 'non'}")
        print(f"{GREEN}k. Valider et Former la compo{RESET} 💨")
        print(f"{RED}q.Quitter sans former{RESET} 💨")
        
        choix = input("\nChoisissez une option : ")

        if choix == "1":
            try:
                s = int(input("Mettez le nombre de slot (1 ou 2) : "))
                if s in [1, 2]:
                    slot = s
                    print(f"✅ OK : {slot} slot(s)")
                else:
                    print(f"{RED}Erreur : 1 ou 2 uniquement.{RESET}")
            except ValueError: print(f"{RED}Entre un chiffre !{RESET}")

        elif choix == "2":
            try:
                max_camp = int(input("Capacité max de vos camps : "))
                print("✅ OK gros")
            except ValueError: print(f"{RED}Entre un chiffre !{RESET}")

        elif choix == "3":
            print(f"1:{YELLOW}Barbare{RESET} |2:{YELLOW}Edrag{RESET} | 3:Barbare+Archer | 4:{YELLOW}Valkyrie{RESET} | 5:Gobelin | 6:SuperGob | 7:Dragon")
            try:
                t = int(input("Choix (1-7) : "))
                if 1 <= t <= 7:
                    if t == 3:
                        slot = 2
                    troupe = t
                    print(f"✅ Troupe {troupe} mise à jour")
                else: print(f"{RED}Entre 1 et 7.{RESET}")
            except ValueError: print(f"{RED}Entre un chiffre !{RESET}")

        elif choix == "4":
            try:
                h = int(input("Nombre de héros (0-4) : "))
                hero = h
                print(f"✅ {hero} héros enregistrés")
            except ValueError: print(f"{RED}Entre un chiffre !{RESET}")

        elif choix == "5":
            rep = input("Utiliser les sorts de foudre ? (o/n) : ").lower()
            sort = True 
            if rep == "o":
                max_sort = int(input("Nombre de sort de foudre : "))
                print(f"✅ {max_sort} Sorts")
            else:
                sort = False
            print(f"✅ Sorts : {'Activés' if sort else 'Désactivés'}")


        elif choix == "6":
            rep = input("Utiliser un engin de siege ? (o/n) : ").lower()
             
            if rep == "o":
                engin = True
            else:
                engin = False
            print(f"✅ Engin : {'Activés' if sort else 'Désactivés'}")

        elif choix == "q":
            print("Je forme pas")
            cree_compo = False
            # On utilise return au lieu de break pour envoyer les données direct
            return slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin

        elif choix == "k":
            print("Validation de la compo...")
            cree_compo = True
            return slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin

    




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
            time.sleep(1)
            
        elif choix == "2":
            elixir_min = int(input("Entrer la nouvelle valeur Min Elixir : "))
            print(f"✅ Elixir minimum mis à jour à {elixir_min}")
            time.sleep(1)
            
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