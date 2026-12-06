# -*- coding: utf-8 -*-
"""SOS · Clic! — PDF A4 с карточками «Если я без ключа и телефона», 4 на листе.
Каждая карточка складывается пополам до размера банковской карты (≈ 90×60 мм) —
лицом заголовок и первые поля, оборотом остальные поля и 112. Заполнять ручкой.
Тексты карточки берутся из _src/i18n/clic.<lang>.js (ключ card) — совпадают со страницей.

Кладёт clic/cartoes-{pt,en,ru,es,de}.pdf.
Запуск из корня репозитория:  python3 _src/clic-pdf.py"""
import io, re, json

HEAD = {
 "pt": ("Recorte · preencha à mão · dobre ao meio", "Um na carteira, um na capa do telemóvel, um na trela do cão. O telemóvel pode não estar lá — o papel está."),
 "en": ("Cut out · fill in by hand · fold in half", "One in your wallet, one in the phone case, one on the dog's lead. Your phone may not be there — the paper will."),
 "ru": ("Вырежи · заполни ручкой · сложи пополам", "Одну в кошелёк, одну в чехол телефона, одну на поводок собаки. Телефона может не оказаться — бумажка будет."),
 "es": ("Recorte · rellene a mano · doble por la mitad", "Una en la cartera, otra en la funda del móvil, otra en la correa del perro. El móvil puede no estar — el papel, sí."),
 "de": ("Ausschneiden · von Hand ausfüllen · in der Mitte falten", "Eine ins Portemonnaie, eine in die Handyhülle, eine an die Hundeleine. Das Handy ist vielleicht nicht dabei — das Papier schon."),
}

CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:"IBM Plex Sans","DejaVu Sans",sans-serif;color:#1A1512}
.sheet{width:210mm;height:297mm;padding:12mm 12mm 10mm;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:5mm}
.top h1{font:700 15pt/1.2 Lora,Georgia,serif;margin:0;color:#B4410F}
.top p{margin:1.5mm 0 0;font-size:9.5pt;color:#5E5248;max-width:140mm}
.top b{font:700 9pt "DejaVu Sans Mono",monospace;color:#B4410F;white-space:nowrap}
.grid{flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:0}
.cell{border:0.4mm dashed #9C8E80;padding:5mm 6mm;display:flex;flex-direction:column;position:relative}
.half{flex:1;display:flex;flex-direction:column}
.half+.half{border-top:0.4mm dotted #B4410F;margin-top:3mm;padding-top:4mm}
.fold{position:absolute;right:2mm;top:50%;transform:translateY(-50%);font-size:7pt;color:#B4410F;writing-mode:vertical-rl}
.t{display:flex;gap:2.5mm;align-items:center;margin-bottom:2mm}
.t svg{width:9mm;height:9mm;flex:none}
.t h2{font:700 11.5pt/1.2 Lora,Georgia,serif;margin:0;color:#B4410F}
.f{font-size:9pt;color:#5E5248;border-bottom:0.3mm solid #C9BBAE;padding:4.2mm 0 0.8mm}
.sos{margin-top:auto;display:flex;justify-content:space-between;align-items:center;padding-top:3mm}
.sos span{font:700 13pt Lora,Georgia,serif;color:#B4410F}
.sos small{font-size:7pt;color:#9C8E80}
"""

TRI = ('<svg viewBox="0 0 100 100" fill="none" stroke="#B4410F" stroke-width="7" stroke-linecap="round" '
       'stroke-linejoin="round"><path d="M50 16 L80 68 L20 68 Z"/><path d="M50 36 L50 50"/><path d="M50 59 L50 59"/>'
       '<path d="M20 86 Q30 80 40 86 Q50 92 60 86 Q70 80 80 86"/></svg>')


def card_text(L):
    s = io.open("_src/i18n/clic.%s.js" % L, encoding="utf-8").read()
    m = re.search(r'card:\{t:"([^"]*)",l:(\[[^\]]*\]),f:"([^"]*)"\}', s)
    return m.group(1), json.loads(m.group(2)), m.group(3)


def html(L):
    t, lines, f = card_text(L)
    one = ('<div class="cell"><span class="fold">✂ · ↕</span>'
           '<div class="half"><div class="t">%s<h2>🔑 %s</h2></div>%s</div>'
           '<div class="half">%s<div class="sos"><span>%s</span><small>ajuda.seedwave.pt/clic</small></div></div></div>') % (
        TRI, t, "".join('<div class="f">%s:</div>' % x for x in lines[:3]),
        "".join('<div class="f">%s:</div>' % x for x in lines[3:]), f)
    h1, p = HEAD[L]
    return ('<!doctype html><html lang="%s"><head><meta charset="utf-8"><style>%s</style></head><body>'
            '<div class="sheet"><div class="top"><div><h1>%s</h1><p>%s</p></div><b>SOS · Clic!</b></div>'
            '<div class="grid">%s</div></div></body></html>') % (L, CSS, h1, p, one * 4)


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        for L in ("pt", "en", "ru", "es", "de"):
            pg.set_content(html(L), wait_until="load")
            pg.pdf(path="clic/cartoes-%s.pdf" % L, format="A4", print_background=True,
                   margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
            print("clic pdf:", L)
        b.close()
