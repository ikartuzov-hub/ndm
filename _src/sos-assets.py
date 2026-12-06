# -*- coding: utf-8 -*-
"""Иконки, OG-обложка и офлайн-воркер /sos/ — витрина экстренных гидов серии SOS (06.12.2026).
Значок — тот же треугольник с «!» + волна, #B4410F, что у /acidente/ и /clic/.

Запуск из корня репозитория:  python3 _src/sos-assets.py"""
import io, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "_src")
from sigma_assets import build as sigma, TRI_PATHS

ACC = (180, 65, 15); ACCS = (251, 230, 218)
BG = (250, 246, 241); INK = (26, 21, 18); SOFT = (94, 82, 72); WHITE = (255, 255, 255)
D = "/usr/share/fonts/truetype/dejavu/"; G = "/usr/share/fonts/truetype/google-fonts/"


def lora(sz):
    f = ImageFont.truetype(G + "Lora-Variable.ttf", sz)
    try:
        f.set_variation_by_axes([700])
    except Exception:
        pass
    return f


def og():
    import cairosvg
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im); X = 82
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><g fill="none" stroke="#B4410F" '
           'stroke-width="7" stroke-linecap="round" stroke-linejoin="round">%s'
           '<path d="M20 86 Q30 80 40 86 Q50 92 60 86 Q70 80 80 86"/></g></svg>') % "".join('<path d="%s"/>' % x for x in TRI_PATHS)
    big = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=330, output_height=330))).convert("RGBA")
    im.paste(big, (820, 120), big)
    d.text((X, 70), "S O S", font=ImageFont.truetype(D + "DejaVuSansMono-Bold.ttf", 26), fill=ACC)
    d.text((X, 130), "Quando algo", font=lora(66), fill=INK)
    d.text((X, 210), "corre mal", font=lora(66), fill=INK)
    pop = ImageFont.truetype(G + "Poppins-Regular.ttf", 28)
    bold = ImageFont.truetype(G + "Poppins-Bold.ttf", 28)
    d.text((X, 330), "Acidente de carro", font=bold, fill=INK)
    d.text((X, 372), "A porta fechou-se, a chave lá dentro", font=bold, fill=INK)
    d.text((X, 430), "Grátis · 5 línguas · sem rede", font=pop, fill=SOFT)
    d.rounded_rectangle([X, 500, X + 150, 556], radius=16, fill=ACC)
    d.text((X + 38, 506), "112", font=lora(40), fill=WHITE)
    d.text((X + 180, 514), "ajuda.seedwave.pt/sos", font=ImageFont.truetype(D + "DejaVuSansMono-Bold.ttf", 24), fill=ACC)
    im.save("sos/og-image.png")
    print("sos og ok")


SW = """/* nDm · SOS · /sos/ — офлайн: витрина остаётся в телефоне после первого открытия.
   Сеть первой (свежий текст), без сети — из кэша. */
var C='sos-v1';
self.addEventListener('install',function(e){self.skipWaiting();e.waitUntil(caches.open(C).then(function(c){
  return c.addAll(['/sos/','/sos/icon.svg','/sos/icon-192.png']).catch(function(){});}));});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(x){return x.indexOf('sos-')===0&&x!==C;}).map(function(x){return caches.delete(x);}));}).then(function(){return self.clients.claim();}));});
self.addEventListener('fetch',function(e){var r=e.request;if(r.method!=='GET')return;var u=new URL(r.url);
  if(u.origin!==location.origin||u.pathname.indexOf('/sos/')!==0)return;
  e.respondWith(fetch(r).then(function(res){if(res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp);});}return res;})
    .catch(function(){return caches.match(r,{ignoreSearch:true}).then(function(m){return m||caches.match('/sos/');});}));});
"""


if __name__ == "__main__":
    sigma("sos", "#B4410F", "#FBE6DA", "SOS", "/sos/", "tri")
    og()
    io.open("sos/sw.js", "w", encoding="utf-8").write(SW)
    print("sos sw ok")
