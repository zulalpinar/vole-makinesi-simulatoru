import unittest
from memory import memory
class TestMemory(unittest.TestCase):
    def test_baslangic_sifir(self):
        m = memory()
        self.assertEqual(m.read(0),0)
        self.assertEqual(m.read(255),0)
    def test_yaz_oku(self):
            m = memory()
            m.write(5,10)
            self.assertEqual(m.read(5),10)
    def test_gecersiz_adres(self):
        m = memory()
        with self.assertRaises(ValueError):
            m.read(300)        
if __name__ == "__main__":
    unittest.main() 
