import float8

#ilk önce 16 tane register a başlangıç değeri verdim.
registers = [0] * 16
pc = 0
ir = 0
outputs = []

#pc nin gösterdiği adresteki komutu ir a koyup pc yi iki arttıracam.
#Bir sonraki komuta geçmesi için iki arttırıyorum.
def fetch(memory):
    global pc, ir

    first_byte = memory.read(pc)
    second_byte = memory.read((pc +1) & 0xFF)

    ir = (first_byte << 8) | second_byte
    pc = (pc + 2) & 0xFF

    return ir

#decode komutun ne olduğunu anlamaya çalışır.
def decode(ir, memory):
    global pc 
    halt = False
    opcode = ir >> 12

    if opcode == 0:
        return "INVALID INSTRUCTION"

    # Bellekteki değeri R yazmacına yükle (LOAD)
    elif opcode == 1:
        r = (ir >> 8) & 0xF
        address = ir & 0xFF
        registers[r] = memory.read(address)

    # Komuttaki adres değerini R yazmacına yükle (LOAD)
    elif opcode == 2:
        r = (ir >> 8) & 0xF
        value = ir & 0xFF
        registers[r] = value

    # R yazmacındaki değeri belleğe kaydet (STORE)
    elif opcode == 3:
        r = (ir >> 8) & 0xF
        address = ir & 0xFF
        memory.write(address, registers[r])

    #r yazmacını s yazmacına kopyaladım(Move)
    elif opcode == 4:
        r = (ir >> 4) & 0xF
        s = ir & 0xF
        registers[s] = registers[r]

    #(s + t)'yi ikiye tümleyen tam sayılar olarak topla (ADD). Sonucu  r yazmacına kaydediyorum.
    elif opcode == 5:
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        registers[r] = (registers[s] + registers[t]) & 0xFF

    elif opcode == 6:
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        try:
            registers[r] = float8.add(registers[s], registers[t])

        except float8.FloatOverflow:
            return("FLOAT OVERFLOW")

    #s ve t yazmacına OR işlemi uygulayacam sonucu r yazmacına kaydedecem.
    elif opcode == 7:
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        registers[r] = (registers[s] | registers[t]) & 0xFF

    #s ve t yazmacına AND işlemi uygulayacam sonucu r yazmacına kaydedecem.        
    elif opcode == 8:
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        registers[r] = (registers[s] & registers[t]) & 0xFF

    #s ve t yazmacına XOR işlemi uygulayacam sonucu r yazmacına kaydediyorum.       
    elif opcode == 9:
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        registers[r] = (registers[s] ^registers[t]) & 0xFF

    #r yazmacını x kes birer bit sağa döndürüyorum.(ROTATE)        
    elif opcode == 0xA:
        r = (ir >> 8) & 0xF
        x = ir & 0xF
        x = x % 8
        registers[r] = ((registers[r] >> x) | (registers[r] << (8 - x))) & 0xFF

    #r yazmacı r0'a eşit ise x adresini atlayacak.(JUMP)
    elif opcode == 0xB:
        address = ir & 0xFF
        r = (ir >> 8) & 0xF
        if registers[r] == registers[0]:
            pc = address

    #kodu durdururması için olan komut.(HALT)       
    elif opcode == 0xC:
            halt = True 
        
    elif opcode == 0xD:
        r = (ir >> 8) & 0xF
        s = ir & 0xF
        registers[r] = memory.read(registers[s])

    elif opcode == 0xE:
        r = (ir >> 8) & 0xF
        s = ir & 0xF
        memory.write(registers[s], registers[r])

    elif opcode == 0xF:
        r = (ir >> 8) & 0xF
        x = ir & 0xF
        val = registers[r]
        if x == 0:
            outputs.append(f"{val:02X}")
        elif x == 1:
            signed_val = val if val < 128 else val - 256
            outputs.append(str(signed_val))
        elif x == 2:
            outputs.append(chr(val))
        elif x == 3:
            #float8.py dosyasındaki çevirme fonksiyonunu  çağırır
            if hasattr(float8,"decode"):
                outputs.append(str(float8.decode(val)))
            elif hasattr(float8,"to_float"):
                outputs.append(str(float8.to_float(val)))
            else:
                outputs.append(str(float8.float8_to_float(val)))
        else:
            return "INVALID INSTRUCTION"                              
    
    return halt

#Komutları sayı olarak okur, okunur yazıya çevirir, trace çıktısında gösterilir.
def disassemble(ir):
    opcode = ir >> 12

    if opcode == 1:
        r = (ir >> 8) & 0xF
        address = ir & 0xFF
        return f"LOAD R{r:X} <- [{address:02X}]"

    elif opcode == 2:
        r = (ir >> 8) & 0xF
        address = ir & 0xFF
        return f"LOAD R{r:X} <- {address:02X}"
    
    elif opcode == 3:
        r = (ir >> 8) & 0xF
        address = ir & 0xFF
        return f"STORE [{address:02X}] <- R{r:X}" 

    elif opcode == 4:
        r = (ir >> 4) & 0xF
        s = ir & 0xF
        return f"MOVE R{s:X} <- R{r:X}" 
    
    elif opcode == 5:
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        return f"ADD R{r:X} <- R{s:X} + R{t:X}" 

    elif opcode == 6:
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        return f"ADDF R{r:X} <- R{s:X} + R{t:X}"
    
    elif opcode == 7:
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        return f"OR R{r:X} <- R{s:X} OR R{t:X}"
    
    elif opcode == 8:
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        return f"AND R{r:X} <- R{s:X} AND R{t:X}"
    
    elif opcode == 9:
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        return f"XOR R{r:X} <- R{s:X} XOR R{t:X}"
    
    elif opcode == 0xA:
        r = (ir >> 8) & 0xF
        x = ir & 0xF
        return f"ROT R{r:X} <- R{r:X} >> {x}"
    
    elif opcode == 0xB:
        r = (ir >> 8) & 0xF
        address = ir & 0xFF
        return f"JUMP {address:02X} if R{r:X} == R0"
    
    elif opcode == 0xC:
        return "HALT" 

    elif opcode == 0xD:
        r = (ir >> 8) & 0xF
        s = ir & 0xF
        return f"LOAD R{r:X} <- [R{s:X}]"

    elif opcode == 0xE:
        r = (ir >> 8) & 0xF
        s = ir & 0xF
        return f"STORE [R{s:X}] <- R{r:X}"

    elif opcode == 0xF:
        r = (ir >> 8) & 0xF
        x = ir & 0xF
        modlar = ["hex", "signed", "char", "float"]
        if x > 3:
            return "INVALID INSTRUCTION"
        
        return f"OUT R{r:X} as {modlar[x]}"
       
    return "INVALID INSTRUCTION"
        
    
def run(memory, start=0):
    global pc
    global registers,outputs
    pc = start 
    registers = [0] * 16
    step_count = 0
    trace = []
    outputs = []
    while True:
        komut_adresi = pc 
        ir = fetch(memory)
        onceki_registers = registers.copy()
        durum = decode(ir, memory)
        step_count += 1 
        
        degisen_registers = []

        for i in range(16):
            if registers[i] != onceki_registers[i]:
                degisen_registers.append(f"R{i:X}: {onceki_registers[i]:02X} -> {registers[i]:02X}")

        degisen = ", ".join(degisen_registers) if degisen_registers else "-"
        tasma = False

        if ir >> 12 == 5:
            r = (ir >> 8) & 0xF
            s = (ir >> 4) & 0xF
            t = ir & 0xF

            a = onceki_registers[s]
            b = onceki_registers[t]
            sonuc = registers[r]

            a = a if a < 128 else a - 256
            b = b if b < 128 else b - 256
            sonuc = sonuc if sonuc < 128 else sonuc - 256

            if (a >= 0 and b >= 0 and sonuc < 0) or (a < 0 and b < 0 and sonuc >= 0):
                tasma = True

        tasma_bilgisi = " | OVERFLOW" if tasma else "" 

        trace.append(f"{step_count:>4} {komut_adresi:02X} {ir:04X} {disassemble(ir)} | {degisen}{tasma_bilgisi}")
        if durum == "INVALID INSTRUCTION":
            return "INVALID INSTRUCTION", komut_adresi, step_count, trace, registers.copy(),outputs.copy()
        if durum == "FLOAT OVERFLOW":
            return "FLOAT OVERFLOW", komut_adresi, step_count, trace, registers.copy(),outputs.copy()
        if durum is True:
            return "HALT", komut_adresi, step_count, trace, registers.copy(),outputs.copy()
        if step_count >= 1000:
            return "STEP LIMIT REACHED", komut_adresi, step_count, trace, registers.copy(),outputs.copy()
        