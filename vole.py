import sys 
from memory import memory
import cpu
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
before_mem=mem.cells.copy()
reason,stop_pc,steps,trace_lines,regs,outputs = cpu.run(mem,start)
print("OUTPUT:")
for out in outputs:
    print(out)

if trace:
    print("TRACE:")
    for line in trace_lines:
        print(line)
print("FINAL STATE:")
print(f"{reason} at PC={stop_pc:02X} after {steps} steps")
for i in range(16):
    print(f"R{i:X} = {regs[i]:02X}")

for addr in range(256):
    if mem.cells[addr] !=before_mem[addr]:
        print(f"MEM[{addr:02X}]={mem.cells[addr]:02X}")
