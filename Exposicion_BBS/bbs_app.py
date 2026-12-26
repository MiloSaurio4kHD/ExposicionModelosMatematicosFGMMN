"""Generador Blum Blum Shub con pruebas de medias, varianza, Kolmogorov-Smirnov
y corridas arriba y abajo.

Modelos Matemáticos y Simulación · UTEQ · 5.º Software B
Solo usa la biblioteca estándar de Python (3.8 o superior).
Abrir: doble clic en Abrir_BBS.bat (Windows) o  python3 bbs_app.py
"""
import ctypes
import math
import sys
import tkinter as tk
from itertools import count
from tkinter import messagebox, ttk

Z = 1.96              # normal estándar, alfa = 0,05 (dos colas)
MAX_N = 10_000        # la tabla sigue siendo fluida
MAX_PRIMO = 10**12    # la división por tentativa sigue siendo instantánea

# Valor crítico D(0,05; n) de Kolmogorov-Smirnov, n = 1..35
KS_05 = (
    0.975, 0.842, 0.708, 0.624, 0.563, 0.519, 0.483, 0.454, 0.430, 0.409,
    0.391, 0.375, 0.361, 0.349, 0.338, 0.327, 0.318, 0.309, 0.301, 0.294,
    0.287, 0.281, 0.275, 0.269, 0.264, 0.259, 0.254, 0.250, 0.246, 0.242,
    0.238, 0.234, 0.231, 0.227, 0.224,
)

EJEMPLOS = {
    "no_rechaza": (1019, 2039, 13, 100),
    "rechaza": (11, 23, 3, 50),
}


# ============================ Lógica (sin interfaz) ============================
def es_primo(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    return all(n % d for d in range(3, math.isqrt(n) + 1, 2))


def cercanos(v):
    """Primos congruentes con 3 módulo 4 más próximos a v: uno menor y uno mayor."""
    def sirve(k):
        return k % 4 == 3 and es_primo(k)
    menor = next((k for k in range(v - 1, 2, -1) if sirve(k)), None)
    mayor = next(k for k in count(max(v + 1, 3)) if sirve(k))
    return [k for k in (menor, mayor) if k]


def validar(p, q, s, n):
    """Lista de errores; vacía si los parámetros son válidos."""
    errores = []
    for nombre, v in (("p", p), ("q", q)):
        if v > MAX_PRIMO:
            errores.append(f"{nombre} es demasiado grande (máximo 10^12).")
        elif not es_primo(v) or v % 4 != 3:
            motivo = "no deja residuo 3 al dividirlo para 4" if es_primo(v) else "no es primo"
            opciones = " o ".join(map(str, cercanos(v)))
            errores.append(f"{nombre} = {v} {motivo}. Pruebe con {opciones}.")
    if p == q:
        errores.append("p y q deben ser distintos.")
    if not errores:
        m = p * q
        if math.gcd(s, m) != 1:
            errores.append(f"La semilla s = {s} comparte factores con M = {m}. Elija otra.")
        elif s * s % m == 1:
            errores.append("Con esa semilla X0 = 1 y la secuencia queda fija. Elija otra.")
    if not 2 <= n <= MAX_N:
        errores.append(f"n debe estar entre 2 y {MAX_N}.")
    return errores


def generar_bbs(p, q, s, n):
    """X0 = s² mod M;  Xi = X(i-1)² mod M;  ri = Xi / M."""
    m = p * q
    x0 = x = s * s % m
    xs = []
    for _ in range(n):
        x = x * x % m
        xs.append(x)
    return m, x0, xs, [v / m for v in xs]


def periodo(x0, xs):
    """Longitud del ciclo si la secuencia se repite dentro de los n valores."""
    visto = {x0: 0}
    for i, x in enumerate(xs, 1):
        if x in visto:
            return i - visto[x]
        visto[x] = i
    return None


def chi2_cdf(x, gl):
    """Gamma incompleta regularizada P(gl/2, x/2), por serie."""
    a, z = gl / 2, x / 2
    if z <= 0:
        return 0.0
    termino = suma = 1 / a
    i = 0
    while termino > suma * 1e-15:
        i += 1
        termino *= z / (a + i)
        suma += termino
    return suma * math.exp(a * math.log(z) - z - math.lgamma(a))


def chi2_inv(prob, gl):
    """Igual que INV.CHICUAD de Excel (área a la izquierda), por bisección."""
    lo, hi = 0.0, gl + 10 * math.sqrt(2 * gl) + 10
    for _ in range(80):
        medio = (lo + hi) / 2
        lo, hi = (medio, hi) if chi2_cdf(medio, gl) < prob else (lo, medio)
    return hi


def prueba_medias(r):
    n = len(r)
    media = sum(r) / n
    margen = Z / math.sqrt(12 * n)
    li, ls = 0.5 - margen, 0.5 + margen
    return dict(media=media, li=li, ls=ls, rechaza=not li <= media <= ls)


def prueba_varianza(r):
    n = len(r)
    media = sum(r) / n
    var = sum((v - media) ** 2 for v in r) / (n - 1)
    li = chi2_inv(0.025, n - 1) / (12 * (n - 1))
    ls = chi2_inv(0.975, n - 1) / (12 * (n - 1))
    return dict(var=var, li=li, ls=ls, rechaza=not li <= var <= ls)


def prueba_ks(r):
    n = len(r)
    filas = [(i, v, i / n - v, v - (i - 1) / n) for i, v in enumerate(sorted(r), 1)]
    d_mas = max(f[2] for f in filas)
    d_menos = max(f[3] for f in filas)
    d = max(d_mas, d_menos)
    critico = KS_05[n - 1] if n <= 35 else 1.36 / math.sqrt(n)
    return dict(filas=filas, d_mas=d_mas, d_menos=d_menos, d=d,
                critico=critico, rechaza=d > critico)


def prueba_corridas(r):
    n = len(r)
    signos = "".join("+" if b > a else "-" for a, b in zip(r, r[1:]))
    c0 = 1 + sum(a != b for a, b in zip(signos, signos[1:]))
    mu = (2 * n - 1) / 3
    var = (16 * n - 29) / 90
    z0 = (c0 - mu) / math.sqrt(var)
    return dict(signos=signos, c0=c0, mu=mu, var=var, z0=z0, rechaza=abs(z0) > Z)


def agrupar(signos):
    """'++--+' -> '++ | -- | +'"""
    grupos = []
    for c in signos:
        if grupos and grupos[-1][0] == c:
            grupos[-1] += c
        else:
            grupos.append(c)
    return " | ".join(grupos)


def f(v, d=4):
    return f"{v:.{d}f}".replace(".", ",")


def ubicacion(v, li, ls):
    donde = "dentro" if li <= v <= ls else "fuera"
    return f"{f(v)} está {donde} de [{f(li)} ; {f(ls)}]"


def veredicto(rechaza):
    return "SE RECHAZA H0" if rechaza else "NO SE RECHAZA H0"


# ================================= Interfaz ====================================
VERDE, ORO, FONDO, OSCURO, ROJO = "#2A4D3C", "#B39A63", "#F7F6F2", "#232727", "#A23B3B"

AYUDA = """1. Pulse un ejemplo o escriba p, q, la semilla s y n.
2. Pulse «Generar y probar» o la tecla Enter.
3. Mire los cuatro recuadros: verde, no se rechaza H0; rojo, se rechaza H0.
4. Abra las pestañas 1 a 4 para ver la tabla, los cálculos y los gráficos.

Qué valores usar
• p y q: primos distintos que dejan residuo 3 al dividirlos para 4.
   Por ejemplo: 7, 11, 19, 23, 31, 43, 47, 499, 503, 1019, 2039.
• s: un entero que no comparta factores con p ni con q.
• n: cuántos números generar, de 2 a 10 000.

Con primos pequeños la secuencia se repite pronto y el programa lo avisa."""


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Blum Blum Shub · Kolmogorov-Smirnov · Corridas arriba y abajo")
        self.escala = self.winfo_fpixels("1i") / 96      # 1,25 si Windows amplía al 125 %
        ancho = min(self.px(1180), self.winfo_screenwidth() - 20)
        alto = min(self.px(760), self.winfo_screenheight() - 90)
        self.geometry(f"{ancho}x{alto}+10+5")
        self.minsize(min(self.px(980), ancho), min(self.px(600), alto))
        if sys.platform == "win32":
            self.state("zoomed")
        self.configure(bg=FONDO)
        self.r = []
        self.ks = None
        self._estilos()
        self._cabecera()
        self._parametros()
        self._resumen()
        self._pestanas()
        self.bind("<Return>", lambda _e: self.ejecutar())
        self.bind("<F1>", lambda _e: self.ayuda())
        self.cargar("no_rechaza")

    def px(self, v):
        return round(v * self.escala)

    # ---------- construcción ----------
    def _estilos(self):
        e = ttk.Style(self)
        e.theme_use("clam")
        e.configure(".", background=FONDO, font=("Segoe UI", 10))
        e.configure("Treeview", rowheight=self.px(24), fieldbackground="white", background="white")
        e.configure("Treeview.Heading", background=VERDE, foreground="white",
                    font=("Segoe UI", 10, "bold"))
        e.map("Treeview.Heading", background=[("active", VERDE)])
        e.configure("TNotebook.Tab", padding=(16, 6), font=("Segoe UI", 10, "bold"))
        e.map("TNotebook.Tab", background=[("selected", ORO)], foreground=[("selected", "white")])
        e.configure("TButton", padding=(10, 5))
        e.configure("Principal.TButton", background=VERDE, foreground="white",
                    font=("Segoe UI", 10, "bold"))
        e.map("Principal.TButton", background=[("active", ORO)])

    def _cabecera(self):
        barra = tk.Frame(self, bg=VERDE)
        barra.pack(fill="x")
        tk.Label(barra, text="Generador Blum Blum Shub", bg=VERDE, fg="white",
                 font=("Segoe UI", 18, "bold")).pack(side="left", padx=16, pady=10)
        ttk.Button(barra, text="¿Cómo se usa?", command=self.ayuda).pack(side="right", padx=(0, 16))
        tk.Label(barra, text="Modelos Matemáticos y Simulación · UTEQ", bg=VERDE, fg=ORO,
                 font=("Segoe UI", 10, "bold")).pack(side="right", padx=16)

    def _parametros(self):
        caja = ttk.Frame(self, padding=(16, 10, 16, 0))
        caja.pack(fill="x")
        self.entradas = {}
        for clave, texto in (("p", "p"), ("q", "q"), ("s", "Semilla s"), ("n", "n")):
            ttk.Label(caja, text=texto).pack(side="left")
            campo = ttk.Entry(caja, width=8)
            campo.pack(side="left", padx=(4, 10))
            self.entradas[clave] = campo
        ttk.Button(caja, text="Generar y probar", style="Principal.TButton",
                   command=self.ejecutar).pack(side="left", padx=4)
        ttk.Button(caja, text="Ejemplo: no se rechaza",
                   command=lambda: self.cargar("no_rechaza")).pack(side="left", padx=4)
        ttk.Button(caja, text="Ejemplo: se rechaza",
                   command=lambda: self.cargar("rechaza")).pack(side="left", padx=4)
        self.info = ttk.Label(self, padding=(16, 6), font=("Consolas", 10))
        self.info.pack(fill="x")

    def _resumen(self):
        caja = ttk.Frame(self, padding=(16, 0, 16, 8))
        caja.pack(fill="x")
        self.chips = {}
        for i, (clave, titulo) in enumerate((("medias", "Medias"), ("varianza", "Varianza"),
                                              ("ks", "Uniformidad (K-S)"),
                                              ("corridas", "Independencia (corridas)"))):
            chip = tk.Label(caja, fg="white", bg=ORO, font=("Segoe UI", 11, "bold"),
                            pady=8, text=titulo)
            chip.grid(row=0, column=i, sticky="ew", padx=4)
            caja.columnconfigure(i, weight=1, uniform="chip")
            self.chips[clave] = (chip, titulo)

    def _tabla(self, padre, columnas, anchos):
        marco = ttk.Frame(padre)
        tabla = ttk.Treeview(marco, columns=columnas, show="headings")
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        for col, ancho in zip(columnas, anchos):
            tabla.heading(col, text=col)
            tabla.column(col, width=self.px(ancho), anchor="center")
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return marco, tabla

    def _texto(self, padre, alto):
        return tk.Text(padre, height=alto, bg=OSCURO, fg="#EDEDED", font=("Consolas", 11),
                       relief="flat", padx=14, pady=12, wrap="word")

    def _pestanas(self):
        libro = ttk.Notebook(self)
        libro.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        marco, self.t_xr = self._tabla(libro, ("i", "Operación", "Xi", "ri = Xi / M", "Bit"),
                                       (60, 260, 180, 180, 70))
        libro.add(marco, text="1. Tabla X y r")

        self.txt_mv = self._texto(libro, 10)
        libro.add(self.txt_mv, text="2. Medias y varianza")

        pag = ttk.Frame(libro, padding=6)
        self.txt_ks = self._texto(pag, 5)
        self.txt_ks.pack(side="bottom", fill="x", pady=(6, 0))
        marco, self.t_ks = self._tabla(pag, ("i", "r ordenado", "D+", "D-"), (50, 110, 90, 90))
        marco.pack(side="left", fill="y")
        self.g_ks = tk.Canvas(pag, bg="white", highlightthickness=0)
        self.g_ks.pack(side="left", fill="both", expand=True, padx=(8, 0))
        self.g_ks.bind("<Configure>", lambda _e: self._dibujar_ks())
        libro.add(pag, text="3. Kolmogorov-Smirnov")

        pag = ttk.Frame(libro, padding=6)
        self.txt_co = self._texto(pag, 11)
        self.txt_co.pack(side="bottom", fill="x", pady=(6, 0))
        self.g_co = tk.Canvas(pag, bg="white", highlightthickness=0)
        self.g_co.pack(fill="both", expand=True)
        self.g_co.bind("<Configure>", lambda _e: self._dibujar_corridas())
        libro.add(pag, text="4. Corridas arriba y abajo")

    # ---------- acciones ----------
    def ayuda(self):
        messagebox.showinfo("Cómo usar la aplicación", AYUDA)

    def cargar(self, nombre):
        for campo, valor in zip(self.entradas.values(), EJEMPLOS[nombre]):
            campo.delete(0, "end")
            campo.insert(0, str(valor))
        self.ejecutar()

    def ejecutar(self):
        try:
            p, q, s, n = (int(c.get().strip()) for c in self.entradas.values())
        except ValueError:
            messagebox.showerror("Datos no válidos", "p, q, s y n deben ser números enteros.")
            return
        errores = validar(p, q, s, n)
        if errores:
            messagebox.showerror("Revise los parámetros", "\n".join(errores))
            return

        m, x0, xs, self.r = generar_bbs(p, q, s, n)
        ciclo = periodo(x0, xs)
        aviso = f"   ⚠ La secuencia se repite cada {ciclo} valores" if ciclo else ""
        if n < 20:
            aviso += "   ⚠ Con n < 20 la prueba de corridas no es confiable"
        self.info.config(text=f"M = p·q = {m}    X0 = s² mod M = {x0}{aviso}",
                         foreground=ROJO if aviso else VERDE)

        self.t_xr.delete(*self.t_xr.get_children())
        anterior = x0
        for i, (x, ri) in enumerate(zip(xs, self.r), 1):
            self.t_xr.insert("", "end", values=(i, f"{anterior}² mod {m}", x, f(ri), x & 1))
            anterior = x

        me, va = prueba_medias(self.r), prueba_varianza(self.r)
        self.ks, co = prueba_ks(self.r), prueba_corridas(self.r)
        for clave, res in (("medias", me), ("varianza", va), ("ks", self.ks), ("corridas", co)):
            chip, titulo = self.chips[clave]
            chip.config(text=f"{titulo}\n{veredicto(res['rechaza'])}",
                        bg=ROJO if res["rechaza"] else VERDE)

        self._escribir(self.txt_mv, f"""PRUEBA DE MEDIAS      H0: la media de los r es 0,5

  media = suma / n = {f(me['media'])}
  LI = 0,5 - 1,96 · 1/√(12n) = {f(me['li'])}
  LS = 0,5 + 1,96 · 1/√(12n) = {f(me['ls'])}
  {ubicacion(me['media'], me['li'], me['ls'])}  ->  {veredicto(me['rechaza'])}


PRUEBA DE VARIANZA    H0: la varianza de los r es 1/12

  V(r) = Σ(ri - media)² / (n-1) = {f(va['var'])}
  LI = χ²(0,025 ; n-1) / [12(n-1)] = {f(va['li'])}
  LS = χ²(0,975 ; n-1) / [12(n-1)] = {f(va['ls'])}
  {ubicacion(va['var'], va['li'], va['ls'])}  ->  {veredicto(va['rechaza'])}""")

        self.t_ks.delete(*self.t_ks.get_children())
        for i, v, dmas, dmenos in self.ks["filas"]:
            self.t_ks.insert("", "end", values=(i, f(v), f(dmas), f(dmenos)))
        signo = ">" if self.ks["rechaza"] else "<="
        formula = "tabla K-S" if n <= 35 else "1,36 / √n"
        self._escribir(self.txt_ks, f"""H0: los r siguen una distribución uniforme U(0,1)
D+ = máx(i/n - r) = {f(self.ks['d_mas'])}     D- = máx(r - (i-1)/n) = {f(self.ks['d_menos'])}
D = máx(D+, D-) = {f(self.ks['d'])}     D crítico ({formula}) = {f(self.ks['critico'])}
{f(self.ks['d'])} {signo} {f(self.ks['critico'])}  ->  {veredicto(self.ks['rechaza'])}""")

        signos = co["signos"]
        corto = len(signos) > 150
        self._escribir(self.txt_co, f"""H0: los r son independientes
Signos ({len(signos)}): {signos[:150]}{'…' if corto else ''}
Corridas: {agrupar(signos[:80])}{' …' if len(signos) > 80 else ''}

C0 = {co['c0']} corridas
μ = (2n-1)/3 = {f(co['mu'], 2)}      σ² = (16n-29)/90 = {f(co['var'], 2)}
Z0 = (C0 - μ)/σ = {f(co['z0'], 2)}
|{f(co['z0'], 2)}| {'>' if co['rechaza'] else '<='} 1,96  ->  {veredicto(co['rechaza'])}""")
        self._dibujar_ks()
        self._dibujar_corridas()

    def _escribir(self, caja, contenido):
        caja.config(state="normal")
        caja.delete("1.0", "end")
        caja.insert("1.0", contenido)
        caja.config(state="disabled")

    # ---------- gráficos ----------
    def _ejes(self, c, titulo, rotulo_x):
        """Dibuja ejes 0..1 en y; devuelve (izq, sup, ancho, alto)."""
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        izq, sup, ancho, alto = self.px(44), self.px(34), w - self.px(60), h - self.px(70)
        if ancho < 50 or alto < 50:
            return None
        c.create_text(izq, self.px(14), text=titulo, anchor="w", fill=VERDE, font=("Segoe UI", 10, "bold"))
        for k in range(5):
            y = sup + alto - alto * k / 4
            c.create_line(izq, y, izq + ancho, y, fill="#E4E4E4")
            c.create_text(izq - 6, y, text=f(k / 4, 2), anchor="e", font=("Segoe UI", 8))
        c.create_text(izq + ancho / 2, sup + alto + self.px(20), text=rotulo_x, font=("Segoe UI", 9))
        return izq, sup, ancho, alto

    def _dibujar_ks(self):
        if not self.ks:
            return
        ejes = self._ejes(self.g_ks, "Distribución empírica (verde) frente a la uniforme (dorado)", "r")
        if not ejes:
            return
        izq, sup, ancho, alto = ejes
        base, n = sup + alto, len(self.r)
        self.g_ks.create_line(izq, base, izq + ancho, sup, fill=ORO, width=3, dash=(6, 3))
        puntos = [(izq, base)]
        for i, v, _a, _b in self.ks["filas"]:
            x = izq + ancho * v
            puntos += [(x, base - alto * (i - 1) / n), (x, base - alto * i / n)]
        puntos.append((izq + ancho, sup))
        self.g_ks.create_line(*puntos, fill=VERDE, width=2)

    def _dibujar_corridas(self):
        if not self.r:
            return
        r = self.r[:100]
        ejes = self._ejes(self.g_co, f"Primeros {len(r)} valores: sube (verde) · baja (dorado)", "i")
        if not ejes:
            return
        izq, sup, ancho, alto = ejes
        base, paso = sup + alto, ancho / max(len(r) - 1, 1)
        pts = [(izq + paso * i, base - alto * v) for i, v in enumerate(r)]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            self.g_co.create_line(x1, y1, x2, y2, fill=VERDE if y2 < y1 else ORO, width=2)
        for x, y in pts:
            self.g_co.create_oval(x - 2.5, y - 2.5, x + 2.5, y + 2.5, fill=OSCURO, outline="")


def pantalla_nitida():
    """Evita que Windows muestre la ventana borrosa cuando amplía la pantalla."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):      # otro sistema o un Windows antiguo
        pass


if __name__ == "__main__":
    pantalla_nitida()
    App().mainloop()
