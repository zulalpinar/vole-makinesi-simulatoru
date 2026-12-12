# "Vole bellek modülü"
class memory: 
    def __init__(self):
        self.cells=[0] * 256
    def read (self,addr):
        if addr < 0 or addr >255:
            raise ValueError("Geçersiz adres")
        return self.cells[addr]
    def write (self,addr,val):
        if addr < 0 or addr > 255:
            raise ValueError("Geçersiz adres")
        if val < 0 or val > 255:
            raise ValueError("Geçersiz değer")
        self.cells[addr] = val
