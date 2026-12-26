"""Compara la aplicación con los ejemplos resueltos en clase.   Ejecutar:  python -m unittest"""
import unittest

import bbs_app as b


def congruencial(cantidad, a=21, c=7, m=100, x=13):
    """Generador usado en los ejemplos de clase."""
    r = []
    for _ in range(cantidad):
        x = (a * x + c) % m
        r.append(x / m)
    return r


class EjemplosDeClase(unittest.TestCase):
    def comparar(self, resultado, **esperado):
        for clave, valor in esperado.items():
            decimales = len(str(valor).partition(".")[2])
            self.assertEqual(round(resultado[clave], decimales), valor, clave)

    def test_medias(self):
        self.comparar(b.prueba_medias(congruencial(20)), media=0.515, li=0.3735, ls=0.6265, rechaza=False)

    def test_varianza(self):
        self.comparar(b.prueba_varianza(congruencial(20)), var=0.0810, li=0.0391, ls=0.1441, rechaza=False)

    def test_corridas(self):
        self.comparar(b.prueba_corridas(congruencial(20)), c0=15, mu=13.0, z0=1.11, rechaza=False)

    def test_kolmogorov_smirnov(self):
        self.comparar(b.prueba_ks(congruencial(100)), d=0.01, critico=0.136, rechaza=False)


class BlumBlumShub(unittest.TestCase):
    def test_ejemplo_calculado_a_mano(self):
        m, x0, xs, _r = b.generar_bbs(11, 23, 3, 5)
        self.assertEqual((m, x0, xs), (253, 9, [81, 236, 36, 31, 202]))

    def test_periodo_corto(self):
        _m, x0, xs, _r = b.generar_bbs(11, 23, 3, 50)
        self.assertEqual(b.periodo(x0, xs), 20)

    def test_parametros_no_validos(self):
        for datos in ((13, 23, 3, 50), (15, 23, 3, 50), (11, 11, 3, 50),
                      (11, 23, 22, 50), (11, 23, 1, 50), (11, 23, 3, 1)):
            self.assertTrue(b.validar(*datos), datos)

    def test_sugiere_primos_validos(self):
        self.assertEqual(b.cercanos(13), [11, 19])


if __name__ == "__main__":
    unittest.main()
