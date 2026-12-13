import sys 
from memory import memory
if len(sys.argv) < 2:
    print("Kullanım: py vole.py prgram.txt")
    sys.exit()
filename = sys.argv[1]
try:
    with open(filename)as f:
        lines = f.readlines()
except FileNotFoundError:
    print("Dosya bulunamadı")
    sys.exit()            
mem = memory()
errors = mem.load(lines)
if errors:
    for e in errors:
        print(e)
    sys.exit()
print("Yükleme başarılı")            