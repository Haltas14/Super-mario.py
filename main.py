import os
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame, sys

pygame.init()
LARGEUR, HAUTEUR = 640, 480
ecran = pygame.display.set_mode((LARGEUR, HAUTEUR), pygame.SCALED)
pygame.display.set_caption("Super Py-Bro 2D")
horloge = pygame.time.Clock()
police = pygame.font.Font(None, 32)
grande_police = pygame.font.Font(None, 56)

CIEL, BRIQUE, HERBE, OR = (92, 148, 252), (200, 76, 12), (0, 168, 0), (252, 216, 0)
ROUGE, BLEU, PEAU, MARRON = (228, 0, 88), (0, 88, 248), (252, 188, 176), (136, 20, 0)
BLANC, NOIR = (255, 255, 255), (20, 20, 20)

NIVEAUX = [
    {"sols": [(0, 400, 250, 80), (310, 400, 330, 80), (180, 310, 110, 20), (380, 250, 120, 20)],
     "pieces": [(220, 275), (420, 215), (460, 215), (520, 365)], "ennemis": [(360, 372, 320, 500)], "drapeau": (590, 320)},
    {"sols": [(0, 400, 140, 80), (200, 350, 110, 20), (370, 290, 110, 20), (520, 380, 120, 100)],
     "pieces": [(245, 315), (415, 255), (445, 255), (280, 200)], "ennemis": [(205, 322, 200, 285), (375, 262, 370, 455)], "drapeau": (595, 300)},
    {"sols": [(0, 400, 120, 80), (170, 340, 90, 20), (310, 280, 90, 20), (180, 200, 100, 20), (360, 160, 120, 20), (530, 380, 110, 100)],
     "pieces": [(205, 305), (345, 245), (220, 165), (410, 125), (440, 125)], "ennemis": [(365, 132, 360, 455), (535, 352, 530, 610)], "drapeau": (600, 300)}
]

def dessiner_perso(surf, rect, droite):
    x, y = rect.x, rect.y
    pygame.draw.rect(surf, ROUGE, (x + 4, y, 20, 6))
    pygame.draw.rect(surf, ROUGE, (x + (6 if droite else 0), y + 4, 22, 4))
    pygame.draw.rect(surf, PEAU, (x + 6, y + 8, 16, 10))
    pygame.draw.rect(surf, NOIR, (x + 16 if droite else x + 8, y + 10, 3, 4))
    pygame.draw.rect(surf, ROUGE, (x + 4, y + 18, 20, 8))
    pygame.draw.rect(surf, BLEU, (x + 6, y + 20, 16, 12))
    pygame.draw.rect(surf, MARRON, (x + 4, y + 32, 8, 4))
    pygame.draw.rect(surf, MARRON, (x + 16, y + 32, 8, 4))

def charger_niveau(idx):
    d = NIVEAUX[idx]
    return (pygame.Rect(30, 340, 28, 36), [pygame.Rect(s) for s in d["sols"]],
            [pygame.Rect(p[0], p[1], 18, 22) for p in d["pieces"]],
            [{"rect": pygame.Rect(e[0], e[1], 28, 28), "min": e[2], "max": e[3], "dir": 2} for e in d["ennemis"]],
            pygame.Rect(d["drapeau"][0], d["drapeau"][1], 12, 80))

niveau_actuel, score, vies, vel_y, au_sol, regarde_droite, etat = 0, 0, 3, 0, False, True, "JEU"
joueur, sols, pieces, ennemis, drapeau = charger_niveau(0)
doigts = {}

btn_gauche = pygame.Rect(20, 410, 80, 55)
btn_droite = pygame.Rect(115, 410, 80, 55)
btn_saut = pygame.Rect(515, 410, 105, 55)
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION):
            doigts[event.finger_id] = (int(event.x * LARGEUR), int(event.y * HAUTEUR))
            if etat != "JEU":
                niveau_actuel, score, vies, vel_y, etat = 0, 0, 3, 0, "JEU"
                joueur, sols, pieces, ennemis, drapeau = charger_niveau(0)
        elif event.type == pygame.FINGERUP:
            doigts.pop(event.finger_id, None)
        elif event.type == pygame.MOUSEBUTTONDOWN and etat != "JEU":
            niveau_actuel, score, vies, vel_y, etat = 0, 0, 3, 0, "JEU"
            joueur, sols, pieces, ennemis, drapeau = charger_niveau(0)

    if etat == "JEU":
        dx, sauter = 0, False
        touches = pygame.key.get_pressed()
        if touches[pygame.K_LEFT]: dx = -5; regarde_droite = False
        if touches[pygame.K_RIGHT]: dx = 5; regarde_droite = True
        if touches[pygame.K_SPACE] or touches[pygame.K_UP]: sauter = True

        points_actifs = list(doigts.values())
        if pygame.mouse.get_pressed()[0]:
            points_actifs.append(pygame.mouse.get_pos())

        for mx, my in points_actifs:
            if btn_gauche.collidepoint(mx, my): dx = -5; regarde_droite = False
            elif btn_droite.collidepoint(mx, my): dx = 5; regarde_droite = True
            if btn_saut.collidepoint(mx, my) or my < 380: sauter = True

        if sauter and au_sol:
            vel_y = -13; au_sol = False
        vel_y = min(12, vel_y + 0.7)

        joueur.x = max(0, min(LARGEUR - joueur.width, joueur.x + dx))
        for s in sols:
            if joueur.colliderect(s):
                if dx > 0: joueur.right = s.left
                elif dx < 0: joueur.left = s.right

        joueur.y += int(vel_y)
        au_sol = False
        for s in sols:
            if joueur.colliderect(s):
                if vel_y > 0: joueur.bottom = s.top; vel_y = 0; au_sol = True
                elif vel_y < 0: joueur.top = s.bottom; vel_y = 0

        if joueur.top > HAUTEUR:
            vies -= 1
            if vies <= 0: etat = "PERDU"
            else: joueur, sols, pieces, ennemis, drapeau = charger_niveau(niveau_actuel); vel_y = 0

        for p in pieces[:]:
            if joueur.colliderect(p): pieces.remove(p); score += 10

        for en in ennemis[:]:
            en["rect"].x += en["dir"]
            if en["rect"].x <= en["min"] or en["rect"].x >= en["max"]: en["dir"] *= -1
            if joueur.colliderect(en["rect"]):
                if vel_y > 0 and joueur.bottom <= en["rect"].centery + 10:
                    ennemis.remove(en); vel_y = -9; score += 25
                else:
                    vies -= 1
                    if vies <= 0: etat = "PERDU"
                    else: joueur, sols, pieces, ennemis, drapeau = charger_niveau(niveau_actuel); vel_y = 0
                    break

        if joueur.colliderect(drapeau):
            niveau_actuel += 1
            if niveau_actuel >= len(NIVEAUX): etat = "GAGNE"
            else: joueur, sols, pieces, ennemis, drapeau = charger_niveau(niveau_actuel); vel_y = 0

    ecran.fill(CIEL)
    if etat == "JEU":
        for s in sols:
            pygame.draw.rect(ecran, BRIQUE, s)
            pygame.draw.rect(ecran, HERBE, (s.x, s.y, s.width, 8))
        for p in pieces:
            pygame.draw.ellipse(ecran, OR, p)
            pygame.draw.ellipse(ecran, NOIR, p, 2)
        for en in ennemis:
            r = en["rect"]
            pygame.draw.ellipse(ecran, MARRON, (r.x, r.y, r.width, 20))
            pygame.draw.rect(ecran, PEAU, (r.x + 6, r.y + 18, 16, 10))
        pygame.draw.rect(ecran, BLANC, drapeau)
        pygame.draw.polygon(ecran, HERBE, [(drapeau.right, drapeau.y), (drapeau.right + 30, drapeau.y + 15), (drapeau.right, drapeau.y + 30)])
        dessiner_perso(ecran, joueur, regarde_droite)
        ecran.blit(police.render(f"Niveau {niveau_actuel+1}/3   Score: {score}   Vies: {vies}", True, BLANC), (15, 12))
        for b, label in [(btn_gauche, "<"), (btn_droite, ">"), (btn_saut, "SAUT")]:
            pygame.draw.rect(ecran, NOIR, b, border_radius=8)
            pygame.draw.rect(ecran, BLANC, b, 2, border_radius=8)
            t = police.render(label, True, BLANC)
            ecran.blit(t, (b.centerx - t.get_width() // 2, b.centery - t.get_height() // 2))
    else:
        msg = "VICTOIRE ! TU AS FINI LE JEU !" if etat == "GAGNE" else "GAME OVER"
        t1 = grande_police.render(msg, True, OR if etat == "GAGNE" else ROUGE)
        t2 = police.render(f"Score final : {score}  |  Touche l'ecran pour rejouer", True, BLANC)
        ecran.blit(t1, (LARGEUR // 2 - t1.get_width() // 2, 180))
        ecran.blit(t2, (LARGEUR // 2 - t2.get_width() // 2, 250))

    pygame.display.flip()
    horloge.tick(60)
