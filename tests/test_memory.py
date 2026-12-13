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
    def test_yukleyici_dogru(self):
        m = memory()
        errors = m.load(["00: 2005","02: 07"])
        self.assertEqual(errors,[])
        self.assertEqual(m.read(0), 0x20)
        self.assertEqual(m.read(2), 7)
    def test_yukleyici_bozuk_satir(self):
        m = memory()
        errors = m.load(["ZZ: 2005"]) 
        self.assertEqual(len(errors) , 1) 
        self.assertIn("1" , errors[0])
    def test_uzerine_yaz(self):
        m = memory()
        m.write(0, 1)
        m.write(0, 2)
        self.assertEqual(m.read(0), 2)       
if __name__ == "__main__":
    unittest.main() 
