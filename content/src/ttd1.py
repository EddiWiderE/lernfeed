"""Karten für Technische Thermodynamik I (Prof. Stephan, TU Darmstadt, WiSe 2026/27).

Quelle: Zusammenfassung V1–V13 und die nachgerechneten Übungen (VÜ, GÜ, vorlesungsbegleitende Aufgaben).
Alle Zahlenwerte werden hier berechnet und per near() gegen die Ergebnisse der Musterlösungen geprüft.
Aufruf: python3 content/src/build.py  (schreibt content/ttd-1/*.json)
"""
import math

g = 9.81


def near(a, b, rel=0.004):
    assert abs(a - b) <= rel * abs(b) + 1e-12, (a, b)
    return a


CHAPTERS = [
    {"id": "k1", "title": "Grundbegriffe und Temperatur", "lectures": "V1–V2 · Kap. 1–2", "order": 1},
    {"id": "k3", "title": "Erster Hauptsatz", "lectures": "V3–V5 · Kap. 3", "order": 2, "sims": ["arbeit", "fuellen"]},
    {"id": "k4", "title": "Ideales Gas und Zustandsänderungen", "lectures": "V6–V7 · Kap. 4", "order": 3, "sims": ["zustand", "kreisprozess"]},
    {"id": "k5", "title": "Zweiter Hauptsatz und Entropie", "lectures": "V8–V11 · Kap. 5", "order": 4, "sims": ["ausgleich", "wkm", "turbine"]},
    {"id": "k6", "title": "Exergie und Anergie", "lectures": "V11–V13 · Kap. 6", "order": 5, "sims": ["exergie"]},
    {"id": "k7", "title": "Phasenwechsel und Nassdampf", "lectures": "V13 · Kap. 7.1", "order": 6, "sims": ["nassdampf"]},
]

LABS = [
    {"id": "zustand", "name": "Zustandsänderungen", "ref": "V7 · Kap. 4.3"},
    {"id": "arbeit", "name": "Arbeit im p,V-Diagramm", "ref": "V3 · V5"},
    {"id": "fuellen", "name": "Drossel & Behälter", "ref": "V5 · Kap. 3.7"},
    {"id": "ausgleich", "name": "Temperaturausgleich", "ref": "V9 · Kap. 5.5.1"},
    {"id": "wkm", "name": "Wärmekraftmaschine", "ref": "V9 · V13"},
    {"id": "turbine", "name": "Turbine & Verdichter", "ref": "V11 · Kap. 5.9.2"},
    {"id": "exergie", "name": "Exergie", "ref": "V12 · Kap. 6.2–6.4"},
    {"id": "nassdampf", "name": "Nassdampf", "ref": "V13 · Kap. 7.1"},
    {"id": "kreisprozess", "name": "Kreisprozesse", "ref": "Kap. 4.3 · Übungen"},
]

COURSE = {
    "id": "ttd-1",
    "title": "Technische Thermodynamik I",
    "short": "TTD I",
    "exam": "2027-03-19T09:00:00+01:00",
    "color": "#ff7a45",
    "labFile": "labor/ttd-labor.html",
}

CARDS = {c["id"]: [] for c in CHAPTERS}
_ch = None


def chapter(cid):
    global _ch
    _ch = cid


def _add(card):
    card["chapter"] = _ch
    card["id"] = f"ttd1-{_ch}-{card['id']}"
    CARDS[_ch].append({k: v for k, v in card.items() if v is not None})


def E(id, title, body, img=None, ref=None):
    _add({"id": id, "type": "explain", "title": title, "prompt": body, "img": img, "ref": ref})


def F(id, q, a, explain=None, ref=None):
    _add({"id": id, "type": "flash", "prompt": q, "answer": a, "explain": explain, "ref": ref})


def MC(id, q, opts, correct, explain=None, ref=None, typ="mc", img=None):
    assert 0 <= correct < len(opts)
    _add({"id": id, "type": typ, "prompt": q, "options": opts, "correct": correct, "explain": explain, "ref": ref, "img": img})


def FO(id, q, opts, correct, explain=None, ref=None):
    MC(id, q, opts, correct, explain, ref, typ="formula")


def DG(id, q, img, opts, correct, explain=None, ref=None):
    MC(id, q, opts, correct, explain, ref, typ="diagram", img=img)


def SIM(id, mode, q, opts, correct, explain=None, ref=None):
    assert mode in {l["id"] for l in LABS}, mode
    assert 0 <= correct < len(opts)
    _add({"id": id, "type": "sim", "sim": {"mode": mode}, "prompt": q, "options": opts, "correct": correct, "explain": explain, "ref": ref})


def N(id, given, q, value, unit, explain, hint=None, tol=0.01, ref=None):
    _add({"id": id, "type": "numeric", "given": given, "prompt": q, "value": round(value, 6), "unit": unit, "tol": tol,
          "explain": explain, "hint": hint, "ref": ref})


def de(x, n=1):
    """Zahl im deutschen Format für den Einsatz in $...$ (Komma als {,}, damit TeX keinen Abstand setzt)."""
    s = f"{x:,.{n}f}".replace(",", "X").replace(".", "{,}").replace("X", ".")
    return s


# =====================================================================================
chapter("k1")
E("system", "System, Zustand, Prozess",
  "Immer zuerst die **Systemgrenze** festlegen: Sie trennt das betrachtete System von der Umgebung.\n"
  "- **Zustand**: beschrieben durch Zustandsgrößen wie $p$, $T$, $v$. Sie hängen nur vom Zustand ab, nicht vom Weg.\n"
  "- **Prozess**: Übergang von einem Zustand in einen anderen durch Austausch von Wärme und Arbeit. Wärme und Arbeit sind **Prozessgrößen**.",
  img="figs/f_system.png", ref="V1 · Kap. 1.2")
F("zustandsgroesse", "Woran erkennt man mathematisch, dass eine Größe eine **Zustandsgröße** ist?",
  "Ihr Ringintegral verschwindet: $\\oint \\mathrm{d}z = 0$ (wegunabhängig). Gleichbedeutend: Die gemischten zweiten Ableitungen sind gleich (Satz von Schwarz).",
  ref="V2 · Kap. 1.3")
MC("prozessgroesse", "Welche Größe ist eine **Prozessgröße**?",
   ["Temperatur $T$", "Wärme $Q$", "Enthalpie $H$", "Entropie $S$"], 1,
   "Wärme und Arbeit beschreiben den Prozess und hängen vom Weg ab. $T$, $H$ und $S$ sind Zustandsgrößen.", ref="V1")
MC("offen", "Eine Turbine im Betrieb: Massenstrom tritt ein und aus, Leistung wird abgegeben. Welches System liegt vor?",
   ["geschlossen", "offen", "abgeschlossen", "arbeitsdicht"], 1,
   "Masse überquert die Systemgrenze, also **offen** (meist zusätzlich stationär).", ref="V2 · Kap. 1.2")
MC("abgeschlossen", "Was bedeutet **abgeschlossenes** System?",
   ["nur masseundurchlässig", "nur wärmeundurchlässig", "geschlossen + adiabat + arbeitsdicht", "stationär durchströmt"], 2,
   "Abgeschlossen: kein Austausch von Masse, Wärme und Arbeit, z. B. zwei Gase in einem isolierten Behälter.", ref="V2")
MC("adiabat", "Ein gut isolierter Warmwasserspeicher wird näherungsweise als … beschrieben.",
   ["adiabat", "arbeitsdicht", "offen", "isotherm"], 0,
   "Adiabat = wärmeundurchlässig. Isotherm wäre eine Zustandsänderung, keine Systemart.", ref="V2")
MC("intensiv", "Welche Größe ist **intensiv** (ändert sich beim Teilen des Systems nicht)?",
   ["Volumen $V$", "Masse $M$", "Druck $p$", "innere Energie $U$"], 2,
   "Intensiv: $p$, $T$. Extensiv: $V$, $M$, $U$, $H$, $S$. Spezifische Größen ($v$, $u$, $h$, $s$) sind extensive Größen je Masse.", ref="V2")
F("gleichgewicht", "Was gehört zum **thermodynamischen Gleichgewicht**?",
  "Mechanisches Gleichgewicht (gleicher Druck) **und** thermisches Gleichgewicht (gleiche Temperatur). Nach Isolieren und Lösen der Hemmungen ändert sich keine Zustandsgröße mehr.",
  ref="V2 · Kap. 2")
F("nullter", "Was sagt der **nullte Hauptsatz**?",
  "Sind zwei Systeme mit einem dritten im thermischen Gleichgewicht, so sind sie es auch untereinander. Darauf beruht jede Temperaturmessung.",
  ref="V2 · Kap. 2")
E("temperatur", "Temperaturskalen",
  "Kelvin ist die absolute Skala: $T/\\mathrm{K} = t/{}^\\circ\\mathrm{C} + 273{,}15$.\n"
  "Fixpunkt ist der Tripelpunkt von Wasser mit $273{,}16\\,\\mathrm{K}$ ($0{,}01\\,{}^\\circ\\mathrm{C}$). Fahrenheit: $t_F/{}^\\circ\\mathrm{F} = \\tfrac{9}{5}\\,t/{}^\\circ\\mathrm{C} + 32$.",
  img="figs/f_temp.png", ref="V2 · Kap. 2")
N("kelvin", None, "Rechne $t = 25\\,{}^\\circ\\mathrm{C}$ in Kelvin um.", 25 + 273.15, "K",
  "$T = 25 + 273{,}15 = 298{,}15\\,\\mathrm{K}$", tol=0.0005, ref="V2")
N("fahrenheit", None, "Wie viel Grad Celsius sind $100\\,{}^\\circ\\mathrm{F}$?", (100 - 32) * 5 / 9, "{}^\\circ C",
  "$t = \\tfrac{5}{9}\\,(100 - 32) = 37{,}8\\,{}^\\circ\\mathrm{C}$", hint="Formel nach $t$ umstellen: $t = \\tfrac{5}{9}(t_F - 32)$.", ref="V2")
MC("nullpunkt", "Woraus folgt der absolute Nullpunkt $-273{,}15\\,{}^\\circ\\mathrm{C}$ in der Vorlesung?",
   ["aus dem Tripelpunkt von Wasser", "aus der Extrapolation von $v(t)$ bei $p = $ konst. auf $v = 0$ (Gay-Lussac)",
    "aus dem nullten Hauptsatz", "aus der Dampfdruckkurve"], 1,
   "Bei konstantem Druck wächst $v$ linear mit $t$: $v = a\\,(t + 273{,}15\\,{}^\\circ\\mathrm{C})$. Für $v \\to 0$ folgt $t = -273{,}15\\,{}^\\circ\\mathrm{C}$.", ref="V2")
MC("weg", "Otto- und Dieselprozess führen vom selben Anfangs- in denselben Endzustand. Was ist bei beiden **gleich**?",
   ["die verrichtete Arbeit", "die zugeführte Wärme", "die Änderung der inneren Energie", "die Fläche im p,V-Diagramm"], 2,
   "Zustandsgrößen (und ihre Änderungen) sind wegunabhängig. Arbeit und Wärme hängen vom Weg ab.", ref="V2")
F("klausur", "Klausur-Tipp: Was passiert mit dem Ergebnispunkt, wenn die **Einheit fehlt** oder falsch ist?",
  "Es gibt keinen Ergebnispunkt. Der Rechenweg zählt aber deutlich mehr als das Ergebnis, also immer sauber mit angepassten Formeln rechnen.",
  ref="V1 · Organisation")

# =====================================================================================
chapter("k3")
E("bilanz", "Bilanzgleichung und 1. Hauptsatz",
  "Für jede Bilanzgröße gilt: **Änderung im System = Transport über die Grenze + Quelle im System.**\n"
  "Die Energie hat **keinen Quellterm**. Sie ändert sich nur über drei Kanäle: Wärme, Arbeit und an Masse gebundene Energie.\n"
  "$$\\frac{\\mathrm{d}E}{\\mathrm{d}\\tau} = \\dot{Q} + P + \\sum_k \\dot{M}_k\\left(h_k + \\frac{w_k^2}{2} + g z_k\\right)$$",
  ref="V3–V4 · Kap. 3.1–3.4")
F("vorzeichen", "Welche **Vorzeichenregel** gilt in der Vorlesung?",
  "Alles, was dem System **zugeführt** wird (Wärme, Arbeit, Masse), ist **positiv**, alles Abgeführte negativ.", ref="V3")
F("schema", "Wie lautet das **Lösungsschema** für Aufgaben mit dem 1. Hauptsatz (5 Schritte)?",
  "1. Systemgrenze ziehen\n2. 1. HS allgemein aufschreiben\n3. Vereinfachen (adiabat, geschlossen, ruhend, stationär)\n4. Linke Seite detaillieren\n5. Stoffgesetze einsetzen",
  ref="V3")
MC("quellterm", "Welche Bilanzgröße hat einen **Quellterm**?",
   ["Masse", "Energie", "Entropie", "keine"], 2,
   "Masse und Energie bleiben erhalten (kein Quellterm). Die Entropie wird durch Irreversibilitäten erzeugt: $S_{\\mathrm{irr}} \\geq 0$.", ref="V3 · V9")
E("arbeit", "Volumenänderungsarbeit und Nutzarbeit",
  "$$L_{V,12} = -\\int_1^2 p\\,\\mathrm{d}V$$\n"
  "Bei **Verdichtung** ist $L_V$ positiv (zugeführt). Fläche **zur V-Achse** im p,V-Diagramm.\n"
  "Die **Nutzarbeit** an der Kolbenstange ist um den Anteil der Umgebung kleiner:\n"
  "$$L_{n,12} = L_{V,12} + p_u\\,(V_2 - V_1)$$",
  img="figs/f_arbeit.png", ref="V3 · Kap. 3.3.4")
FO("lv", "Volumenänderungsarbeit: $L_{V,12} = \\;?$",
   ["$+\\int_1^2 p\\,\\mathrm{d}V$", "$-\\int_1^2 p\\,\\mathrm{d}V$", "$\\int_1^2 V\\,\\mathrm{d}p$", "$-\\int_1^2 V\\,\\mathrm{d}p$"], 1,
   "Minus, weil bei Verdichtung ($\\mathrm{d}V < 0$) Arbeit zugeführt wird und zugeführt positiv zählt.", ref="V3")
MC("flaechen", "Im p,V-Diagramm: Welche Arbeit ist die Fläche **zur p-Achse**?",
   ["Volumenänderungsarbeit", "technische Arbeit (ohne Dissipation, ohne $\\Delta e_{kin}$, $\\Delta e_{pot}$)", "Nutzarbeit", "Dissipationsarbeit"], 1,
   "Zur V-Achse: $L_V = -\\int p\\,\\mathrm{d}V$. Zur p-Achse: $L_t = \\int V\\,\\mathrm{d}p$ (durchströmte Maschine).", ref="V5 · Kap. 3.6")
FO("nutzarbeit", "Nutzarbeit: $L_{n,12} = L_{V,12} + \\;?$",
   ["$p_u\\,(V_2 - V_1)$", "$p_u\\,(V_1 - V_2)$", "$V\\,(p_2 - p_1)$", "$p\\,(V_2 - V_1)$"], 0,
   "Bei Verdichtung ($V_2 < V_1$) hilft die Umgebung mit, die Nutzarbeit ist kleiner als $L_V$.", ref="V3")
MC("quasistatisch", "Welche Zustandsänderungen lassen sich als Linie im p,V-Diagramm darstellen?",
   ["nur adiabate", "nur quasistatische (alle Zwischenzustände sind Gleichgewichtszustände)", "nur reversible Kreisprozesse", "alle"], 1,
   "Davon geht die Vorlesung immer aus.", ref="V3")
F("enthalpie", "Warum taucht bei offenen Systemen die **Enthalpie** $h = u + pv$ auf?",
  "Ein Massenelement bringt seine innere Energie $u$ mit **und** die Verschiebearbeit $pv$, die nötig ist, um es über die Systemgrenze zu schieben. Zusammen ergibt das $h$.",
  ref="V4 · Kap. 3.3.8")
MC("diss", "Welches Vorzeichen hat die **Dissipationsarbeit** $L_{\\mathrm{diss}}$?",
   ["immer $\\geq 0$ (zugeführt)", "immer $\\leq 0$", "je nach Richtung beides", "immer 0 bei Gasen"], 0,
   "Reibung führt dem System Energie zu, die nicht zurückgewonnen werden kann. Deshalb ist $L_{\\mathrm{diss}} \\geq 0$.", ref="V4")
FO("offen_stationaer", "1. HS, offen und stationär, ein Zu- und ein Abstrom (spezifisch):\n$q_{12} + l_{t,12} = \\;?$",
   ["$u_2 - u_1$", "$h_2 - h_1 + \\frac{w_2^2 - w_1^2}{2} + g(z_2 - z_1)$", "$h_2 - h_1 - \\int v\\,\\mathrm{d}p$", "$T(s_2 - s_1)$"], 1,
   "Im geschlossenen, ruhenden System stünde links $q + l_V$ und rechts $u_2 - u_1$.", ref="V4 · Kap. 3.5")
FO("lt", "Allgemeine technische Arbeit: $L_{t,12} = \\;?$",
   ["$\\int_1^2 V\\,\\mathrm{d}p + L_{\\mathrm{diss},12} + L_{m,12}$", "$-\\int_1^2 p\\,\\mathrm{d}V + L_{\\mathrm{diss},12}$", "$\\int_1^2 V\\,\\mathrm{d}p - L_{\\mathrm{diss},12}$", "$H_2 - H_1$"], 0,
   "$\\int V\\,\\mathrm{d}p$: Verdichten/Entspannen, $L_m$: Änderung von kinetischer und potentieller Energie, $L_{\\mathrm{diss}}$: Reibung.", ref="V5 · Kap. 3.6")
E("anwendungen", "Anwendungen des 1. Hauptsatzes",
  "- **Adiabate Drossel**: keine Wärme, keine Arbeit, $\\Delta e_{kin}$ vernachlässigbar → $h_1 = h_2$ (isenthalp). Ideales Gas: $T$ bleibt gleich.\n"
  "- **Füllen eines evakuierten Behälters**: $u_2 = h_{zu}$, beim idealen Gas $T_2 = \\kappa\\,T_{zu}$. Das Gas wird wärmer als das zuströmende.\n"
  "- **Dampfkraftwerk**: Kreisprozess, $\\eta_{th} = |P|/\\dot{Q}_{zu}$.",
  img="figs/f_anwend.png", ref="V5 · Kap. 3.7")
MC("drossel", "Was gilt für eine **adiabate Drossel** (Ventil) ohne Änderung der kinetischen Energie?",
   ["$T_1 = T_2$ für jeden Stoff", "$h_1 = h_2$", "$s_1 = s_2$", "$p_1 = p_2$"], 1,
   "Isenthalp. Nur beim idealen Gas folgt daraus auch $T_1 = T_2$. Die Entropie steigt (irreversibel).", ref="V5")
MC("behaelter", "Luft strömt aus der Umgebung ($T_u$) in einen **evakuierten**, adiabaten Behälter. Endtemperatur?",
   ["$T_2 = T_u$", "$T_2 = \\kappa\\,T_u$", "$T_2 = T_u/\\kappa$", "hängt vom Behältervolumen ab"], 1,
   "Aus $U_2 = M h_{zu}$ folgt $c_v T_2 = c_p T_u$. Die Einschubarbeit $pv$ erwärmt den Inhalt.", ref="Vorl.-begl. 13")
N("behaelter_t", "Evakuierter, adiabater Behälter, $V = 1\\,\\mathrm{m^3}$. Luft aus der Umgebung ($1\\,\\mathrm{bar}$, $300\\,\\mathrm{K}$, $\\kappa = 1{,}4$) strömt bis zum Druckausgleich ein.",
  "Welche Temperatur hat die Luft im Behälter am Ende?", near(1.4 * 300, 420), "K",
  "$T_2 = \\kappa\\,T_u = 1{,}4 \\cdot 300\\,\\mathrm{K} = 420\\,\\mathrm{K}$. Unabhängig von Volumen und Druck.", ref="Vorl.-begl. 13")
M = 80; w1 = 200 / 3.6; w2 = 6; dz = -4000
L = near(M * (w2**2 / 2 - w1**2 / 2 + g * dz), -3.261e6)
N("fallschirm", "Fallschirmspringer $M = 80\\,\\mathrm{kg}$ springt aus $4000\\,\\mathrm{m}$ mit $200\\,\\mathrm{km/h}$ ab und landet mit $6\\,\\mathrm{m/s}$. Innere Energie konstant.",
  "Welche Arbeit $L_{12}$ verrichtet die Umgebung (Luftreibung) am Springer? (in MJ)", L / 1e6, "MJ",
  "$L_{12} = M\\left(\\frac{w_2^2 - w_1^2}{2} + g\\,\\Delta z\\right) = 80\\left(\\frac{6^2 - 55{,}56^2}{2} - 9{,}81 \\cdot 4000\\right)\\,\\mathrm{J} = -3{,}261\\,\\mathrm{MJ}$\n"
  "Der Zeitpunkt der Schirmöffnung spielt keine Rolle.",
  hint="Systemgrenze um den Springer, $U$ konstant: $L_{12} = \\Delta E_{kin} + \\Delta E_{pot}$. km/h in m/s umrechnen.", ref="VÜ 1 · A1")
M = 300; Lt = near(M * (40**2 / 2 + g * 1100), 3.477e6)
N("segelflug", "Segelflugzeug $M = 300\\,\\mathrm{kg}$ wird aus dem Stand auf $1100\\,\\mathrm{m}$ geschleppt und hat dort $40\\,\\mathrm{m/s}$.",
  "Wie viel Arbeit wird beim Schlepp zugeführt (adiabat, $U$ konstant)? (in MJ)", Lt / 1e6, "MJ",
  "$L_{12} = M\\left(\\frac{w_2^2}{2} + g z_2\\right) = 300\\,(800 + 10\\,791)\\,\\mathrm{J} = 3{,}477\\,\\mathrm{MJ}$", ref="GÜ 1 · A2")
A = math.pi / 4 * 0.1**2; Lv = near(-1.01e5 * A * 0.03, -23.8, 0.01)
N("kolben_lv", "Zylinder $d = 10\\,\\mathrm{cm}$, der Kolben hebt sich langsam um $3\\,\\mathrm{cm}$ gegen den Umgebungsdruck $p_u = 1{,}01\\,\\mathrm{bar}$ (Kolben masselos, reibungsfrei).",
  "Volumenänderungsarbeit $L_{V,12}$ des Gases? (in J)", Lv, "J",
  "$L_V = -p\\,\\Delta V = -1{,}01 \\cdot 10^5\\,\\mathrm{Pa} \\cdot \\frac{\\pi}{4}(0{,}1\\,\\mathrm{m})^2 \\cdot 0{,}03\\,\\mathrm{m} = -23{,}8\\,\\mathrm{J}$ (abgegeben).",
  ref="GÜ 1 · A1")
dU = near(3000 - 500 + Lv, 2476.2, 0.001)
N("kolben_du", "Gleicher Zylinder: Es werden $3\\,\\mathrm{kJ}$ Wärme zugeführt, $0{,}5\\,\\mathrm{kJ}$ gehen als Verlust verloren, $L_V = -23{,}8\\,\\mathrm{J}$.",
  "Änderung der inneren Energie $\\Delta U$? (in J)", dU, "J",
  "$\\Delta U = Q_{zu} + Q_V + L_V = 3000 - 500 - 23{,}8 = 2476{,}2\\,\\mathrm{J}$", ref="GÜ 1 · A1")
c = 20000; dx = 0.05
Lv2 = -(1e5 * A * dx + c * dx**2 / 2); dU2 = near(0.8 * 500 * 5 + Lv2, 1935.73, 0.001)
N("feder", "Kolben $d = 10\\,\\mathrm{cm}$ gegen Feder $c = 200\\,\\mathrm{N/cm}$ und $p_u = 1\\,\\mathrm{bar}$, Weg $5\\,\\mathrm{cm}$ (Feder anfangs entspannt). $5\\,\\mathrm{s}$ mit $500\\,\\mathrm{W}$ beheizt, $20\\,\\%$ Wärmeverlust.",
  "$\\Delta U$ des Gases? (in J)", dU2, "J",
  f"$L_V = -(p_u A\\,\\Delta x + \\tfrac{{c}}{{2}}\\Delta x^2) = {de(Lv2, 2)}\\,\\mathrm{{J}}$, $Q = 0{{,}}8 \\cdot 500 \\cdot 5 = 2000\\,\\mathrm{{J}}$, also $\\Delta U = 1935{{,}}73\\,\\mathrm{{J}}$.\n"
  "Feder = Dreiecksfläche, Umgebungsdruck = Rechteck im p,V-Diagramm.",
  hint="Arbeit gegen die Feder: $\\tfrac{c}{2}\\Delta x^2$, gegen die Umgebung: $p_u A\\,\\Delta x$. Einheiten: $c = 20\\,000\\,\\mathrm{N/m}$.", ref="VÜ 1 · A3")
Md = 2000; P = 1.0835e6; Q = near(Md * (g * 50 + 2**2 / 2) - P, -98.5e3, 0.002)
N("pumpwerk", "Pumpwerk: $\\dot{M} = 2000\\,\\mathrm{kg/s}$ Wasser, Förderhöhe $50\\,\\mathrm{m}$, $P = 1{,}0835\\,\\mathrm{MW}$, Austritt $2\\,\\mathrm{m/s}$ (Eintritt in Ruhe), stationär, $\\Delta h = 0$.",
  "Wärmestrom $\\dot{Q}$? (in kW)", Q / 1e3, "kW",
  "$\\dot{Q} = \\dot{M}\\left(g\\,\\Delta z + \\frac{w_2^2}{2}\\right) - P = 2000\\,(490{,}5 + 2) - 1{,}0835 \\cdot 10^6 = -98{,}5\\,\\mathrm{kW}$ (abgeführt, 9,1 % der Pumpenleistung).",
  ref="VÜ 1 · A2")
Md = 11500; Prev = near(Md * (-72 + g * -465 + 12**2 / 2), -52.46e6, 0.002)
N("wasserkraft", "Wasserkraftwerk, ein Satz: $\\dot{M} = 11{,}5\\,\\mathrm{t/s}$, Fallhöhe $465\\,\\mathrm{m}$, Austritt $12\\,\\mathrm{m/s}$, $\\Delta(pv) = -72\\,\\mathrm{J/kg}$, adiabat, ohne Reibung ($\\Delta u = 0$).",
  "Leistung $P$ eines Satzes? (in MW)", Prev / 1e6, "MW",
  "$P = \\dot{M}\\left(\\Delta(pv) + g\\,\\Delta z + \\frac{w_2^2}{2}\\right) = 11\\,500\\,(-72 - 4561{,}7 + 72)\\,\\mathrm{W} = -52{,}46\\,\\mathrm{MW}$",
  hint="$\\Delta h = \\Delta u + \\Delta(pv)$, und $\\Delta z = -465\\,\\mathrm{m}$.", ref="GÜ 2 · A4")
MC("eta_dkw", "Thermischer Wirkungsgrad eines Dampfkraftwerks?",
   ["$\\eta_{th} = |P| / \\dot{Q}_{zu}$", "$\\eta_{th} = \\dot{Q}_{zu} / |P|$", "$\\eta_{th} = |\\dot{Q}_{ab}| / \\dot{Q}_{zu}$", "$\\eta_{th} = 1 - \\dot{Q}_{zu}/|P|$"], 0,
   "Nutzen / Aufwand. Für den ganzen Kreis gilt $\\dot{Q}_{zu} + \\dot{Q}_{ab} + P = 0$.", ref="V5 · Kap. 3.7")
SIM("sim_arbeit", "arbeit",
    "Verdichte mit gleichem Druckverhältnis einmal mit $n = 1$ und einmal mit $n = 1{,}4$ (Luft). Bei welchem Prozess ist die **technische Arbeit** größer?",
    ["$n = 1$ (isotherm)", "$n = 1{,}4$ (isentrop)", "beide gleich", "hängt nur von $p_u$ ab"], 1,
    "Die Isentrope ist steiler, die Fläche zur p-Achse größer. Bei $p_2/p_1 = 8$: isotherm $2{,}08\\,RT_1$, isentrop $2{,}84\\,RT_1$.", ref="V5")
SIM("sim_fuellen", "fuellen",
    "Fülle den evakuierten Behälter mit verschiedenen Leitungsdrücken. Wie hängt die Endtemperatur vom Leitungsdruck ab?",
    ["steigt mit dem Druck", "sinkt mit dem Druck", "gar nicht, nur von $\\kappa$ und $T_{zu}$", "linear mit dem Druck"], 2,
    "$T_2 = \\kappa\\,T_{zu}$, unabhängig von Druck und Volumen.", ref="V5 · Kap. 3.7")

# =====================================================================================
chapter("k4")
E("idealgas", "Ideales Gas",
  "$$pv = RT, \\qquad pV = MRT, \\qquad R = \\frac{R_m}{\\tilde M},\\; R_m = 8314\\,\\frac{\\mathrm{J}}{\\mathrm{kmol\\,K}}$$\n"
  "Ideal heißt: Moleküle weit voneinander entfernt, keine Kräfte zwischen ihnen. Reale Gase nähern sich bei geringer Dichte dem idealen Gas an.\n"
  "Beim idealen Gas hängen $u$ und $h$ **nur von $T$** ab (Joulescher Überströmversuch).",
  ref="V6 · Kap. 4.1")
N("r_argon", None, "Spezielle Gaskonstante von Argon ($\\tilde M = 39{,}95\\,\\mathrm{kg/kmol}$)?", near(8314 / 39.95, 208.1), "J/(kg\\,K)",
  "$R = R_m/\\tilde M = 8314/39{,}95 = 208{,}1\\,\\mathrm{J/(kg\\,K)}$", ref="VÜ 2 · A1")
MB1 = near(75e3 * 2.4 / (8314 / 39.95 * 300), 2.883, 0.002)
N("masse_argon", "Behälter $V = 2{,}4\\,\\mathrm{m^3}$ mit Argon ($R = 208{,}1\\,\\mathrm{J/(kg\\,K)}$) bei $75\\,\\mathrm{kPa}$ und $300\\,\\mathrm{K}$.",
  "Masse des Argons? (in kg)", MB1, "kg",
  "$M = \\frac{pV}{RT} = \\frac{75\\,000 \\cdot 2{,}4}{208{,}1 \\cdot 300}\\,\\mathrm{kg} = 2{,}883\\,\\mathrm{kg}$", ref="VÜ 2 · A1")
FO("cv", "Ideales Gas: $c_v = \\;?$",
   ["$\\frac{R}{\\kappa - 1}$", "$\\frac{\\kappa R}{\\kappa - 1}$", "$\\kappa R$", "$\\frac{R}{\\kappa}$"], 0,
   "Mit $c_p - c_v = R$ und $\\kappa = c_p/c_v$. Daraus $c_p = \\frac{\\kappa R}{\\kappa - 1}$.", ref="V6 · Kap. 4.2")
N("cp_luft", None, "$c_p$ von Luft mit $R = 287\\,\\mathrm{J/(kg\\,K)}$ und $\\kappa = 1{,}4$?", 1.4 * 287 / 0.4, "J/(kg\\,K)",
  "$c_p = \\frac{\\kappa R}{\\kappa - 1} = \\frac{1{,}4 \\cdot 287}{0{,}4} = 1004{,}5\\,\\mathrm{J/(kg\\,K)}$", ref="V6")
MC("kappa", "Welchen Isentropenexponenten hat ein **einatomiges** Gas (He, Ar)?",
   ["$1{,}33$", "$1{,}40$", "$1{,}67$", "$2{,}00$"], 2,
   "$\\kappa = \\frac{f + 2}{f}$ mit $f = 3$ Freiheitsgraden: $5/3 = 1{,}67$. Zweiatomig ($f = 5$): $1{,}40$, gewinkelt mehratomig ($f = 6$): $1{,}33$.", ref="V6 · Kap. 4.2.1")
FO("kappa_f", "Isentropenexponent aus der Zahl der Freiheitsgrade $f$: $\\kappa = \\;?$",
   ["$\\frac{f}{f + 2}$", "$\\frac{f + 2}{f}$", "$\\frac{f + 1}{f}$", "$\\frac{2f}{f + 2}$"], 1, None, ref="V6")
F("joule", "Was zeigt der **Joulesche Überströmversuch**?",
  "Adiabate Expansion eines Gases ins Vakuum: Die Temperatur bleibt gleich. Also hängt $u$ beim idealen Gas nur von $T$ ab, wegen $h = u + RT$ auch $h$.",
  ref="V6 · Kap. 4.2.1")
MC("normvolumen", "Welches Volumen nimmt 1 kmol eines idealen Gases im **Normzustand** ein?",
   ["$1\\,\\mathrm{m^3}$", "$8{,}314\\,\\mathrm{m^3}$", "$22{,}4\\,\\mathrm{m^3}$", "$24{,}5\\,\\mathrm{m^3}$"], 2,
   "Normzustand: $0\\,{}^\\circ\\mathrm{C}$ und $1{,}01325\\,\\mathrm{bar}$.", ref="V6 · Kap. 4.1")
FO("mittel_cp", "Mittlere Wärmekapazität zwischen $t_1$ und $t_2$ aus Tabellenwerten ab $0\\,{}^\\circ\\mathrm{C}$:\n$[c_p]_{t_1}^{t_2} = \\;?$",
   ["$\\frac{[c_p]_0^{t_2}\\,t_2 - [c_p]_0^{t_1}\\,t_1}{t_2 - t_1}$", "$\\frac{[c_p]_0^{t_2} + [c_p]_0^{t_1}}{2}$", "$[c_p]_0^{t_2} - [c_p]_0^{t_1}$", "$\\frac{[c_p]_0^{t_2}\\,t_1 - [c_p]_0^{t_1}\\,t_2}{t_2 - t_1}$"], 0,
   "Nicht einfach mitteln: Die Tabellenwerte sind Integralmittel ab $0\\,{}^\\circ\\mathrm{C}$.", ref="V6 · Kap. 4.2.2")
E("inkompressibel", "Inkompressible Stoffe",
  "Inkompressibel: $v = $ konst. (z. B. flüssiges Wasser). Dann ist $c_p = c_v = c$ und\n"
  "$$\\mathrm{d}u = c\\,\\mathrm{d}T, \\qquad \\mathrm{d}h = c\\,\\mathrm{d}T + v\\,\\mathrm{d}p$$\n"
  "Gerechnet wird immer mit **Differenzen**. Absolute Werte gibt es nur bezogen auf einen frei wählbaren Bezugspunkt.",
  ref="V7 · Kap. 4.2.3")
E("zustandsaenderungen", "Zustandsänderungen idealer Gase",
  "Polytrope $pv^n = $ konst. mit den Sonderfällen\n- $n = 0$: isobar\n- $n = 1$: isotherm\n- $n = \\kappa$: isentrop (adiabat und reibungsfrei)\n- $n \\to \\infty$: isochor\n"
  "$$\\frac{T_2}{T_1} = \\left(\\frac{p_2}{p_1}\\right)^{\\frac{n-1}{n}} = \\left(\\frac{v_1}{v_2}\\right)^{n-1}$$",
  img="figs/f_zustand.png", ref="V7 · Kap. 4.3")
MC("isochor_lv", "Bei welcher Zustandsänderung ist die **Volumenänderungsarbeit null**?",
   ["isobar", "isotherm", "isochor", "isentrop"], 2, "$\\mathrm{d}V = 0 \\Rightarrow L_V = 0$, also $Q = \\Delta U$.", ref="V7")
MC("isotherm_q", "Isotherme Zustandsänderung eines idealen Gases. Was gilt?",
   ["$Q = 0$", "$Q = -L_{V}$", "$Q = \\Delta H$", "$L_V = 0$"], 1,
   "Beim idealen Gas ist $\\Delta U = M c_v \\Delta T = 0$, also $Q + L_V = 0$.", ref="V7")
MC("n_isochor", "Welcher Polytropenexponent beschreibt die **Isochore**?",
   ["$n = 0$", "$n = 1$", "$n = \\kappa$", "$n \\to \\infty$"], 3,
   "Aus $pv^n = $ konst. folgt für $n \\to \\infty$: $v = $ konst.", ref="V7")
FO("isentrope", "Isentrope eines idealen Gases: $\\frac{T_2}{T_1} = \\;?$",
   ["$\\left(\\frac{p_2}{p_1}\\right)^{\\frac{\\kappa - 1}{\\kappa}}$", "$\\left(\\frac{p_2}{p_1}\\right)^{\\frac{\\kappa}{\\kappa - 1}}$", "$\\left(\\frac{p_1}{p_2}\\right)^{\\frac{\\kappa - 1}{\\kappa}}$", "$\\left(\\frac{v_2}{v_1}\\right)^{\\kappa - 1}$"], 0,
   "Gleichwertig: $\\frac{T_2}{T_1} = \\left(\\frac{v_1}{v_2}\\right)^{\\kappa - 1}$.", ref="V7")
MC("steiler", "Im p,v-Diagramm verlaufen Isotherme und Isentrope durch denselben Punkt. Was gilt?",
   ["Die Isotherme ist steiler", "Die Isentrope ist um den Faktor $\\kappa$ steiler", "Beide gleich steil", "Die Isentrope ist waagrecht"], 1, None, ref="V7")
DG("ts_kurven", "Welche Aussage über das **T,s-Diagramm** (rechts) stimmt?", "figs/f_zustand.png",
   ["Die Isentrope ist waagrecht", "Die Isotherme ist senkrecht", "Die Isochore ist steiler als die Isobare", "Isobare und Isochore fallen zusammen"], 2,
   "Steigungen: Isochore $T/c_v$, Isobare $T/c_p$. Wegen $c_v < c_p$ ist die Isochore steiler. Isotherme waagrecht, Isentrope senkrecht.", ref="V7 · V10")
T2 = near(300 * 8 ** (0.4 / 1.4), 543.4, 0.001)
N("isentrop_t2", "Luft ($\\kappa = 1{,}4$, ideales Gas) wird isentrop von $1\\,\\mathrm{bar}$, $300\\,\\mathrm{K}$ auf $8\\,\\mathrm{bar}$ verdichtet.",
  "Endtemperatur $T_2$?", T2, "K",
  "$T_2 = T_1 \\left(\\frac{p_2}{p_1}\\right)^{\\frac{\\kappa-1}{\\kappa}} = 300 \\cdot 8^{0{,}2857}\\,\\mathrm{K} = 543{,}4\\,\\mathrm{K}$", ref="V7")
T2 = near(283 * 22 ** (0.78 / 1.78), 1096.6, 0.002)
N("polytrop_t2", "Luft: $1\\,\\mathrm{bar}$, $283\\,\\mathrm{K}$ wird polytrop mit $n = 1{,}78$ auf $22\\,\\mathrm{bar}$ verdichtet.",
  "Endtemperatur $T_2$?", T2, "K",
  "$T_2 = 283 \\cdot 22^{0{,}78/1{,}78}\\,\\mathrm{K} = 1096{,}6\\,\\mathrm{K}$", ref="GÜ 3 · A7")
MC("polytrop_n", "Luft ($\\kappa = 1{,}4$) wird polytrop verdichtet, **dabei wird Wärme zugeführt**. Welches $n$ ist möglich?",
   ["$n = 1{,}26$", "$n = 1{,}40$", "$n = 1{,}78$", "alle drei"], 2,
   "$1 < n < \\kappa$ bei Verdichtung heißt Wärmeabfuhr, $n = \\kappa$ ist adiabat. Nur für $n > \\kappa$ wird bei Verdichtung Wärme zugeführt.", ref="GÜ 3 · A7")
T2 = near(300 * 5 ** (0.4 / 1.4), 475.1, 0.001)
N("kreis_t2", "Kreisprozess mit Luft: $1 \\to 2$ isochor auf $5\\,\\mathrm{bar}$, $2 \\to 3$ isentrop auf $1\\,\\mathrm{bar}$, $3 \\to 1$ isotherm bei $300\\,\\mathrm{K}$ ($\\kappa = 1{,}4$).",
  "Temperatur $T_2$?", T2, "K",
  "Rückwärts von 3: $T_2 = T_3 \\left(\\frac{p_2}{p_3}\\right)^{\\frac{\\kappa-1}{\\kappa}} = 300 \\cdot 5^{0{,}2857}\\,\\mathrm{K} = 475{,}1\\,\\mathrm{K}$",
  hint="Zustand 3 ist bekannt: $T_3 = T_1 = 300\\,\\mathrm{K}$, $p_3 = 1\\,\\mathrm{bar}$.", ref="GÜ 2 · A5")
eta = near(1 - 278.15 / 453.15, 0.386, 0.002)
N("stirling", "Stirling-Prozess mit idealem Regenerator zwischen $t_{min} = 5\\,{}^\\circ\\mathrm{C}$ und $t_{max} = 180\\,{}^\\circ\\mathrm{C}$.",
  "Thermischer Wirkungsgrad?", eta, "",
  "Mit idealem Regenerator wird Wärme nur bei $T_{max}$ und $T_{min}$ getauscht: $\\eta = 1 - \\frac{278{,}15}{453{,}15} = 0{,}386$ (Carnot).",
  ref="VÜ 3")
SIM("sim_zustand", "zustand",
    "Schau dir die vier Sonderfälle im **T,s-Diagramm** an. Welche Linie verläuft **senkrecht**?",
    ["Isobare", "Isochore", "Isotherme", "Isentrope"], 3,
    "Isentrop heißt $s = $ konst. Die Isotherme ist waagrecht.", ref="V7")
SIM("sim_kreis", "kreisprozess",
    "Bei einem rechtsläufigen Kreisprozess im p,V-Diagramm: Was ist die **umschlossene Fläche**?",
    ["die zugeführte Wärme", "die netto abgegebene Arbeit", "die Entropieproduktion", "die innere Energie"], 1,
    "Über den ganzen Kreis ist $\\Delta U = 0$, also $\\sum Q = -\\sum L$.", ref="Kap. 4.3")

# =====================================================================================
chapter("k5")
E("irrev", "Irreversibilität",
  "- **Reversibel**: Der Anfangszustand lässt sich ohne bleibende Änderung in der Umgebung wiederherstellen (idealer Grenzfall).\n"
  "- **Irreversibel**: nur mit bleibender Änderung möglich, z. B. Temperaturausgleich, Mischung, ungehemmte Expansion, Reibung.\n"
  "Reversible Prozesse sind der Maßstab für reale Prozesse. Dafür braucht es die Zustandsgröße **Entropie**.",
  img="figs/f_irrev.png", ref="V8 · Kap. 5.1")
MC("reversibel", "Welcher Vorgang ist (im Idealfall) **reversibel**?",
   ["Temperaturausgleich zwischen zwei Körpern", "Mischung zweier Gase", "reibungsfreie adiabate Kompression", "Drosselung in einem Ventil"], 2, None, ref="V8")
FO("gibbs", "Gibbssche Fundamentalgleichung: $\\mathrm{d}S = \\;?$",
   ["$\\frac{\\mathrm{d}U + p\\,\\mathrm{d}V}{T}$", "$\\frac{\\mathrm{d}U - p\\,\\mathrm{d}V}{T}$", "$\\frac{\\mathrm{d}H + V\\,\\mathrm{d}p}{T}$", "$\\frac{\\mathrm{d}Q}{T}$"], 0,
   "Gilt für jede Zustandsänderung, weil sie nur Zustandsgrößen verknüpft. Mit $H$: $\\mathrm{d}S = \\frac{\\mathrm{d}H - V\\,\\mathrm{d}p}{T}$.", ref="V8 · Kap. 5.3")
F("entropiebilanz", "Wie lautet die **Entropiebilanz** in Worten, und was ist anders als bei der Energie?",
  "Änderung der Systementropie = mit Wärme (und Masse) transportierte Entropie + **erzeugte Entropie $S_{\\mathrm{irr}} \\geq 0$**. Anders als die Energie hat die Entropie einen Quellterm.",
  "$\\mathrm{d}S = \\frac{\\mathrm{d}Q}{T} + \\mathrm{d}S_{\\mathrm{irr}}$ im geschlossenen System.", ref="V9 · Kap. 5.4")
MC("sirr", "Eine Rechnung ergibt $S_{\\mathrm{irr}} < 0$. Was bedeutet das?",
   ["reversibler Prozess", "irreversibler Prozess", "Der Prozess ist unmöglich", "Wärme wurde abgeführt"], 2,
   "$S_{\\mathrm{irr}} > 0$: irreversibel, $= 0$: reversibel, $< 0$: unmöglich.", ref="V9")
MC("stahl_frage", "Heißer Stahl wird in einem großen Wasserbad abgeschreckt. Die Entropie des Stahls **nimmt ab**. Verstößt das gegen den 2. HS?",
   ["Ja", "Nein, nur die Entropie des adiabaten Gesamtsystems muss zunehmen", "Nein, weil Stahl inkompressibel ist", "Ja, außer der Vorgang ist sehr langsam"], 1,
   "Der Stahl gibt mit der Wärme Entropie ab. Das Wasser nimmt mehr auf, als der Stahl verliert.", ref="GÜ 4 · A10")
dS_st = near(50 * 0.47 * math.log(293.15 / 1073.15), -30.5, 0.003)
N("stahl_ds", "$50\\,\\mathrm{kg}$ Stahl ($c = 0{,}47\\,\\mathrm{kJ/(kg\\,K)}$) wird von $800\\,{}^\\circ\\mathrm{C}$ in einem sehr großen Wasserbad mit $20\\,{}^\\circ\\mathrm{C}$ abgeschreckt.",
  "Entropieänderung des Stahls? (in kJ/K)", dS_st, "kJ/K",
  "$\\Delta S = M c \\ln\\frac{T_2}{T_1} = 50 \\cdot 0{,}47 \\cdot \\ln\\frac{293{,}15}{1073{,}15}\\,\\mathrm{kJ/K} = -30{,}5\\,\\mathrm{kJ/K}$",
  hint="Inkompressibel: $s_2 - s_1 = c \\ln\\frac{T_2}{T_1}$, Temperaturen in Kelvin.", ref="GÜ 4 · A10")
dS_w = 50 * 0.47 * 780 / 293.15
Sirr = near(dS_w + dS_st, 32.03, 0.003)
N("stahl_sirr", "Gleicher Vorgang: Stahl $\\Delta S = -30{,}5\\,\\mathrm{kJ/K}$, das Wasserbad bleibt bei $293{,}15\\,\\mathrm{K}$ und nimmt die Wärme $Q = 50 \\cdot 0{,}47 \\cdot 780\\,\\mathrm{kJ}$ auf.",
  "Erzeugte Entropie $S_{\\mathrm{irr}}$? (in kJ/K)", Sirr, "kJ/K",
  f"$\\Delta S_W = Q/T_W = 18\\,330/293{{,}}15 = {de(dS_w, 2)}\\,\\mathrm{{kJ/K}}$, also $S_{{\\mathrm{{irr}}}} = 62{{,}}53 - 30{{,}}50 = 32{{,}}03\\,\\mathrm{{kJ/K}}$.",
  ref="GÜ 4 · A10")
FO("ausgleich", "Temperaturausgleich, Wärme $\\mathrm{d}Q$ fließt von A ($T_A$) nach B ($T_B < T_A$): $\\mathrm{d}S_{\\mathrm{irr}} = \\;?$",
   ["$\\mathrm{d}Q\\left(\\frac{1}{T_B} - \\frac{1}{T_A}\\right)$", "$\\mathrm{d}Q\\left(\\frac{1}{T_A} - \\frac{1}{T_B}\\right)$", "$\\frac{\\mathrm{d}Q}{T_A - T_B}$", "$0$"], 0,
   "Positiv für $T_A > T_B$: Jeder Wärmetransport über eine endliche Temperaturdifferenz erzeugt Entropie.", ref="V9 · Kap. 5.5.1")
MC("richtung", "Was **beweist** der 2. Hauptsatz über die Richtung der Wärme?",
   ["nichts, das ist Erfahrung", "Wärme strömt von selbst nur vom höheren zum niedrigeren Temperaturniveau", "Wärme strömt immer zum größeren Körper", "Wärme strömt nur bei Druckunterschied"], 1,
   "Aus $\\mathrm{d}S_{\\mathrm{irr}} = \\mathrm{d}Q(1/T_B - 1/T_A) \\geq 0$ folgt: $\\mathrm{d}Q > 0$ nur für $T_A > T_B$.", ref="V9")
FO("wkm_sirr", "Stationäre Wärmekraftmaschine zwischen Heißkörper (HK) und Kaltkörper (KK): $\\dot{S}_{\\mathrm{irr}} = \\;?$",
   ["$\\frac{|\\dot{Q}_{KK}|}{T_{KK}} - \\frac{\\dot{Q}_{HK}}{T_{HK}}$", "$\\frac{\\dot{Q}_{HK}}{T_{HK}} - \\frac{|\\dot{Q}_{KK}|}{T_{KK}}$", "$\\frac{|P|}{T_{HK}}$", "$\\frac{\\dot{Q}_{HK} - |P|}{T_{HK}}$"], 0,
   "Folgerung: Eine WKM muss immer Wärme abgeben, und $\\eta_{th} \\leq 1 - T_{KK}/T_{HK}$.", ref="V9 · Kap. 5.5.2")
N("carnot_p", "Heißkörper mit $500\\,\\mathrm{K}$ gibt $80\\,\\mathrm{kW}$ an eine reversible Wärmekraftmaschine ab, Kaltkörper $300\\,\\mathrm{K}$.",
  "Leistung $P$ der Maschine? (in kW, mit Vorzeichen)", near(-80 * (1 - 300 / 500), -32), "kW",
  "$\\eta_C = 1 - \\frac{300}{500} = 0{,}4$, also $P = -0{,}4 \\cdot 80\\,\\mathrm{kW} = -32\\,\\mathrm{kW}$ (abgegeben).", ref="VÜ 4 · A1")
P2 = near(-80 * (1 - 320 / 480), -26.67, 0.001)
N("carnot_dt", "Wie oben, aber die Wärmeübertragung braucht je $20\\,\\mathrm{K}$: Der Carnot-Prozess läuft zwischen $480\\,\\mathrm{K}$ und $320\\,\\mathrm{K}$.",
  "Leistung $P$? (in kW, mit Vorzeichen)", P2, "kW",
  "$P = -80\\left(1 - \\frac{320}{480}\\right)\\,\\mathrm{kW} = -26{,}67\\,\\mathrm{kW}$. Wärmeübertragung bei endlicher Temperaturdifferenz kostet Leistung.", ref="VÜ 4 · A1")
Sirr = near((80 - 26.666667) / 300 - 80 / 500, 0.01778, 0.002)
N("carnot_sirr", "Wie oben: $\\dot{Q}_{HK} = 80\\,\\mathrm{kW}$ aus dem Heißkörper ($500\\,\\mathrm{K}$), $|P| = 26{,}67\\,\\mathrm{kW}$, Kaltkörper $300\\,\\mathrm{K}$.",
  "Gesamte Entropieproduktion $\\dot{S}_{\\mathrm{irr}}$? (in W/K)", Sirr * 1000, "W/K",
  "$\\dot{S}_{\\mathrm{irr}} = \\frac{53{,}33\\,\\mathrm{kW}}{300\\,\\mathrm{K}} - \\frac{80\\,\\mathrm{kW}}{500\\,\\mathrm{K}} = 17{,}78\\,\\mathrm{W/K}$ (6,67 am heißen, 11,11 am kalten Übergang).",
  hint="$|\\dot{Q}_{KK}| = \\dot{Q}_{HK} - |P|$", ref="VÜ 4 · A1")
E("ts", "Das T,s-Diagramm",
  "$$\\int_1^2 T\\,\\mathrm{d}s = q_{12} + l_{\\mathrm{diss},12}$$\n"
  "Die Fläche unter der Zustandsänderung ist **Wärme plus Dissipationsarbeit**.\n"
  "- adiabat, reibungsfrei: isentrop\n- adiabat mit Reibung: $s$ steigt, Fläche = Dissipationsarbeit\n- reibungsfrei mit Wärme: $s$ steigt bei Zufuhr, sinkt bei Abfuhr",
  img="figs/f_ts.png", ref="V10 · Kap. 5.6")
MC("adiabat_reibung", "Adiabate Strömung **mit Reibung**. Was passiert mit der spezifischen Entropie?",
   ["bleibt gleich", "steigt", "sinkt", "kann beides"], 1,
   "$T\\,\\mathrm{d}s = \\mathrm{d}q + \\mathrm{d}l_{\\mathrm{diss}}$ mit $\\mathrm{d}q = 0$ und $\\mathrm{d}l_{\\mathrm{diss}} > 0$.", ref="V10")
FO("s_idealgas", "Entropie des idealen Gases: $s_2 - s_1 = \\;?$",
   ["$c_p \\ln\\frac{T_2}{T_1} - R \\ln\\frac{p_2}{p_1}$", "$c_p \\ln\\frac{T_2}{T_1} + R \\ln\\frac{p_2}{p_1}$", "$c_v \\ln\\frac{T_2}{T_1} - R \\ln\\frac{v_2}{v_1}$", "$R \\ln\\frac{T_2}{T_1} - c_p \\ln\\frac{p_2}{p_1}$"], 0,
   "Gleichwertig: $c_v \\ln\\frac{T_2}{T_1} + R \\ln\\frac{v_2}{v_1}$.", ref="V10 · Kap. 5.7")
ds = near(288 * math.log(5), 463.52, 0.001)
N("drossel_ds", "Luft ($R = 288\\,\\mathrm{J/(kg\\,K)}$, ideales Gas) wird adiabat von $10\\,\\mathrm{bar}$ auf $2\\,\\mathrm{bar}$ gedrosselt, kinetische Energie vernachlässigt.",
  "Spezifische Entropieänderung $\\Delta s$?", ds, "J/(kg\\,K)",
  "Ideales Gas, isenthalp $\\Rightarrow T_1 = T_2$: $\\Delta s = -R \\ln\\frac{p_2}{p_1} = 288 \\ln 5 = 463{,}5\\,\\mathrm{J/(kg\\,K)}$. Positiv, also irreversibel.",
  ref="GÜ 5 · A13")
E("turbine", "Turbine und Verdichter",
  "Real liegt der Endzustand 2 bei **höherer Entropie** als der isentrope Endzustand 2* auf derselben Isobare.\n"
  "$$\\eta_{s,T} = \\frac{h_1 - h_2}{h_1 - h_{2^*}}, \\qquad \\eta_{s,V} = \\frac{h_{2^*} - h_1}{h_2 - h_1}$$\n"
  "Turbine: weniger Arbeit als ideal. Verdichter: mehr Arbeit als ideal.",
  img="figs/f_hs.png", ref="V11 · Kap. 5.9.2")
FO("eta_v", "Isentroper Wirkungsgrad eines **Verdichters**: $\\eta_{s,V} = \\;?$",
   ["$\\frac{h_{2^*} - h_1}{h_2 - h_1}$", "$\\frac{h_2 - h_1}{h_{2^*} - h_1}$", "$\\frac{h_1 - h_2}{h_1 - h_{2^*}}$", "$\\frac{T_2}{T_{2^*}}$"], 0,
   "Ideal / real, damit $\\eta \\leq 1$. Bei der Turbine umgekehrt: real / ideal.", ref="V11")
T1 = 1073.15; T2s = near(T1 * (1 / 4.5) ** (0.4 / 1.4), 698.28, 0.001)
N("gasturbine_t2s", "Gasturbine: Luft ($\\kappa = 1{,}4$) mit $800\\,{}^\\circ\\mathrm{C}$ und $4{,}5\\,\\mathrm{bar}$ wird adiabat auf $1\\,\\mathrm{bar}$ entspannt.",
  "Isentrope Endtemperatur $T_{2^*}$?", T2s, "K",
  "$T_{2^*} = 1073{,}15 \\cdot (1/4{,}5)^{0{,}2857}\\,\\mathrm{K} = 698{,}3\\,\\mathrm{K}$", ref="GÜ 5 · A14")
eta_s = near((1073.15 - 756.16) / (1073.15 - 698.28), 0.846, 0.002)
N("gasturbine_eta", "Gleiche Gasturbine: Real ist $T_2 = 756{,}16\\,\\mathrm{K}$, isentrop $T_{2^*} = 698{,}28\\,\\mathrm{K}$, $T_1 = 1073{,}15\\,\\mathrm{K}$ (ideales Gas, $c_p$ konstant).",
  "Isentroper Turbinenwirkungsgrad $\\eta_{s,T}$?", eta_s, "",
  "$\\eta_{s,T} = \\frac{T_1 - T_2}{T_1 - T_{2^*}} = \\frac{316{,}99}{374{,}87} = 0{,}846$", ref="GÜ 5 · A14")
MC("verlust", "Mehrstufige **Turbine**: Wie verhält sich die Verlustarbeit zur Reibungsarbeit?",
   ["Verlustarbeit = Reibungsarbeit", "Verlustarbeit < Reibungsarbeit (Arbeitsrückgewinn)", "Verlustarbeit > Reibungsarbeit (Erhitzungsverlust)", "keine Aussage möglich"], 1,
   "Bei der Expansion wird ein Teil der dissipierten Energie in folgenden Stufen genutzt. Beim **Verdichter** ist es umgekehrt (Erhitzungsverlust).", ref="V11")
SIM("sim_turbine", "turbine",
    "Senke den isentropen Wirkungsgrad der Turbine. Wo liegt der reale Endzustand 2 im h,s-Diagramm?",
    ["links von 2* auf derselben Isobare", "rechts von 2* auf derselben Isobare", "genau auf 2*", "auf einer höheren Isobare"], 1,
    "Höhere Entropie bei gleichem Enddruck. Die Strecke 2*–2 ist die Verlustarbeit.", ref="V11")
SIM("sim_ausgleich", "ausgleich",
    "Bring die Anfangstemperaturen der beiden Körper näher zusammen. Was passiert mit der erzeugten Entropie?",
    ["wird größer", "wird kleiner", "bleibt gleich", "wird negativ"], 1,
    "Je kleiner die Temperaturdifferenz, desto näher ist der Ausgleich am reversiblen Grenzfall.", ref="V9")
SIM("sim_wkm", "wkm",
    "Versuche, den Wirkungsgrad über den Carnot-Wirkungsgrad zu heben. Was zeigt die Entropiebilanz dann?",
    ["$\\dot{S}_{\\mathrm{irr}} > 0$, erlaubt", "$\\dot{S}_{\\mathrm{irr}} = 0$", "$\\dot{S}_{\\mathrm{irr}} < 0$, unmöglich", "die Energiebilanz geht nicht auf"], 2,
    "Mehr als $\\eta_C = 1 - T_{KK}/T_{HK}$ ist nicht möglich.", ref="V9")

# =====================================================================================
chapter("k6")
E("exergie", "Exergie und Anergie",
  "**Exergie**: die Arbeit, die man maximal gewinnen kann, wenn man ein System reversibel mit der Umgebung ins Gleichgewicht bringt.\n"
  "**Anergie**: der nicht umwandelbare Rest. Energie = Exergie + Anergie.\n"
  "Wärme bei $T$ (Umgebung $T_u$) hat die Exergie\n$$-L_{\\mathrm{ex}} = Q\\left(1 - \\frac{T_u}{T}\\right)$$",
  img="figs/f_exergie.png", ref="V11–V12 · Kap. 6.1–6.2")
FO("carnotfaktor", "Exergie einer Wärme $Q$ bei konstanter Temperatur $T$: $-L_{\\mathrm{ex}} = \\;?$",
   ["$Q\\left(1 - \\frac{T_u}{T}\\right)$", "$Q\\,\\frac{T_u}{T}$", "$Q\\left(1 - \\frac{T}{T_u}\\right)$", "$Q$"], 0,
   "$1 - T_u/T$ ist der Carnot-Faktor. Die Anergie ist $B = Q\\,T_u/T$.", ref="V12")
x = near(1 - 293.15 / 873.15, 0.664, 0.002)
N("exanteil", None, "Welcher Anteil einer Wärme bei $600\\,{}^\\circ\\mathrm{C}$ ist Exergie (Umgebung $20\\,{}^\\circ\\mathrm{C}$)? (in %)", x * 100, "\\%",
  "$1 - \\frac{293{,}15}{873{,}15} = 0{,}664$, also rund 66 %. Bei $80\\,{}^\\circ\\mathrm{C}$ wären es nur 17 %.", ref="V12 · Abb. 11")
MC("merksatz", "Welche Aussage ist **falsch**?",
   ["Arbeit ist reine Exergie", "Anergie lässt sich in Exergie umwandeln", "Die innere Energie der Umgebung ist reine Anergie", "Bei irreversiblen Prozessen wird Exergie zu Anergie"], 1,
   "Anergie lässt sich **nicht** in Exergie umwandeln. Bei reversiblen Prozessen geht keine Exergie verloren.", ref="V12 · Kap. 6.5")
MC("umgebung", "Wovon hängen die Anteile von Exergie und Anergie ab?",
   ["nur von der Energieform", "vom Umgebungszustand", "nur von der Masse", "von nichts, sie sind Stoffkonstanten"], 1, None, ref="V12")
E("ex_system", "Exergie eines geschlossenen Systems",
  "Reversibler Weg ins Gleichgewicht: **erst isentrop bis $T_u$, dann isotherm bis $p_u$**.\n"
  "Die Arbeit gegen den Umgebungsdruck ist nicht nutzbar und wird abgezogen.\n"
  "Auch ein System unter Umgebungsdruck oder -temperatur hat Exergie: Die Umgebung kann es zusammendrücken oder erwärmen und dabei Arbeit abgeben.",
  ref="V12 · Kap. 6.3")
FO("ex_strom", "Exergie eines Stoffstroms: $-\\dot{L}_{\\mathrm{ex}} = \\dot{M}\\,[\\;?\\;]$",
   ["$(h_1 - h_u) - T_u\\,(s_1 - s_u) + \\frac{w_1^2}{2} + g z_1$", "$(h_1 - h_u) + T_u\\,(s_1 - s_u)$", "$(u_1 - u_u) - T_u\\,(s_1 - s_u)$", "$(h_1 - h_u)\\left(1 - \\frac{T_u}{T_1}\\right)$"], 0,
   "Bei Stoffströmen steht $h$, weil die Verschiebearbeit mitgerechnet wird.", ref="V12 · Kap. 6.4")
cp = 1004.5; R = 287
dh = cp * (573 - 293); dsx = cp * math.log(573 / 293) - R * math.log(2)
ex = near(dh - 293 * dsx, 142.1e3, 0.002)
N("abgas_e", "Motorabgas (Stoffwerte Luft: $R = 287$, $c_p = 1004{,}5\\,\\mathrm{J/(kg\\,K)}$) mit $2\\,\\mathrm{bar}$ und $573\\,\\mathrm{K}$, Umgebung $1\\,\\mathrm{bar}$ und $293\\,\\mathrm{K}$.",
  "Spezifische Exergie (ohne kinetische und potentielle Energie)? (in kJ/kg)", ex / 1e3, "kJ/kg",
  f"$h_1 - h_u = {de(dh / 1e3, 1)}\\,\\mathrm{{kJ/kg}}$, $s_1 - s_u = c_p \\ln\\frac{{573}}{{293}} - R \\ln 2 = {de(dsx, 1)}\\,\\mathrm{{J/(kg\\,K)}}$\n"
  f"$e = 281{{,}}3 - 293 \\cdot 0{{,}}4748 = {de(ex / 1e3, 1)}\\,\\mathrm{{kJ/kg}}$",
  hint="$e = (h_1 - h_u) - T_u\\,(s_1 - s_u)$ mit $s$ aus $T$ und $p$.", ref="Vorl.-begl. 23")
N("abgas_p", "Gleiches Abgas: spezifische Exergie $142{,}1\\,\\mathrm{kJ/kg}$, Massenstrom $250\\,\\mathrm{kg/h}$.",
  "Exergiestrom? (in kW)", near(250 / 3600 * ex / 1e3, 9.87, 0.003), "kW",
  "$\\dot{L}_{\\mathrm{ex}} = \\frac{250}{3600}\\,\\mathrm{kg/s} \\cdot 142{,}1\\,\\mathrm{kJ/kg} = 9{,}87\\,\\mathrm{kW}$", ref="Vorl.-begl. 23")
FO("exv", "Exergieverlust: $\\dot{E}x_V = \\;?$",
   ["$T_u\\,\\dot{S}_{\\mathrm{irr}}$", "$T\\,\\dot{S}_{\\mathrm{irr}}$", "$\\dot{S}_{\\mathrm{irr}}/T_u$", "$\\dot{Q}\\,T_u/T$"], 0,
   "Immer mit der **Umgebungstemperatur** gewichtet (Gouy-Stodola).", ref="V13 · Kap. 6.6")
Tu = 288.15; Sirr = 380 / Tu - 700 / 1500
exv = near(Tu * Sirr, 245.53, 0.002)
N("wkm_exv", "Heißkörper bei $1500\\,\\mathrm{K}$ liefert $700\\,\\mathrm{kW}$ an eine WKM mit $|P| = 320\\,\\mathrm{kW}$. Die Abwärme geht an die Umgebung mit $15\\,{}^\\circ\\mathrm{C}$.",
  "Exergieverlust? (in kW)", exv, "kW",
  f"$\\dot{{S}}_{{\\mathrm{{irr}}}} = \\frac{{380}}{{288{{,}}15}} - \\frac{{700}}{{1500}} = {de(Sirr * 1000, 1)}\\,\\mathrm{{W/K}}$, $\\dot{{E}}x_V = T_u \\dot{{S}}_{{\\mathrm{{irr}}}} = 245{{,}}5\\,\\mathrm{{kW}}$",
  hint="Erst $|\\dot{Q}_{ab}| = 700 - 320$, dann die Entropiebilanz der stationären Maschine.", ref="GÜ 6 · A17")
FO("zeta", "Exergetischer Wirkungsgrad einer WKM mit Wärmezufuhr bei $T$: $\\zeta = \\;?$",
   ["$\\frac{\\eta_{th}}{1 - T_u/T}$", "$\\eta_{th}\\left(1 - \\frac{T_u}{T}\\right)$", "$1 - \\eta_{th}$", "$\\frac{T_u}{T}\\,\\eta_{th}$"], 0,
   "$\\zeta = |P| / \\dot{L}_{\\mathrm{ex,zu}}$: wie weit die Maschine vom thermodynamischen Ideal entfernt ist.", ref="V13")
N("zeta_zahl", "$100\\,\\mathrm{kJ}$ Wärme bei $600\\,\\mathrm{K}$, Umgebung $300\\,\\mathrm{K}$. Eine reale Maschine gewinnt daraus $30\\,\\mathrm{kJ}$ Arbeit.",
  "Exergetischer Wirkungsgrad $\\zeta$?", 0.6, "",
  "Exergie der Wärme: $100\\,(1 - 300/600) = 50\\,\\mathrm{kJ}$. $\\zeta = 30/50 = 0{,}60$. Die restlichen 20 kJ Exergie gehen verloren.", ref="V13 · Abb. 12")
MC("co2", "$2\\,\\mathrm{kg}$ CO$_2$ bei $0{,}1\\,\\mathrm{bar}$ und $273\\,\\mathrm{K}$, Umgebung $1\\,\\mathrm{bar}$ und $303\\,\\mathrm{K}$. Hat das Gas Exergie?",
   ["Nein, es liegt unter dem Umgebungszustand", "Ja, die Umgebung kann es zusammendrücken und erwärmen und dabei Arbeit abgeben", "Nur wenn es wärmer als die Umgebung ist", "Nur bei $p > p_u$"], 1,
   "Jede Abweichung vom Umgebungszustand ist Arbeitsfähigkeit. Hier rund $640\\,\\mathrm{kJ}$.", ref="Vorl.-begl. 24")
SIM("sim_exergie", "exergie",
    "Erhöhe die Temperatur, bei der die Wärme zur Verfügung steht. Was passiert mit ihrem Exergieanteil?",
    ["steigt", "sinkt", "bleibt gleich", "wird negativ"], 0,
    "Carnot-Faktor $1 - T_u/T$ steigt mit $T$. Wärme nahe Umgebungstemperatur ist fast reine Anergie.", ref="V12")

# =====================================================================================
chapter("k7")
E("nassdampf", "Verdampfen und Kondensieren",
  "Isobare Verdampfung von Wasser: Flüssigkeit erwärmt sich bis zur Siedetemperatur (erste Blase), verdampft im **Nassdampfgebiet** bei konstanter Temperatur (bis zum letzten Tropfen) und wird danach als **überhitzter Dampf** weiter erwärmt.\n"
  "Siedelinie (Index $'$) und Taulinie (Index $''$) treffen sich im **kritischen Punkt K**.",
  img="figs/f_dampf.png", ref="V13 · Kap. 7.1")
MC("index", "Welcher Index kennzeichnet **gesättigten Dampf** (auf der Taulinie)?",
   ["$'$", "$''$", "$^*$", "$_0$"], 1, "Siedende Flüssigkeit: $'$ (Siedelinie), gesättigter Dampf: $''$ (Taulinie).", ref="V13")
F("nassdampf_def", "Was ist **Nassdampf**?",
  "Ein Gemisch aus siedender Flüssigkeit ($'$) und gesättigtem Dampf ($''$) im Gleichgewicht. Druck und Temperatur sind dabei gekoppelt (Dampfdruckkurve).", ref="V13")
FO("dampfgehalt", "Dampfgehalt: $x = \\;?$",
   ["$\\frac{M''}{M' + M''}$", "$\\frac{M'}{M' + M''}$", "$\\frac{M''}{M'}$", "$\\frac{V''}{V' + V''}$"], 0,
   "$x = 0$: siedende Flüssigkeit, $x = 1$: gesättigter Dampf.", ref="V13–V14")
MC("isobare_tv", "Wie verlaufen Isobaren im **Nassdampfgebiet** im T,v-Diagramm?",
   ["steigend", "fallend", "waagrecht", "senkrecht"], 2, "Druck **und** Temperatur bleiben beim Verdampfen konstant.", ref="V13 · Abb. 13")
MC("kritisch", "Wo liegt der **kritische Punkt** von Wasser ungefähr?",
   ["$100\\,{}^\\circ\\mathrm{C}$, $1\\,\\mathrm{bar}$", "$374\\,{}^\\circ\\mathrm{C}$, $221\\,\\mathrm{bar}$", "$0{,}01\\,{}^\\circ\\mathrm{C}$, $6\\,\\mathrm{mbar}$", "$550\\,{}^\\circ\\mathrm{C}$, $100\\,\\mathrm{bar}$"], 1,
   "Oberhalb davon gibt es keine Unterscheidung zwischen flüssig und gasförmig (überkritisches Fluid). $0{,}01\\,{}^\\circ\\mathrm{C}$ ist der Tripelpunkt.", ref="V13")
MC("pt", "Was wird im **p,t-Diagramm** aus Siede- und Taulinie?",
   ["zwei parallele Linien", "die Dampfdruckkurve", "der kritische Punkt", "die Tripellinie"], 1,
   "Sie fallen zur Dampfdruckkurve zusammen, die Tripellinie wird zum Tripelpunkt.", ref="V13")
F("phase", "Was ist eine **Phase**?",
  "Ein homogenes Teilsystem, in dem im Gleichgewicht alle intensiven Größen gleich sind. Im Reinstoff meist ein Aggregatzustand, im Mehrstoffsystem können zwei Phasen denselben Aggregatzustand haben (Öl und Wasser).", ref="V13")
SIM("sim_nassdampf", "nassdampf",
    "Erhöhe den Druck in Richtung kritischer Punkt. Was passiert mit der Verdampfungsenthalpie $h'' - h'$?",
    ["steigt", "sinkt und wird im kritischen Punkt null", "bleibt konstant", "wird negativ"], 1,
    "Siede- und Taulinie laufen im kritischen Punkt zusammen.", ref="V13")

# =====================================================================================
FORMULAS = [
    ("k1", "Kelvin und Celsius", r"T/\mathrm{K} = t/{}^\circ\mathrm{C} + 273{,}15"),
    ("k3", "1. HS, allgemein", r"\frac{\mathrm{d}E}{\mathrm{d}\tau} = \dot{Q} + P + \sum_k \dot{M}_k\left(h_k + \frac{w_k^2}{2} + g z_k\right)"),
    ("k3", "Volumenänderungsarbeit", r"L_{V,12} = -\int_1^2 p\,\mathrm{d}V"),
    ("k3", "Nutzarbeit", r"L_{n,12} = L_{V,12} + p_u\,(V_2 - V_1)"),
    ("k3", "Technische Arbeit", r"L_{t,12} = \int_1^2 V\,\mathrm{d}p + L_{\mathrm{diss},12} + L_{m,12}"),
    ("k3", "Geschlossen, ruhend", r"Q_{12} + L_{12} = U_2 - U_1"),
    ("k3", "Offen, stationär (spezifisch)", r"q_{12} + l_{t,12} = h_2 - h_1 + \frac{w_2^2 - w_1^2}{2} + g\,(z_2 - z_1)"),
    ("k3", "Enthalpie", r"h = u + pv"),
    ("k3", "Adiabate Drossel", r"h_1 = h_2"),
    ("k4", "Ideales Gas", r"pv = RT,\quad R = \frac{R_m}{\tilde M},\quad R_m = 8314\,\frac{\mathrm{J}}{\mathrm{kmol\,K}}"),
    ("k4", "Wärmekapazitäten", r"c_v = \frac{R}{\kappa - 1},\quad c_p = \frac{\kappa R}{\kappa - 1},\quad c_p - c_v = R"),
    ("k4", "Isentropenexponent", r"\kappa = \frac{c_p}{c_v} = \frac{f + 2}{f}"),
    ("k4", "Mittlere Wärmekapazität", r"[c_p]_{t_1}^{t_2} = \frac{[c_p]_0^{t_2}\,t_2 - [c_p]_0^{t_1}\,t_1}{t_2 - t_1}"),
    ("k4", "Polytrope", r"pv^n = \mathrm{konst.},\quad \frac{T_2}{T_1} = \left(\frac{p_2}{p_1}\right)^{\frac{n-1}{n}} = \left(\frac{v_1}{v_2}\right)^{n-1}"),
    ("k4", "Isotherme, Arbeit", r"L_{V,12} = M R T \ln\frac{p_2}{p_1} = -Q_{12}"),
    ("k5", "Gibbs", r"T\,\mathrm{d}s = \mathrm{d}u + p\,\mathrm{d}v = \mathrm{d}h - v\,\mathrm{d}p"),
    ("k5", "Entropiebilanz, geschlossen", r"\mathrm{d}S = \frac{\mathrm{d}Q}{T} + \mathrm{d}S_{\mathrm{irr}},\quad \mathrm{d}S_{\mathrm{irr}} \geq 0"),
    ("k5", "Entropie ideales Gas", r"s_2 - s_1 = c_p \ln\frac{T_2}{T_1} - R \ln\frac{p_2}{p_1} = c_v \ln\frac{T_2}{T_1} + R \ln\frac{v_2}{v_1}"),
    ("k5", "Entropie inkompressibel", r"s_2 - s_1 = c \ln\frac{T_2}{T_1}"),
    ("k5", "Temperaturausgleich", r"\mathrm{d}S_{\mathrm{irr}} = \mathrm{d}Q\left(\frac{1}{T_B} - \frac{1}{T_A}\right)"),
    ("k5", "Wärmekraftmaschine", r"\dot{S}_{\mathrm{irr}} = \frac{|\dot{Q}_{KK}|}{T_{KK}} - \frac{\dot{Q}_{HK}}{T_{HK}} \geq 0,\quad \eta_C = 1 - \frac{T_{KK}}{T_{HK}}"),
    ("k5", "T,s-Fläche", r"\int_1^2 T\,\mathrm{d}s = q_{12} + l_{\mathrm{diss},12}"),
    ("k5", "Isentrope Wirkungsgrade", r"\eta_{s,T} = \frac{h_1 - h_2}{h_1 - h_{2^*}},\quad \eta_{s,V} = \frac{h_{2^*} - h_1}{h_2 - h_1}"),
    ("k6", "Exergie einer Wärme", r"-L_{\mathrm{ex}} = Q\left(1 - \frac{T_u}{T}\right),\quad B = Q\,\frac{T_u}{T}"),
    ("k6", "Exergie eines Stoffstroms", r"-\dot{L}_{\mathrm{ex}} = \dot{M}\left[(h_1 - h_u) - T_u(s_1 - s_u) + \frac{w_1^2}{2} + g z_1\right]"),
    ("k6", "Exergieverlust", r"\dot{E}x_V = T_u\,\dot{S}_{\mathrm{irr}}"),
    ("k6", "Exergetischer Wirkungsgrad", r"\zeta = \frac{|P|}{\dot{L}_{\mathrm{ex,zu}}} = \frac{\eta_{th}}{1 - T_u/T}"),
    ("k7", "Dampfgehalt", r"x = \frac{M''}{M' + M''}"),
]
