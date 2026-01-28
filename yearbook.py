import csv
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def creer_page_garde(lg, ht, chemin_logo, titre):
    pg = Image.new('RGB', (lg, ht), color="#3d2683")
    
    if os.path.exists(chemin_logo):
        logo = Image.open(chemin_logo)
        logo_redim = logo.resize((int(logo.width // 1.2), int(logo.height // 1.2)))
        x_logo = (lg - logo_redim.width) // 2
        y_logo = (ht // 3) - (logo_redim.height // 2)
        pg.paste(logo_redim, (x_logo, y_logo), logo_redim)
    else:
        print("Logo non trouvé :", chemin_logo)

    dessin = ImageDraw.Draw(pg)

    font_path = os.path.join('ressources', 'arial.ttf')
    if os.path.exists(font_path):
        police = ImageFont.truetype(font_path, size=100) 
    else:
        print("Police non trouvée, police par défaut utilisée.")
        police = ImageFont.load_default()

    bbox = dessin.textbbox((0, 0), titre, font=police)
    lg_texte = bbox[2] - bbox[0]
    ht_texte = bbox[3] - bbox[1]

    x_texte = (lg - lg_texte) // 2
    y_texte = int(ht * 0.59) - ht_texte // 2

    dessin.text((x_texte, y_texte), titre, font=police, fill="white")

    return pg


def creer_page_photo_groupe(lg, ht, chemin_photo):
    pg = Image.new('RGB', (lg, ht), color="#3d2683")
    if not os.path.exists(chemin_photo):
        print(f"Erreur : Photo de classe introuvable : '{chemin_photo}'")
        return pg
    photo = Image.open(chemin_photo)
    MARGE = 800
    nouv_lg = lg - MARGE
    nouv_ht = int(nouv_lg / (photo.width / photo.height))
    
    photo_redim = photo.resize((nouv_lg, nouv_ht), Image.LANCZOS)
    x = (lg - photo_redim.width) // 2
    y = (ht - photo_redim.height) // 2
    pg.paste(photo_redim, (x, y))
    return pg


def creer_pages_etudiants(promo, lg, ht, options):
    pages = []

    avec_citations = options.get('avec_citations', False)
    orientation = options.get('orientation', 'portrait')
    
    # La grille s'adapte maintenant aux options choisies !
    if orientation == 'paysage':
        colonnes, rangees = (5, 2) if avec_citations else (5, 3)
    else: # Portrait
        colonnes, rangees = (3, 3) if avec_citations else (3, 5)
    etudiants_par_page = colonnes * rangees

    MARGE_H, MARGE_V = 320, 300
    ESPACE_H, ESPACE_V = 200, 500

    lg_dispo = lg - (2 * MARGE_H) - ((colonnes - 1) * ESPACE_H)
    taille_photo = int(lg_dispo / colonnes)

    font_path = os.path.join('ressources', 'arial.ttf')
    if os.path.exists(font_path):
        police_nom = ImageFont.truetype(font_path, size=57)
        police_citation = ImageFont.truetype(font_path, size=52)
    else:
        print("Police TTF introuvable pour pages etudiants :", font_path)
        police_nom = ImageFont.load_default()
        police_citation = ImageFont.load_default()
    page_actuelle = None
    nb_etudiants_pg = 0
    for i, etudiant in enumerate(promo):
        if i % etudiants_par_page == 0:
            if page_actuelle is not None:
                pages.append(page_actuelle)
            page_actuelle = Image.new('RGB', (lg, ht), color='#3d2683')
            dessin = ImageDraw.Draw(page_actuelle)
            nb_etudiants_pg = 0

        col = nb_etudiants_pg % colonnes
        rang = nb_etudiants_pg // colonnes
        x = MARGE_H + col * (taille_photo + ESPACE_H)
        y = MARGE_V + rang * (taille_photo + ESPACE_V)

        chemin_photo = os.path.join('data', 'images', f"{etudiant['id']}.jpeg")
        if os.path.exists(chemin_photo):
            photo = Image.open(chemin_photo)
            try:
                photo = photo.convert('RGB')
            except Exception:
                pass

            if etudiant.get('flou', False):
                photo = photo.filter(ImageFilter.BoxBlur(15))
            if options.get('noir_et_blanc', False):
                photo = photo.convert('L').convert('RGB') # Convertit en N&B

            photo_redim = photo.resize((taille_photo, taille_photo), Image.LANCZOS)

            if etudiant.get('role') == 1:
                chemin_badge = os.path.join('ressources', 'badge_delegue.png')
            elif etudiant.get('role') == 2:
                chemin_badge = os.path.join('ressources', 'badge_suppleant.png')
            else:
                chemin_badge = None

            if chemin_badge and os.path.exists(chemin_badge):
                badge = Image.open(chemin_badge)
                taille_badge = int(taille_photo / 4)
                badge = badge.resize((taille_badge, taille_badge), Image.LANCZOS)
                if getattr(badge, "mode", "") == "RGBA":
                    photo_redim.paste(badge, (taille_photo - taille_badge, taille_photo - taille_badge), badge)
                else:
                    photo_redim.paste(badge, (taille_photo - taille_badge, taille_photo - taille_badge))

            page_actuelle.paste(photo_redim, (x, y))
        else:
            dessin.rectangle([x, y, x + taille_photo, y + taille_photo], fill='lightgray')
            dessin.text((x + taille_photo/2, y + taille_photo/2), "Photo\nabsente", fill="black", anchor="mm")

        nom_complet = f"{etudiant.get('prenom','')} {etudiant.get('nom','')}"
        texte_y = y + taille_photo + 20
        dessin.text((x + taille_photo/2, texte_y), nom_complet, font=police_nom, fill="black", anchor="ma")

        chemin_citation = os.path.join('data', 'citations', f"{etudiant['id']}.txt")
        if os.path.exists(chemin_citation):
            f = open(chemin_citation, 'r', encoding='utf-8')
            citation = f.read().strip()
            f.close()
            if citation:
                lignes = textwrap.wrap(f'"{citation}"', width=22)
                citation_y = texte_y + 60
                for lgn in lignes:
                    dessin.text((x + taille_photo/2, citation_y), lgn, font=police_citation, fill="lightgray", anchor="ma")
                    citation_y += 55
                    
        nb_etudiants_pg += 1
    if page_actuelle is not None:
        pages.append(page_actuelle)
    return pages


def lire_fichier_promo(chemin_csv):
    promo = []
    if not os.path.exists(chemin_csv):
        print(f"Erreur : Le fichier {chemin_csv} n'existe pas.")
        return []
    f = open(chemin_csv, mode='r', encoding='utf-8')
    lecteur = csv.DictReader(f)
    for ligne in lecteur:
        etudiant = {
            'id': ligne['ID'],
            'prenom': ligne['Prénom'],
            'nom': ligne['Nom'],
            'role': int(ligne['Délégué']),
            'flou': ligne['Floutage'].lower() == 'true'
        }
        promo.append(etudiant)
    f.close()
    return promo


def mon_algo_flou(img):
    L, H = img.size
    img_floue = Image.new('RGB', (L, H))
    for x in range(1, L - 1):
        for y in range(1, H - 1):
            T_r, T_g, T_b = 0, 0, 0
            for i in [-1, 0, 1]:
                for j in [-1, 0, 1]:
                    r, g, b = img.getpixel((x + i, y + j))
                    T_r, T_g, T_b = T_r + r, T_g + g, T_b + b
            moy_r, moy_g, moy_b = int(T_r / 9), int(T_g / 9), int(T_b / 9)
            img_floue.putpixel((x, y), (moy_r, moy_g, moy_b))
    return img_floue


def mon_algo_resize(img, nouv_lg, nouv_ht):
    anc_lg, anc_ht = img.size
    img_reduite = Image.new('RGB', (nouv_lg, nouv_ht))
    ratio_x = anc_lg / nouv_lg
    ratio_y = anc_ht / nouv_ht
    for y2 in range(nouv_ht):
        for x2 in range(nouv_lg):
            x1 = int(x2 * ratio_x)
            y1 = int(y2 * ratio_y)
            clr = img.getpixel((x1, y1))
            img_reduite.putpixel((x2, y2), clr)
    return img_reduite


def sauvegarder_pdf(liste_pages, nom_fichier):
    if not liste_pages:
        print("Rien à sauvegarder.")
        return
    liste_pages[0].save(nom_fichier, "PDF", resolution=100.0, save_all=True, append_images=liste_pages[1:])
    print(f"Yearbook sauvegardé : {nom_fichier}")


def main():
    print("Lancement de la création du Yearbook...")
    
    options = {
        'orientation': 'paysage',  
        'avec_citations': True,    
        'noir_et_blanc': False      
    }

    if options.get('orientation') == 'paysage':
        lg, ht = (3508, 2480)
    else:
        lg, ht = (2480, 3508)

    promo = lire_fichier_promo(os.path.join('data', 'promotion.csv'))
    if not promo: return
    print(f"{len(promo)} étudiants trouvés.")

    toutes_les_pages = []

    page1 = creer_page_garde(lg, ht, os.path.join('ressources', 'logo', 'SUPINFO_LOGO_BLANC.png'), "Bachelor 1 - SUPINFO - 2025-2026")
    toutes_les_pages.append(page1)

    page2 = creer_page_photo_groupe(lg, ht, os.path.join('data', 'photoClasse.png'))
    toutes_les_pages.append(page2)
    print("Pages de garde et de classe créées.")

    pages_promo = creer_pages_etudiants(promo, lg, ht, options)
    toutes_les_pages.extend(pages_promo)
    print(f"{len(pages_promo)} pages d'étudiants créées.")

    sauvegarder_pdf(toutes_les_pages, "yearbook.pdf")

if __name__ == "__main__":
    main()
