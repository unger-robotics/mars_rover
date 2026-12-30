"""Bewegung des Fahrwerks auf der Fahrbahn mit Hindernissen, dazu die Radlasten im Stand.

Liest nur Maße aus netze.json, also aus dem FreeCAD-Modell. Dieselbe Rechnung steht für die Simulation in
Vorlagen/kinematik.js; rover_test.py vergleicht beide.

Vorzeichen: Drehungen rechtshändig. Um y ist positiv „Nase nach unten“, um x ist positiv „linke Seite oben“.
Annahmen: Räder rollen ohne Schlupf und berühren die Fahrbahn in ihrer Mittelebene. Radlasten nur aus Gewicht,
nur senkrecht, ohne Antriebs- und Seitenkräfte. Der Gang der Gelenke ist nicht begrenzt. Alle Winkel zählen ab dem
Stand auf ebener Fahrbahn; dort ist das Chassis schon um „nick“ geneigt. Der Balken dreht hier um die Hochachse
des Rovers statt um seine um „nick“ geneigte Schraube, das verschiebt seine Enden um weniger als 0,3 mm.
"""
from math import asin, cos, degrees, hypot, sin, sqrt

SEITEN = {"L": 1.0, "R": -1.0}


def ry(a, x, z):
    return x * cos(a) + z * sin(a), -x * sin(a) + z * cos(a)


class Fahrwerk:
    def __init__(self, daten):
        self.M, self.L, self.G = daten["masse"], daten["lage"], daten["glieder"]
        M, L = self.M, self.L
        self.r, self.zO = M["rad_d"] / 2, L["z_dreh"]
        self.hinten = (L["x_hinten"], L["z_achse"] - L["z_dreh"])
        self.gelenk = (L["x_gelenk"], L["dz_gelenk"])
        self.vorn, self.mitte = (L["halbbasis"], -L["gelenk_h"]), (-L["halbbasis"], -L["gelenk_h"])
        self.yv, self.yh = L["y_rad_v"], L["y_rad_h"]
        self.steine = {"L": (M["stein_x1"], M["stein_x3"]), "R": (M["stein_x2"], M["stein_x3"])}

    # ---------------------------------------------------------------- Fahrbahn
    def bahn(self, x, seite):
        """Höhe der Radachse über der Fahrbahn und Steigung, wenn die Achse bei x steht."""
        h, st = self.r, 0.0
        rr = self.M["stein_r"] + self.r
        for xo in self.steine[seite]:
            d = x - xo
            if abs(d) < rr:
                w = sqrt(rr * rr - d * d)
                if self.M["stein_h"] - self.M["stein_r"] + w > h:
                    h, st = self.M["stein_h"] - self.M["stein_r"] + w, -d / w
        return h, st

    # ---------------------------------------------------------------- Stellung einer Seite
    def seite(self, X, s, phi, start):
        """Höhe der Rocker-Achse (in der Ebene der Vorderräder), Rocker- und Bogie-Winkel aus drei Radkontakten."""
        c, versatz = cos(phi), -SEITEN[s] * sin(phi) * (self.yv - self.yh)
        u = list(start)

        def rest(u):
            z, a, g = u
            gx, gz = ry(a, *self.gelenk)
            punkte = [(gx + q[0], gz + q[1], g, q) for q in (ry(g, *self.vorn), ry(g, *self.mitte))]
            hx, hz = ry(a, *self.hinten)
            f, J = [], []
            for px, pz, _, (qx, qz) in punkte:
                h, st = self.bahn(X + px, s)
                f.append(z + c * pz - h)
                J.append([1.0, -c * gx - st * gz, -c * qx - st * qz])
            h, st = self.bahn(X + hx, s)
            f.append(z + c * hz + versatz - h)
            J.append([1.0, -c * hx - st * hz, 0.0])
            return f, J
        f, J = rest(u)
        for _ in range(60):
            n = max(map(abs, f))
            if n < 1e-10:
                return u
            d = loese(J, [-w for w in f])
            t = 1.0
            while True:
                v = [a + t * b for a, b in zip(u, d)]
                f2, J2 = rest(v)
                if max(map(abs, f2)) < n or t < 1e-3:
                    break
                t /= 2
            u, f, J = v, f2, J2
        raise ArithmeticError(f"Stellung bei X = {X:.1f} mm nicht gefunden, Rest {n:.2e} mm")

    # ---------------------------------------------------------------- ganzer Rover
    def stellung(self, X, vorher=None):
        """Alle Winkel (rad) und Radmitten (mm), wenn die Rocker-Achse bei X steht."""
        p = vorher["u"] if vorher else {s: [self.zO, 0.0, 0.0] for s in SEITEN}
        phi = vorher["rollen"] if vorher else 0.0
        for _ in range(40):
            p = {s: self.seite(X, s, phi, p[s]) for s in SEITEN}
            neu = asin((p["L"][0] - p["R"][0]) / (2 * self.yv))
            fertig, phi = abs(neu - phi) < 1e-12, neu
            if fertig:
                break
        zC = (p["L"][0] + p["R"][0]) / 2
        aL, aR = p["L"][1], p["R"][1]
        theta, delta = (aL + aR) / 2, (aL - aR) / 2
        hk = self.L["z_koppel"] - self.zO
        psi = -asin(hk * sin(delta) / (self.M["balken_l"] / 2))
        st = {"X": X, "z": zC, "rollen": phi, "nicken": theta, "u": p, "rocker": {"L": aL, "R": aR}, "bogie": {s: p[s][2] for s in SEITEN}, "balken": psi, "koppel_x": {"L": hk * sin(delta), "R": -hk * sin(delta)}}
        st["raeder"] = {}
        for s, vz in SEITEN.items():
            gx, gz = ry(p[s][1], *self.gelenk)
            for n, (qx, qz), y in (("V", ry(p[s][2], *self.vorn), self.yv), ("M", ry(p[s][2], *self.mitte), self.yv)):
                st["raeder"][n + s] = self.welt(st, gx + qx, vz * y, gz + qz)
            hx, hz = ry(p[s][1], *self.hinten)
            st["raeder"]["H" + s] = self.welt(st, hx, vz * self.yh, hz)
        return st

    @staticmethod
    def welt(st, x, y, z):
        """Punkt relativ zur Mitte der Rocker-Achse, mit dem Wankwinkel gedreht, in Weltkoordinaten."""
        c, s = cos(st["rollen"]), sin(st["rollen"])
        return [st["X"] + x, y * c - z * s, st["z"] + y * s + z * c]

    # ---------------------------------------------------------------- Lage der Glieder für Film und Simulation
    def glieder(self, st, rollweg):
        """Je Glied: Drehpunkt in Ruhe, Drehpunkt jetzt, Drehungen (um x, um y, um z) in rad; Reihenfolge Rx · Ry · Rz."""
        L, phi, null = self.L, st["rollen"], (0.0, 0.0, self.zO)
        jetzt = [st["X"], 0.0, st["z"]]
        aus = {"Chassis": (null, jetzt, (phi, st["nicken"], 0.0))}
        bx, bz = ry(st["nicken"], L["x_balken"], L["z_balken"] - self.zO)
        aus["Balken"] = ((L["x_balken"], 0.0, L["z_balken"]), self.welt(st, bx, 0.0, bz), (phi, st["nicken"], st["balken"]))
        for s in SEITEN:
            a, g = st["rocker"][s], st["bogie"][s]
            aus["Rocker_" + s] = (null, jetzt, (phi, a, 0.0))
            gx, gz = ry(a, *self.gelenk)
            aus["Bogie_" + s] = ((L["x_gelenk"], 0.0, L["z_gelenk"]), self.welt(st, gx, 0.0, gz), (phi, g, 0.0))
            kx, kz = ry(st["nicken"], st["koppel_x"][s], 0.0)
            aus["Koppel_" + s] = (null, self.welt(st, kx, 0.0, kz), (phi, st["nicken"], 0.0))
            for n, x, y in (("V", "x_vorn", self.yv), ("M", "x_mitte", self.yv), ("H", "x_hinten", self.yh)):
                aus[f"Rad_{n}{s}"] = ((L[x], SEITEN[s] * y, L["z_achse"]), st["raeder"][n + s], (phi, rollweg[n + s] / self.r, 0.0))
        return aus

    # ---------------------------------------------------------------- Radlasten
    def radlasten(self, st, masse_kg=None):
        """Senkrechte Radkräfte in N. Fehlende Masse gegenüber den Einzelteilen sitzt im Schwerpunkt des Chassis."""
        teile = {k: dict(v) for k, v in self.G.items()}
        gesamt = 1000 * (masse_kg or self.M["masse_ges"])
        teile["Chassis"]["g"] += gesamt - sum(v["g"] for v in teile.values())
        lage = self.glieder(st, {n: 0.0 for n in st["raeder"]})
        W, ort = {}, {}
        for k, v in teile.items():
            p0, p, (phi, a, _) = lage[k]
            dx, dz = ry(a, v["ort"][0] - p0[0], v["ort"][2] - p0[2])
            y = v["ort"][1] - p0[1]
            W[k], ort[k] = v["g"] * 9.81e-3, (p[0] + dx, p[1] + y * cos(phi) - dz * sin(phi))
        namen = ["VL", "ML", "HL", "VR", "MR", "HR"]
        R, xP = st["raeder"], st["X"]
        A, b = [], []
        kipp = W["Chassis"] * (ort["Chassis"][0] - xP) + W["Balken"] * (ort["Balken"][0] - xP)
        for s in SEITEN:
            xG = lage["Bogie_" + s][1][0]
            eigen = [f"Rad_V{s}", f"Rad_M{s}", "Bogie_" + s]
            A.append([(R[n][0] - xG) if n in ("V" + s, "M" + s) else 0.0 for n in namen])                # Bogie um sein Gelenk
            b.append(sum(W[k] * (ort[k][0] - xG) for k in eigen))
            A.append([(R[n][0] - xP) if n[1] == s else 0.0 for n in namen])                             # Seite um die Rocker-Achse, halbes Kippmoment des Chassis über den Balken
            b.append(sum(W[k] * (ort[k][0] - xP) for k in [*eigen, f"Rad_H{s}", "Rocker_" + s, "Koppel_" + s]) + kipp / 2)
        A.append([1.0] * 6)
        b.append(sum(W.values()))
        A.append([R[n][1] for n in namen])
        b.append(sum(W[k] * ort[k][1] for k in W))
        return dict(zip(namen, loese(A, b)))


def loese(A, b):
    """Lineares Gleichungssystem nach Gauß mit Spaltenpivot."""
    n = len(b)
    m = [list(z) + [w] for z, w in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(m[k][i]))
        m[i], m[p] = m[p], m[i]
        for k in range(i + 1, n):
            f = m[k][i] / m[i][i]
            for j in range(i, n + 1):
                m[k][j] -= f * m[i][j]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (m[i][n] - sum(m[i][j] * x[j] for j in range(i + 1, n))) / m[i][i]
    return x


def fahrt(daten, X0, X1, schritt=1.0):
    """Rechnet die Fahrt in Schritten und führt den Rollweg jedes Rades mit. Liefert [(X, Stellung, Rollweg)]."""
    f, aus, st, weg = Fahrwerk(daten), [], None, None
    n = max(1, round((X1 - X0) / schritt))
    for i in range(n + 1):
        neu = f.stellung(X0 + (X1 - X0) * i / n, st)
        weg = {k: 0.0 for k in neu["raeder"]} if st is None else {k: weg[k] + hypot(p[0] - st["raeder"][k][0], p[1] - st["raeder"][k][1], p[2] - st["raeder"][k][2]) for k, p in neu["raeder"].items()}
        st = neu
        aus.append((neu["X"], neu, dict(weg)))
    return f, aus


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path
    daten = json.loads((Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("netze.json")).read_text(encoding="utf-8"))
    f, weg = fahrt(daten, 0.0, 1300.0)
    print(json.dumps([{"X": X, "z": st["z"], "rollen": degrees(st["rollen"]), "nicken": degrees(st["nicken"]), "rocker": {s: degrees(w) for s, w in st["rocker"].items()},
                       "bogie": {s: degrees(w) for s, w in st["bogie"].items()}, "balken": degrees(st["balken"]), "weg": rw, "last": f.radlasten(st)} for X, st, rw in weg[::10]]))
