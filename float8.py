class FloatOverflow(Exception):
    pass

MIN_EXP = -4
MAX_EXP = 3
BIAS = 4


def decode(byte):
    """Bayttan (sign, exp, mant) çikarilir. exp gerçek üstür (-4..3),
    mant 0..15 arasi 4 bitlik tam sayidir."""
    byte &= 0xFF
    sign = (byte >> 7) & 1
    exp = ((byte >> 4) & 0b111) - BIAS
    mant = byte & 0xF
    return sign, exp, mant


def encode(sign, exp, mant):
    """(sign, exp, mant) alanlarini bayta ekler. Mantis 0 ise 0x00."""
    if mant == 0:
        return 0x00
    return ((sign & 1) << 7) | (((exp + BIAS) & 0b111) << 4) | (mant & 0xF)


def is_zero(byte):
    """Mantisi 0 olan her bayt sifir değerindedir."""
    return (byte & 0xF) == 0


def add(a, b):
    """İki 8 bitlik kayan nokta baytini toplar, sonucu bayt olarak döndürür.
    """
    if is_zero(a) and is_zero(b):
        return 0x00

    sa, ea, ma = decode(a)
    sb, eb, mb = decode(b)

    # sıfır değerli işlenen: mantisi 0 kabul edilir, üssü diğerine uydurulur
    if ma == 0:
        sa, ea = 0, eb
    if mb == 0:
        sb, eb = 0, ea

    # 1) hizalama: küçük üslü sayının mantisini sağa kaydır (büyüklük kesilir)
    e = max(ea, eb)
    ma >>= (e - ea)
    mb >>= (e - eb)

    # 2) işaretli toplama
    total = (-ma if sa else ma) + (-mb if sb else mb)
    if total == 0:
        return 0x00
    sign = 1 if total < 0 else 0
    mag = abs(total)

    # 3) normalleştir (mantisin ilk biti 1 olana kadar)
    while mag >= 16:      # taşma: bir sağa kaydır (en düşük bit kesilir)
        mag >>= 1
        e += 1
    while mag < 8:        # baştaki sıfırlar: sola kaydır
        mag <<= 1
        e -= 1

    # 4) üs kontrolü
    if e > MAX_EXP:
        raise FloatOverflow("FLOAT OVERFLOW")
    if e < MIN_EXP:
        return 0x00

    return encode(sign, e, mag)


def to_float(byte):
    """Yalnizca yazdirma için (F komutu, X=3): bayttaki değeri Python
    float olarak verir. Hesaplamada KULLANILMAZ."""
    sign, exp, mant = decode(byte)
    if mant == 0:
        return 0.0
    value = (mant / 16) * (2.0 ** exp)
    return -value if sign else value