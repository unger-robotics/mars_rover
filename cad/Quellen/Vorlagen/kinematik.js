/* Bewegung des Fahrwerks und Radlasten im Stand. Dieselbe Rechnung wie Quellen/rover_kinematik.py, unabhängig geschrieben.
   Drehungen rechtshändig: um y positiv = Nase nach unten, um x positiv = linke Seite oben. Maße in mm, Kräfte in N. */
const Fahrwerk = (() => {
  const VZ = { L: 1, R: -1 }, RAEDER = ["VL", "ML", "HL", "VR", "MR", "HR"];
  const ry = (a, [x, z]) => [x * Math.cos(a) + z * Math.sin(a), z * Math.cos(a) - x * Math.sin(a)];
  function loese(A, b) {
    const n = b.length, m = A.map((z, i) => [...z, b[i]]);
    for (let i = 0; i < n; i++) {
      let p = i; for (let k = i + 1; k < n; k++) if (Math.abs(m[k][i]) > Math.abs(m[p][i])) p = k;
      [m[i], m[p]] = [m[p], m[i]];
      for (let k = i + 1; k < n; k++) { const f = m[k][i] / m[i][i]; for (let j = i; j <= n; j++) m[k][j] -= f * m[i][j]; }
    }
    const x = Array(n).fill(0);
    for (let i = n - 1; i >= 0; i--) { let s = m[i][n]; for (let j = i + 1; j < n; j++) s -= m[i][j] * x[j]; x[i] = s / m[i][i]; }
    return x;
  }
  return class {
    constructor(D) {
      const L = D.lage, M = D.masse; Object.assign(this, { M, L, glieder: D.glieder, r: M.rad_d / 2, z0: L.z_dreh });
      this.steinH = M.stein_h;
      this.q = { V: [L.halbbasis, -L.gelenk_h], M: [-L.halbbasis, -L.gelenk_h], H: [L.x_hinten, L.z_achse - L.z_dreh], G: [L.x_gelenk, L.dz_gelenk] };
      this.steine = { L: [M.stein_x1, M.stein_x3], R: [M.stein_x2, M.stein_x3] };
    }
    /* Höhe und Steigung der Bahn, auf der eine Radachse läuft */
    bahn(x, s) {
      const zo = this.steinH - this.M.stein_r, rr = this.M.stein_r + this.r; let h = this.r, st = 0;
      for (const xo of this.steine[s]) { const d = x - xo; if (Math.abs(d) < rr) { const w = Math.sqrt(rr * rr - d * d); if (zo + w > h) { h = zo + w; st = -d / w; } } }
      return [h, st];
    }
    rest([z, a, g], X, s, phi) {
      const c = Math.cos(phi), G = ry(a, this.q.G), V = ry(g, this.q.V), Mi = ry(g, this.q.M), H = ry(a, this.q.H), f = [], J = [];
      for (const [arm, q] of [[G, V], [G, Mi]]) { const [h, st] = this.bahn(X + arm[0] + q[0], s); f.push(z + c * (arm[1] + q[1]) - h); J.push([1, -c * arm[0] - st * arm[1], -c * q[0] - st * q[1]]); }
      const [h, st] = this.bahn(X + H[0], s); f.push(z + c * H[1] - VZ[s] * Math.sin(phi) * (this.L.y_rad_v - this.L.y_rad_h) - h); J.push([1, -c * H[0] - st * H[1], 0]);
      return [f, J];
    }
    seite(X, s, phi, start) {
      let u = start, [f, J] = this.rest(u, X, s, phi); const groesst = v => Math.max(...v.map(Math.abs));
      for (let i = 0; i < 60; i++) {
        const n = groesst(f); if (n < 1e-10) return u;
        const d = loese(J, f.map(w => -w)); let t = 1, v, neu;
        for (;;) { v = u.map((w, k) => w + t * d[k]); neu = this.rest(v, X, s, phi); if (groesst(neu[0]) < n || t < 1e-3) break; t /= 2; }
        u = v; [f, J] = neu;
      }
      throw new Error("Stellung bei X = " + X.toFixed(1) + " mm nicht gefunden");
    }
    stellung(X, vorher) {
      let u = vorher ? vorher.u : { L: [this.z0, 0, 0], R: [this.z0, 0, 0] }, phi = vorher ? vorher.rollen : 0;
      for (let i = 0; i < 40; i++) {
        u = { L: this.seite(X, "L", phi, u.L), R: this.seite(X, "R", phi, u.R) };
        const neu = Math.asin((u.L[0] - u.R[0]) / (2 * this.L.y_rad_v)), fertig = Math.abs(neu - phi) < 1e-12; phi = neu; if (fertig) break;
      }
      const nicken = (u.L[1] + u.R[1]) / 2, delta = (u.L[1] - u.R[1]) / 2, hk = this.L.z_koppel - this.z0, kx = hk * Math.sin(delta);
      const st = { X, z: (u.L[0] + u.R[0]) / 2, rollen: phi, nicken, u, balken: -Math.asin(kx / (this.M.balken_l / 2)), koppel: { L: kx, R: -kx }, raeder: {} };
      for (const s of ["L", "R"]) {
        const G = ry(u[s][1], this.q.G), y = VZ[s];
        for (const n of ["V", "M"]) { const q = ry(u[s][2], this.q[n]); st.raeder[n + s] = this.welt(st, G[0] + q[0], y * this.L.y_rad_v, G[1] + q[1]); }
        const H = ry(u[s][1], this.q.H); st.raeder["H" + s] = this.welt(st, H[0], y * this.L.y_rad_h, H[1]);
      }
      return st;
    }
    welt(st, x, y, z) { const c = Math.cos(st.rollen), s = Math.sin(st.rollen); return [st.X + x, y * c - z * s, st.z + y * s + z * c]; }
    /* je Glied: Drehpunkt in Ruhe, Drehpunkt jetzt, Winkel um x, y, z (Reihenfolge Rx · Ry · Rz) */
    lagen(st, weg) {
      const L = this.L, p = st.rollen, th = st.nicken, null_ = [0, 0, this.z0], jetzt = [st.X, 0, st.z], b = ry(th, [L.x_balken, L.z_balken - this.z0]);
      const aus = { Chassis: [null_, jetzt, [p, th, 0]], Balken: [[L.x_balken, 0, L.z_balken], this.welt(st, b[0], 0, b[1]), [p, th, st.balken]] };
      for (const s of ["L", "R"]) {
        const [, a, g] = st.u[s], G = ry(a, this.q.G), k = ry(th, [st.koppel[s], 0]);
        aus["Rocker_" + s] = [null_, jetzt, [p, a, 0]]; aus["Bogie_" + s] = [[L.x_gelenk, 0, L.z_gelenk], this.welt(st, G[0], 0, G[1]), [p, g, 0]]; aus["Koppel_" + s] = [null_, this.welt(st, k[0], 0, k[1]), [p, th, 0]];
        for (const [n, x, y] of [["V", L.x_vorn, L.y_rad_v], ["M", L.x_mitte, L.y_rad_v], ["H", L.x_hinten, L.y_rad_h]]) aus["Rad_" + n + s] = [[x, VZ[s] * y, L.z_achse], st.raeder[n + s], [p, weg[n + s] / this.r, 0]];
      }
      return aus;
    }
    /* senkrechte Radkräfte: Momente je Bogie und je Seite, Summe, Rollen */
    radlasten(st, masse) {
      const lage = this.lagen(st, { VL: 0, ML: 0, HL: 0, VR: 0, MR: 0, HR: 0 }), W = {}, ort = {}, summe = Object.values(this.glieder).reduce((s, v) => s + v.g, 0);
      for (const [k, v] of Object.entries(this.glieder)) {
        const [p0, p, [phi, a]] = lage[k], d = ry(a, [v.ort[0] - p0[0], v.ort[2] - p0[2]]), y = v.ort[1] - p0[1];
        W[k] = (v.g + (k === "Chassis" ? 1000 * masse - summe : 0)) * 9.81e-3; ort[k] = [p[0] + d[0], p[1] + y * Math.cos(phi) - d[1] * Math.sin(phi)];
      }
      const R = st.raeder, A = [], b = [], moment = (k, x) => W[k] * (ort[k][0] - x), kipp = moment("Chassis", st.X) + moment("Balken", st.X);
      for (const s of ["L", "R"]) {
        const xG = lage["Bogie_" + s][1][0], eigen = ["Rad_V" + s, "Rad_M" + s, "Bogie_" + s];
        A.push(RAEDER.map(n => n === "V" + s || n === "M" + s ? R[n][0] - xG : 0)); b.push(eigen.reduce((q, k) => q + moment(k, xG), 0));
        A.push(RAEDER.map(n => n[1] === s ? R[n][0] - st.X : 0)); b.push([...eigen, "Rad_H" + s, "Rocker_" + s, "Koppel_" + s].reduce((q, k) => q + moment(k, st.X), 0) + kipp / 2);
      }
      A.push(RAEDER.map(() => 1)); b.push(Object.values(W).reduce((s, w) => s + w, 0));
      A.push(RAEDER.map(n => R[n][1])); b.push(Object.keys(W).reduce((s, k) => s + W[k] * ort[k][1], 0));
      const F = loese(A, b); return Object.fromEntries(RAEDER.map((n, i) => [n, F[i]]));
    }
  };
})();
