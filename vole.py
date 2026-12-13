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
trace = "--trace" in sys.argv
start = 0
if "--start" in sys.argv:
    index = sys.argv.index("--start")
    try:
        start = int(sys.argv[index + 1],16)
    except (ValueError,IndexError):
        print("Geçersiz başlangıç adresi")
        sys.exit()
    if start <0 or start > 255:
        print("Geçersiz başlangım adresi")
        sys.exit()     

print("Yükleme başarılı")
print("OUTPUT:")
if trace:
    print("TRACE:")
print("FINAL STATE:")    