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
    def load (self,lines):
        errors = []
        for number , line in enumerate (lines,1):
            line = line.split(";")[0].strip()
            if not line:
                continue
            parts=line.split(":")
            if len (parts) != 2:
                errors.append(f"Satır{number}:iki nokta geçersiz")
                continue
            addr_text = parts[0].strip()
            val_text = parts[1].strip()
            if len(addr_text) != 2 or len(val_text) not in (2,4):
                errors.append(f"Satır{number}:Adres veya değer uzunluğu geçersiz")
                continue
            try :
                addr = int(addr_text,16)
                value = int(val_text,16)
                if len(val_text) == 2:
                    self.write(addr,value)
                else:
                    self.write(addr,int(val_text[0:2],16))
                    self.write(addr + 1 , int(val_text[2:4],16))
            except ValueError:
                errors.append(f"Satır{number}:Ondalıklı sayı geçersiz")
                continue
        return errors                    
