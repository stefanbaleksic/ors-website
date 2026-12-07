"""Opšta slika za deljenje (static/img/og-lat.jpg, og-cir.jpg, og-en.jpg, 1200×630): stranice bez sopstvene slike.
Isti stil kao slike za mreže (slike_za_mreze.py). Pokretanje iz korena repozitorijuma: python3 alati/og-opste.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFilter
import slike_za_mreze as sm

KOREN = sm.KOREN
FOTO = os.path.join(KOREN, "static", "img", "galerija", "dan-lupusa-2024.webp")
TEKSTOVI = {
    "lat": ("Niste sami sa", "reumatskom bolešću", "Udruženje obolelih od reumatskih bolesti Srbije", "Helper: 060 33 44 692 · ors.rs"),
    "cir": ("Нисте сами са", "реуматском болешћу", "Удружење оболелих од реуматских болести Србије", "Хелпер: 060 33 44 692 · ors.rs"),
    "en": ("You are not alone with", "a rheumatic disease", "Association of Patients with Rheumatic Diseases of Serbia", "Helper: +381 60 33 44 692 · ors.rs"),
}


def napravi(pismo):
    w, h, m = 1200, 630, 72
    platno = Image.new("RGB", (w, h), sm.KREM)
    c = ImageDraw.Draw(platno)
    sm.krug(c, w - 30, 110, 200, sm.ROZE)
    sm.krug(c, 775, h + 40, 165, sm.REZEDA)
    fx, fy, fw, fh = 680, 96, 448, 438
    senka = Image.new("L", (w, h), 0)
    ImageDraw.Draw(senka).rounded_rectangle((fx + 6, fy + 18, fx + fw + 6, fy + fh + 18), 40, fill=70)
    senka = senka.filter(ImageFilter.GaussianBlur(22))
    platno.paste(Image.new("RGB", (w, h), (90, 60, 80)), (0, 0), senka)
    c = ImageDraw.Draw(platno)
    with Image.open(FOTO) as f:
        im, maska = sm.zaobljena_fotografija(f.convert("RGB"), fw, fh, 40, centar=(0.45, 0.5))
    platno.paste(im, (fx, fy), maska)
    sm.zalepi_logo(platno, m, 64, 72)
    f_ime = sm.naslovni(56)
    x = m + 136
    c.text((x, 100), "OR", font=f_ime, fill=sm.ROZE, anchor="lm")
    c.text((x + f_ime.getlength("OR"), 100), "S", font=f_ime, fill=sm.REZEDA, anchor="lm")
    red1, red2, pod, helper = TEKSTOVI[pismo]
    sirina = fx - m - 40
    v = 60
    while v > 40 and max(sm.naslovni(v).getlength(red1), sm.naslovni(v).getlength(red2)) > sirina:
        v -= 2
    f = sm.naslovni(v)
    c.text((m, 190), red1, font=f, fill=sm.TEKST)
    c.text((m, 190 + round(v * 1.18)), red2, font=f, fill=sm.ROZE)
    y = 190 + round(v * 1.18) * 2 + 30
    y = sm.pisi_redove(c, sm.prelomi(pod, sm.obican(28), sirina), sm.obican(28), m, y, sm.PRIGUSEN, 1.3) + 14
    c.text((m, y), helper, font=sm.poluzadebljan(28), fill=sm.REZEDA_TAMNA)
    cilj = os.path.join(KOREN, "static", "img", "og-%s.jpg" % pismo)
    platno.save(cilj, "JPEG", quality=86, optimize=True, progressive=True)
    print(cilj)


for p in TEKSTOVI:
    napravi(p)
