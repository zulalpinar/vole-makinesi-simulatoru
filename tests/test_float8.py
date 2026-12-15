"""float8.py testleri. Çaliştirma: python -m unittest discover -s tests -v"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from float8 import FloatOverflow, add, decode, encode, to_float


class TestDecodeEncode(unittest.TestCase):
    def test_roundtrip_tum_baytlar(self):
        for b in range(256):
            s, e, m = decode(b)
            if m != 0:
                self.assertEqual(encode(s, e, m), b)

    def test_sifir(self):
        self.assertEqual(encode(1, 2, 0), 0x00)
        self.assertEqual(to_float(0x00), 0.0)
        self.assertEqual(to_float(0x80), 0.0)


class TestToFloat(unittest.TestCase):
    def test_bilinen_degerler(self):
        self.assertEqual(to_float(0x58), 1.0)
        self.assertEqual(to_float(0x48), 0.5)
        self.assertEqual(to_float(0xD8), -1.0)
        self.assertEqual(to_float(0x7F), 7.5)
        self.assertEqual(to_float(0x08), 1 / 32)


class TestAdd(unittest.TestCase):
    def test_yarim_artı_yarim(self):
        self.assertEqual(add(0x48, 0x48), 0x58)

    def test_karsit_isaret_sifir(self):
        self.assertEqual(add(0x58, 0xD8), 0x00)

    def test_sifir_etkisiz(self):
        self.assertEqual(add(0x00, 0x58), 0x58)
        self.assertEqual(add(0x58, 0x00), 0x58)
        self.assertEqual(add(0x00, 0x00), 0x00)

    def test_hizalama(self):
        # 1.0 + 0.25 = 1.25
        self.assertEqual(add(0x58, 0x38), 0x5A)

    def test_kesme(self):
        # 1.0 + 1/32: küçük sayı hizalamada tamamen kesilir
        self.assertEqual(add(0x58, 0x08), 0x58)

    def test_tasma(self):
        with self.assertRaises(FloatOverflow):
            add(0x7F, 0x7F)

    def test_alt_tasma_sifir(self):
        self.assertEqual(add(0x1A, 0x98), 0x00)

    def test_degisme_ve_normallik(self):
        for a in range(256):
            for b in range(256):
                try:
                    r1 = add(a, b)
                    r2 = add(b, a)
                except FloatOverflow:
                    with self.assertRaises(FloatOverflow):
                        add(b, a)
                    continue
                self.assertEqual(r1, r2)
                self.assertTrue(r1 == 0 or (r1 & 0xF) >= 8)


if __name__ == "__main__":
    unittest.main()