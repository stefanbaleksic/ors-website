"""Slike za sekcije priče od naslovnih strana brošura: tri naslovne u lepezi na svetloroze podlozi (1200×900).

Pokretanje iz foldera sajta:  python3 alati/prica-naslovne.py
Naslovne se čitaju iz static/img/brosure/, a slike se čuvaju u static/img/prica/<ime>.webp.
Novu sliku dodajte u SLIKE: ime -> (leva, srednja, desna naslovna); srednja je napred.
"""
import os
from PIL import Image, ImageDraw, ImageFilter

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ULAZ, IZLAZ = os.path.join(KOREN, "static/img/brosure"), os.path.join(KOREN, "static/img/prica")
W, H, VISINA, SIRINA = 1200, 900, 600, 460
PODLOGA, SENKA = (253, 236, 246, 255), (90, 20, 70, 80)

SLIKE = {
    "brosure": ("lupus-brosura-za-web", "artritis-brosura-final", "bioloski-lekovi"),
    "izvestaji": ("annual-report-2015", "10-god-orsa", "godisnji-izvestaj-2016"),
    "materijali-bolesti": ("lupus-brosura-za-web", "artritis-brosura-final", "osteoartroza"),
    "materijali-lekovi": ("metotreksat", "bioloski-lekovi", "biosimilari"),
    "materijali-ishrana": ("jagoda-jorga-ishrana-i-artritis", "prirucnik-ors-ishrana", "reumatoidni-artritis-i-vezbe-1"),
    "istrazivanja": ("lapcevic-m-et-al-rev-bras-reumatol-in-press-2017", "lapcevic-m-et-al-rev-bras-reumatol-in-press-srb", "kvalitet-zivota-april-2010"),
}


def karta(ime, ugao):
    im = Image.open(os.path.join(ULAZ, ime + ".webp")).convert("RGBA")
    k = min(VISINA / im.height, SIRINA / im.width)   # položene naslovne se smanjuju da ne prekriju ostale
    w, h = int(im.width * k), int(im.height * k)
    im = im.resize((w, h), Image.LANCZOS)
    m = 50
    c = Image.new("RGBA", (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    s = Image.new("RGBA", c.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rectangle((m, m + 14, m + w, m + h + 14), fill=SENKA)
    c.alpha_composite(s.filter(ImageFilter.GaussianBlur(16)))
    c.alpha_composite(im, (m, m))
    return c.rotate(ugao, resample=Image.BICUBIC, expand=True)


def napravi(ime, leva, srednja, desna):
    bg = Image.new("RGBA", (W, H), PODLOGA)
    for naslovna, ugao, cx in ((leva, 9, 330), (desna, -9, 870), (srednja, 0, 600)):
        c = karta(naslovna, ugao)
        bg.alpha_composite(c, (cx - c.width // 2, H // 2 - c.height // 2 + 10))
    os.makedirs(IZLAZ, exist_ok=True)
    bg.convert("RGB").save(os.path.join(IZLAZ, ime + ".webp"), quality=82)


if __name__ == "__main__":
    for ime, naslovne in SLIKE.items():
        napravi(ime, *naslovne)
        print("static/img/prica/%s.webp" % ime)
