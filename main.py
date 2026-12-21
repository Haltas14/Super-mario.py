from kivy.app import App
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, Ellipse, Triangle
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.label import Label

LARGEUR, HAUTEUR = 640, 480

NIVEAUX = [
    {"sols": [(0, 0, 250, 80), (310, 0, 330, 80), (180, 150, 110, 20), (380, 210, 120, 20)],
     "pieces": [(220, 185), (420, 245), (460, 245), (520, 95)], "ennemis": [(360, 80, 320, 500)], "drapeau": (590, 80)},
    {"sols": [(0, 0, 140, 80), (200, 110, 110, 20), (370, 170, 110, 20), (520, 0, 120, 100)],
     "pieces": [(245, 145), (415, 205), (445, 205), (280, 260)], "ennemis": [(205, 130, 200, 285), (375, 190, 370, 455)], "drapeau": (595, 100)},
    {"sols": [(0, 0, 120, 80), (170, 120, 90, 20), (310, 180, 90, 20), (180, 260, 100, 20), (360, 300, 120, 20), (530, 0, 110, 100)],
     "pieces": [(205, 155), (345, 215), (220, 295), (410, 335), (440, 335)], "ennemis": [(365, 320, 360, 455), (535, 100, 530, 610)], "drapeau": (600, 100)}
]

class JeuPyBro(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.niveau_actuel = 0
        self.score = 0
        self.vies = 3
        self.vel_y = 0
        self.au_sol = False
        self.droite = True
        self.etat = "JEU"
        self.doigts = {}
        
        self.btn_g = (20, 15, 80, 55)
        self.btn_d = (115, 15, 80, 55)
        self.btn_s = (515, 15, 105, 55)
        
        self.info_label = Label(text="", font_size='18sp', bold=True, pos=(10, 430), size=(400, 40), halign='left')
        self.msg_label = Label(text="", font_size='24sp', bold=True, pos=(120, 200), size=(400, 100), halign='center')
        self.add_widget(self.info_label)
        self.add_widget(self.msg_label)
        
        self.charger_niveau(0)
        Clock.schedule_interval(self.update, 1.0 / 60.0)

    def charger_niveau(self, idx):
        d = NIVEAUX[idx]
        self.joueur = [30, 100, 28, 36]
        self.sols = [list(s) for s in d["sols"]]
        self.pieces = [[p[0], p[1], 18, 22] for p in d["pieces"]]
        self.ennemis = [{"r": [e[0], e[1], 28, 28], "min": e[2], "max": e[3], "dir": 2} for e in d["ennemis"]]
        self.drapeau = [d["drapeau"][0], d["drapeau"][1], 12, 80]

    def collide(self, r1, r2):
        return (r1[0] < r2[0] + r2[2] and r1[0] + r1[2] > r2[0] and
                r1[1] < r2[1] + r2[3] and r1[1] + r1[3] > r2[1])

    def to_virt(self, touch):
        return (touch.x * LARGEUR / max(1, Window.width), touch.y * HAUTEUR / max(1, Window.height))

    def on_touch_down(self, touch):
        self.doigts[touch.uid] = self.to_virt(touch)
        if self.etat != "JEU":
            self.niveau_actuel, self.score, self.vies, self.vel_y, self.etat = 0, 0, 3, 0, "JEU"
            self.charger_niveau(0)

    def on_touch_move(self, touch):
        if touch.uid in self.doigts:
            self.doigts[touch.uid] = self.to_virt(touch)

    def on_touch_up(self, touch):
        self.doigts.pop(touch.uid, None)
    def in_btn(self, pt, b):
        return b[0] <= pt[0] <= b[0] + b[2] and b[1] <= pt[1] <= b[1] + b[3]

    def update(self, dt):
        if self.etat == "JEU":
            dx, sauter = 0, False
            for mx, my in self.doigts.values():
                if self.in_btn((mx, my), self.btn_g): dx = -5; self.droite = False
                elif self.in_btn((mx, my), self.btn_d): dx = 5; self.droite = True
                if self.in_btn((mx, my), self.btn_s) or my > 100: sauter = True

            if sauter and self.au_sol:
                self.vel_y = 13; self.au_sol = False
            self.vel_y = max(-12, self.vel_y - 0.7)

            self.joueur[0] = max(0, min(LARGEUR - self.joueur[2], self.joueur[0] + dx))
            for s in self.sols:
                if self.collide(self.joueur, s):
                    if dx > 0: self.joueur[0] = s[0] - self.joueur[2]
                    elif dx < 0: self.joueur[0] = s[0] + s[2]

            self.joueur[1] += self.vel_y
            self.au_sol = False
            for s in self.sols:
                if self.collide(self.joueur, s):
                    if self.vel_y < 0: self.joueur[1] = s[1] + s[3]; self.vel_y = 0; self.au_sol = True
                    elif self.vel_y > 0: self.joueur[1] = s[1] - self.joueur[3]; self.vel_y = 0

            if self.joueur[1] + self.joueur[3] < 0:
                self.vies -= 1
                if self.vies <= 0: self.etat = "PERDU"
                else: self.charger_niveau(self.niveau_actuel); self.vel_y = 0

            for p in self.pieces[:]:
                if self.collide(self.joueur, p): self.pieces.remove(p); self.score += 10

            for en in self.ennemis[:]:
                en["r"][0] += en["dir"]
                if en["r"][0] <= en["min"] or en["r"][0] >= en["max"]: en["dir"] *= -1
                if self.collide(self.joueur, en["r"]):
                    if self.vel_y < 0 and self.joueur[1] >= en["r"][1] + en["r"][3] - 12:
                        self.ennemis.remove(en); self.vel_y = 9; self.score += 25
                    else:
                        self.vies -= 1
                        if self.vies <= 0: self.etat = "PERDU"
                        else: self.charger_niveau(self.niveau_actuel); self.vel_y = 0
                        break

            if self.collide(self.joueur, self.drapeau):
                self.niveau_actuel += 1
                if self.niveau_actuel >= len(NIVEAUX): self.etat = "GAGNE"
                else: self.charger_niveau(self.niveau_actuel); self.vel_y = 0

        self.dessiner()

    def dessiner(self):
        sx = Window.width / LARGEUR
        sy = Window.height / HAUTEUR
        self.canvas.before.clear()
        with self.canvas.before:
            Color(0.36, 0.58, 0.99)
            Rectangle(pos=(0, 0), size=(Window.width, Window.height))
            
            if self.etat == "JEU":
                self.msg_label.text = ""
                self.info_label.text = f"Niveau {self.niveau_actuel+1}/3  |  Score: {self.score}  |  Vies: {self.vies}"
                self.info_label.pos = (15 * sx, (HAUTEUR - 45) * sy)
                
                for s in self.sols:
                    Color(0.78, 0.30, 0.05)
                    Rectangle(pos=(s[0]*sx, s[1]*sy), size=(s[2]*sx, s[3]*sy))
                    Color(0, 0.66, 0)
                    Rectangle(pos=(s[0]*sx, (s[1]+s[3]-8)*sy), size=(s[2]*sx, 8*sy))
                
                for p in self.pieces:
                    Color(0.99, 0.85, 0)
                    Ellipse(pos=(p[0]*sx, p[1]*sy), size=(p[2]*sx, p[3]*sy))
                
                for en in self.ennemis:
                    r = en["r"]
                    Color(0.53, 0.08, 0)
                    Ellipse(pos=(r[0]*sx, (r[1]+8)*sy), size=(r[2]*sx, 20*sy))
                    Color(0.99, 0.74, 0.69)
                    Rectangle(pos=((r[0]+6)*sx, r[1]*sy), size=(16*sx, 10*sy))
                
                Color(1, 1, 1)
                Rectangle(pos=(self.drapeau[0]*sx, self.drapeau[1]*sy), size=(self.drapeau[2]*sx, self.drapeau[3]*sy))
                Color(0, 0.66, 0)
                dx, dy = (self.drapeau[0]+self.drapeau[2])*sx, (self.drapeau[1]+self.drapeau[3])*sy
                Triangle(points=[dx, dy, dx + 30*sx, dy - 15*sy, dx, dy - 30*sy])
                
                jx, jy = self.joueur[0], self.joueur[1]
                Color(0.89, 0, 0.35)
                Rectangle(pos=((jx+4)*sx, (jy+30)*sy), size=(20*sx, 6*sy))
                Rectangle(pos=((jx+(6 if self.droite else 0))*sx, (jy+28)*sy), size=(22*sx, 4*sy))
                Color(0.99, 0.74, 0.69)
                Rectangle(pos=((jx+6)*sx, (jy+18)*sy), size=(16*sx, 10*sy))
                Color(0.89, 0, 0.35)
                Rectangle(pos=((jx+4)*sx, (jy+10)*sy), size=(20*sx, 8*sy))
                Color(0, 0.35, 0.97)
                Rectangle(pos=((jx+6)*sx, (jy+4)*sy), size=(16*sx, 12*sy))
                Color(0.53, 0.08, 0)
                Rectangle(pos=((jx+4)*sx, jy*sy), size=(8*sx, 4*sy))
                Rectangle(pos=((jx+16)*sx, jy*sy), size=(8*sx, 4*sy))
                
                for b in [self.btn_g, self.btn_d, self.btn_s]:
                    Color(0.08, 0.08, 0.08, 0.8)
                    Rectangle(pos=(b[0]*sx, b[1]*sy), size=(b[2]*sx, b[3]*sy))
            else:
                self.info_label.text = ""
                txt = "VICTOIRE ! TU AS FINI LE JEU !" if self.etat == "GAGNE" else "GAME OVER"
                self.msg_label.text = f"{txt}\nScore final : {self.score}\nTouche l'ecran pour rejouer"
                self.msg_label.pos = (Window.width/2 - 200, Window.height/2 - 50)

class SuperPyBroApp(App):
    def build(self):
        return JeuPyBro()

if __name__ == '__main__':
    SuperPyBroApp().run()
