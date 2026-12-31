# Hamming (7,4) ve (8,4) görsel simülasyonu
# Yalnızca Python standart kütüphanesini kullanır; internet ve kurulum gerekmez.
import random
import tkinter as tk

# ---------- Kodlama ve alıcı kuralları (rapordaki Ek 3 ile aynı) ----------
VERI = (2, 4, 5, 6)


def kodla(m):
    d1, d2, d3, d4 = m
    return [d1 ^ d2 ^ d4, d1 ^ d3 ^ d4, d1, d2 ^ d3 ^ d4, d2, d3, d4]


def kodla8(m):
    c = kodla(m)
    return c + [sum(c) % 2]


def kontroller(r):
    A = r[0] ^ r[2] ^ r[4] ^ r[6]
    B = r[1] ^ r[2] ^ r[5] ^ r[6]
    C = r[3] ^ r[4] ^ r[5] ^ r[6]
    return A, B, C


def sendrom(r):
    A, B, C = kontroller(r)
    return A + 2 * B + 4 * C


def mesaj_bitleri(r):
    return [r[i] for i in VERI]


def coz7(r):
    """(çözülen mesaj, tekrar isteniyor mu, çevrilen konum)"""
    s = sendrom(r)
    d = list(r[:7])
    if s:
        d[s - 1] ^= 1
    return mesaj_bitleri(d), False, s - 1 if s else None


def coz8(r):
    s = sendrom(r)
    tek = sum(r) % 2 == 1               # P kontrolü bozuk
    if not tek and s:                   # iki hata: tekrar iste
        return mesaj_bitleri(r), True, None
    d = list(r[:7])
    konum = None
    if tek:
        konum = s - 1 if s else 7
        if s:
            d[s - 1] ^= 1
    return mesaj_bitleri(d), False, konum


def formul(p):
    q = 1 - p
    E7 = 7*p**3*q**4 + 7*p**4*q**3 + p**7
    D8 = 28*p**2*q**6 + 56*p**4*q**4 + 28*p**6*q**2
    E8 = 56*p**3*q**5 + 14*p**4*q**4 + 56*p**5*q**3 + 8*p**7*q + p**8
    E8t = 14*p**4*q**4 + p**8
    return [(1 - q**4, 0), (1 - (1 - 3*p**2 + 2*p**3)**4, 0),
            (1 - q**7 - 7*p*q**6, 0), (E7, 1 - q**7 - E7),
            (E8, D8), (E8t, 1 - q**8 - E8t)]


BICIMLER = ["Kodsuz", "Üçlü tekrar", "(7,4) düzelt", "(7,4) tespit",
            "(8,4) düzelt+tespit", "(8,4) tespit"]
ADLAR = ["K1", "K2", "M1", "K3", "M2", "M3", "M4", "P"]
YESIL, TURUNCU, KIRMIZI = "#13794a", "#b07000", "#c02f2f"
HEDEF = 200_000


class Uygulama:
    def __init__(self, kok):
        self.kok = kok
        kok.title("Hamming Kodu Simülasyonu")
        self.mesaj = [1, 0, 1, 1]
        self.gurultu = [0, 1, 0, 0, 1, 0, 0, 0]    # rapordaki iki hata örneği
        self.otomatik = None
        self.deney = None

        ust = tk.Frame(kok)
        ust.pack(fill="x", padx=10, pady=6)
        tk.Label(ust, text="Bit bozulma olasılığı p:").pack(side="left")
        self.p = tk.DoubleVar(value=0.1)
        tk.Scale(ust, variable=self.p, from_=0.01, to=0.30, resolution=0.01,
                 orient="horizontal", length=130,
                 command=self.p_degisti).pack(side="left", padx=8)
        tk.Button(ust, text="Mesaj gönder", command=self.gonder).pack(side="left", padx=3)
        self.oto_dugme = tk.Button(ust, text="Otomatik oynat", command=self.oto)
        self.oto_dugme.pack(side="left", padx=3)
        for k, ad in enumerate(["Hatasız", "1 hata", "2 hata", "3 hata"]):
            tk.Button(ust, text=ad, command=lambda k=k: self.hata_koy(k)).pack(side="left", padx=2)

        tk.Label(kok, text="Kanaldan çıkan bite tıklayarak bozabilirsiniz; "
                           "mesaj bitine tıklayarak mesajı değiştirebilirsiniz.").pack()
        self.c = tk.Canvas(kok, width=920, height=350, bg="white", highlightthickness=0)
        self.c.pack(padx=10)

        alt = tk.Frame(kok)
        alt.pack(fill="x", padx=10, pady=4)
        self.deney_dugme = tk.Button(alt, text="Deneyi başlat", command=self.deney_ac_kapat)
        self.deney_dugme.pack(side="left")
        tk.Button(alt, text="Sıfırla", command=self.sifirla).pack(side="left", padx=6)
        tk.Label(alt, text="Yeşil: doğru  Turuncu: tekrar  Kırmızı: yanlış").pack(side="right")
        self.t = tk.Canvas(kok, width=920, height=210, bg="white", highlightthickness=0)
        self.t.pack(padx=10, pady=(0, 10))

        self.sifirla()
        self.ciz()

    # ---------- olaylar ----------
    def p_degisti(self, _=None):
        self.sifirla()

    def rastgele_bit(self):
        return int(random.random() < self.p.get())

    def gonder(self):
        self.mesaj = [random.randint(0, 1) for _ in range(4)]
        self.gurultu = [self.rastgele_bit() for _ in range(8)]
        self.ciz()

    def hata_koy(self, k):
        self.gurultu = [0] * 8
        for i in random.sample(range(7), k):
            self.gurultu[i] = 1
        self.ciz()

    def bit_boz(self, i):
        self.gurultu[i] ^= 1
        self.ciz()

    def mesaj_degistir(self, i):
        self.mesaj[i] ^= 1
        self.ciz()

    def oto(self):
        if self.otomatik:
            self.kok.after_cancel(self.otomatik)
            self.otomatik = None
            self.oto_dugme.config(text="Otomatik oynat")
        else:
            self.oto_dugme.config(text="Durdur")
            self.oto_adim()

    def oto_adim(self):
        self.gonder()
        self.otomatik = self.kok.after(2500, self.oto_adim)

    # ---------- tek mesaj çizimi ----------
    def kutu(self, x, y, deger, ad, dolgu="white", yazi="black", kenar="#888",
             kalin=1, tikla=None):
        etiket = f"k{x}_{y}"
        self.c.create_rectangle(x, y, x + 34, y + 34, fill=dolgu, outline=kenar,
                                width=kalin, tags=etiket)
        self.c.create_text(x + 17, y + 17, text=deger, fill=yazi,
                           font=("Arial", 14, "bold"), tags=etiket)
        self.c.create_text(x + 17, y + 44, text=ad, fill="#666", font=("Arial", 8))
        if tikla:
            self.c.tag_bind(etiket, "<Button-1>", lambda e: tikla())

    def yaz(self, x, y, metin, renk="black", boyut=10, kalin=False):
        self.c.create_text(x, y, text=metin, fill=renk, anchor="w",
                           font=("Arial", boyut, "bold" if kalin else "normal"))

    def panel(self, x0, n):
        gonderilen = kodla(self.mesaj) if n == 7 else kodla8(self.mesaj)
        alinan = [b ^ g for b, g in zip(gonderilen, self.gurultu)]
        cozulen, tekrar, konum = coz7(alinan) if n == 7 else coz8(alinan)
        bozuk = sum(self.gurultu[:n])
        baslik = "Hamming (7,4)" if n == 7 else "Genişletilmiş Hamming (8,4)"
        self.yaz(x0, 62, f"{baslik}  -  {bozuk} bozuk bit", boyut=12, kalin=True)

        self.yaz(x0, 85, "1) Gönderilen kod sözcüğü")
        for i, b in enumerate(gonderilen):
            self.kutu(x0 + i * 42, 95, b, ADLAR[i])

        self.yaz(x0, 155, "2) Kanaldan çıkan (kırmızı = bozuldu)")
        for i, b in enumerate(alinan):
            hatali = self.gurultu[i]
            self.kutu(x0 + i * 42, 165, b, str(i + 1),
                      dolgu=KIRMIZI if hatali else "white",
                      yazi="white" if hatali else "black",
                      tikla=lambda i=i: self.bit_boz(i))

        durum = [f"{h}: {'BOZUK' if v else 'tamam'}" for h, v in zip("ABC", kontroller(alinan))]
        if n == 8:
            durum.append(f"P: {'BOZUK' if sum(alinan) % 2 else 'tamam'}")
        self.yaz(x0, 228, "3) " + "  ".join(durum) + f"   sendrom = {sendrom(alinan)}")

        self.yaz(x0, 250, "4) Düzeltme yapılmadı" if tekrar
                 else "4) Düzeltme sonrası (yeşil çerçeve = çevrilen bit)")
        for i, b in enumerate(alinan):
            cevir = i == konum
            self.kutu(x0 + i * 42, 260, b ^ 1 if cevir else b, ADLAR[i],
                      kenar=YESIL if cevir else "#888", kalin=4 if cevir else 1)

        yazili = "".join(map(str, cozulen))
        if tekrar:
            sonuc, renk = "TEKRAR İSTE: en az iki hata var", TURUNCU
        elif cozulen == self.mesaj:
            sonuc, renk = f"DOĞRU KABUL: çözülen {yazili}", YESIL
        else:
            sonuc, renk = f"YANLIŞ KABUL: çözülen {yazili}", KIRMIZI
        self.yaz(x0, 330, sonuc, renk, 12, True)

    def ciz(self):
        self.c.delete("all")
        self.yaz(10, 27, "Mesaj:", boyut=12, kalin=True)
        for i, b in enumerate(self.mesaj):
            self.kutu(80 + i * 42, 6, b, f"M{i + 1}", dolgu="#e6eeff",
                      tikla=lambda i=i: self.mesaj_degistir(i))
        self.panel(10, 7)
        self.panel(480, 8)

    # ---------- Monte Carlo ----------
    def deneme(self):
        p = self.p.get()
        m = [random.getrandbits(1) for _ in range(4)]

        def kanal(x):
            return [b ^ (random.random() < p) for b in x]

        def say(k, cozulen, tekrar=False):
            if tekrar:
                self.D[k] += 1
            elif cozulen != m:
                self.E[k] += 1

        say(0, kanal(m))
        say(1, [int(sum(kanal([b, b, b])) >= 2) for b in m])
        r = kanal(kodla(m))
        say(2, coz7(r)[0])
        say(3, mesaj_bitleri(r), sendrom(r) != 0)
        w = kanal(kodla8(m))
        say(4, *coz8(w)[:2])
        say(5, mesaj_bitleri(w), sum(w) % 2 == 1 or sendrom(w) != 0)
        self.N += 1

    def deney_ac_kapat(self):
        if self.deney:
            self.deney_durdur()
            return
        if self.N >= HEDEF:
            self.sifirla()
        self.deney_dugme.config(text="Durdur")
        self.deney_adim()

    def deney_adim(self):
        for _ in range(1000):
            self.deneme()
        self.tablo()
        if self.N >= HEDEF:
            self.deney_durdur()
        else:
            self.deney = self.kok.after(10, self.deney_adim)

    def deney_durdur(self):
        if self.deney:
            self.kok.after_cancel(self.deney)
        self.deney = None
        self.deney_dugme.config(text="Deneyi başlat")

    def sifirla(self):
        self.deney_durdur()
        self.N, self.E, self.D = 0, [0] * 6, [0] * 6
        self.tablo()

    def tablo(self):
        t = self.t
        t.delete("all")

        def yaz(x, y, metin, kalin=False):
            t.create_text(x, y, text=metin, anchor="w",
                          font=("Arial", 10, "bold" if kalin else "normal"))

        basliklar = ["Gönderilen: " + f"{self.N:,}".replace(",", "."), "Dağılım",
                     "Yanlış (benzetim)", "Yanlış (formül)",
                     "Tekrar (benzetim)", "Tekrar (formül)"]
        sutun = [10, 180, 390, 530, 660, 795]
        for x, b in zip(sutun, basliklar):
            yaz(x, 15, b, True)
        for k, (Ef, Df) in enumerate(formul(self.p.get())):
            y = 45 + k * 28
            yaz(10, y, BICIMLER[k])
            e = self.E[k] / self.N if self.N else 0
            d = self.D[k] / self.N if self.N else 0
            if self.N:
                x = 180
                for oran, renk in ((1 - e - d, YESIL), (d, TURUNCU), (e, KIRMIZI)):
                    t.create_rectangle(x, y - 8, x + 190 * oran, y + 8, fill=renk, width=0)
                    x += 190 * oran
            yaz(390, y, f"%{100 * e:.2f}" if self.N else "-")
            yaz(530, y, f"%{100 * Ef:.2f}")
            yaz(660, y, f"%{100 * d:.2f}" if self.N else "-")
            yaz(795, y, f"%{100 * Df:.2f}")


if __name__ == "__main__":
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()
