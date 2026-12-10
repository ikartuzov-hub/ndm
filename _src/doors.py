# -*- coding: utf-8 -*-
"""«Три двери» над подвалом гидов ajuda (решение Игоря 10.12.2026).

Подвал (© SeedWave · Madeira · Igor Kartuzov) един на всех страницах и здесь не трогается.
Над ним у каждого гида свои три двери: «Рядом» (соседняя боль) · «Спроси Аватара» · третья (по теме).
Хаб и Мадейру в двери не ставим — они в подвале. Общая сетка nav/sw.js выключена с 10.12.2026.
Тексты — 5 языков; язык берётся из <html lang> (пререндер запекает каждый язык в HTML).
Ссылки (только из Реестра ссылок): гиды ajuda и Tenho quem — свой языковой адрес; прочие продукты — ?lang=; Аватар — /avatar/{lang}/.
События PostHog: door_view, door_click {guide, to, lang}.
Выбор дверей — Игорь 10.12.2026 («согласен полностью»). Источник текстов — seedwave-catalog nav/nav.json,
hub/projects.*.json и elka/ui.*.json; поправил там — поправь здесь.
"""
import json

# страница → (рядом, третья); средняя дверь — всегда Аватар
DOORS_PAGES = {
    "subsidio/index.html": ("cesd", "guias"),
    "cmd/index.html": ("cesd", "prazos"),
    "aima/index.html": ("cmd", "prazos"),
    "cesd/index.html": ("voos", "prazos"),
    "cesd/lite/index.html": ("voos", "prazos"),
    "acidente/index.html": ("carro", "quem"),
    "acidente/lite/index.html": ("carro", "quem"),
    "clic/index.html": ("acidente", "cmd"),
    "clic/lite/index.html": ("acidente", "cmd"),
    "renda/index.html": ("prazos", "apoios"),
}
GUIDE = {k: k.split("/")[0] for k in DOORS_PAGES}

DATA = {"items": {"cesd": {"url": {"kind": "ajuda", "slug": "cesd"}, "icon": "<svg viewBox=\"0 0 100 100\" xmlns=\"http://www.w3.org/2000/svg\" aria-hidden=\"true\"><rect width=\"100\" height=\"100\" rx=\"23\" fill=\"#EAF0FA\"/><g fill=\"none\" stroke=\"#1D4FA0\" stroke-width=\"7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M44 29 A21 21 0 1 0 44 61\"/><path d=\"M76 20 L76 70\"/><path d=\"M76 57 A12 12 0 1 1 52 57 A12 12 0 1 1 76 57\"/><path d=\"M20 86 Q30 80 40 86 Q50 92 60 86 Q70 80 80 86\"/></g></svg>", "t": {"pt": ["CESD", "Cartão Europeu de Seguro de Doença — grátis, em 10 minutos"], "en": ["EHIC", "European Health Insurance Card — free, in 10 minutes"], "ru": ["CESD", "Европейская медкарта — бесплатно, за 10 минут"], "es": ["TSE", "Tarjeta Sanitaria Europea — gratis, en 10 minutos"], "de": ["EHIC", "Europäische Krankenversicherungskarte — gratis, in 10 Minuten"]}}, "voos": {"url": {"kind": "ajuda", "slug": "subsidio"}, "icon": "<svg viewBox=\"0 0 100 100\" xmlns=\"http://www.w3.org/2000/svg\" aria-hidden=\"true\"><rect width=\"100\" height=\"100\" rx=\"23\" fill=\"#FBE9E2\"/><g fill=\"none\" stroke=\"#B23A0E\" stroke-width=\"7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M27 63 L69 24 Q75 19 77 21 Q79 24 74 30 L35 71\"/><path d=\"M52 40 L24 33\"/><path d=\"M60 48 L66 74\"/><path d=\"M33 64 L22 60\"/><path d=\"M36 67 L39 77\"/><path d=\"M20 86 Q30 80 40 86 Q50 92 60 86 Q70 80 80 86\"/></g></svg>", "t": {"pt": ["Subsídio de voos", "Residente da Madeira? O Estado devolve parte do bilhete"], "en": ["Flight subsidy", "Madeira resident? The State refunds part of your ticket"], "ru": ["Субсидия за перелёты", "Резидент Мадейры? Государство вернёт часть билета"], "es": ["Subsidio de vuelos", "¿Residente en Madeira? El Estado devuelve parte del billete"], "de": ["Flugzuschuss", "Madeira-Resident? Der Staat erstattet einen Teil des Tickets"]}}, "cmd": {"url": {"kind": "ajuda", "slug": "cmd"}, "icon": "<svg viewBox=\"0 0 100 100\" xmlns=\"http://www.w3.org/2000/svg\" aria-hidden=\"true\"><rect width=\"100\" height=\"100\" rx=\"23\" fill=\"#E0F2EE\"/><g fill=\"none\" stroke=\"#0E6E63\" stroke-width=\"7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M20 45 A14 14 0 1 0 48 45 A14 14 0 1 0 20 45\"/><path d=\"M48 45 L80 45\"/><path d=\"M70 45 L70 56\"/><path d=\"M79 45 L79 53\"/><path d=\"M20 86 Q30 80 40 86 Q50 92 60 86 Q70 80 80 86\"/></g></svg>", "t": {"pt": ["Chave Móvel Digital", "Número + PIN = a sua chave"], "en": ["Digital Mobile Key", "Number + PIN = your key"], "ru": ["Ключ CMD", "Номер + PIN = ваш ключ"], "es": ["Chave Móvel Digital", "Número + PIN = tu llave"], "de": ["Chave Móvel Digital", "Nummer + PIN = Ihr Schlüssel"]}}, "acidente": {"url": {"kind": "ajuda", "slug": "acidente"}, "icon": "<svg viewBox=\"0 0 100 100\" xmlns=\"http://www.w3.org/2000/svg\" aria-hidden=\"true\"><rect width=\"100\" height=\"100\" rx=\"23\" fill=\"#FBE6DA\"/><g fill=\"none\" stroke=\"#B4410F\" stroke-width=\"7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M50 16 L80 68 L20 68 Z\"/><path d=\"M50 34 L50 50\"/><path d=\"M50 59 L50 59\"/><path d=\"M20 86 Q30 80 40 86 Q50 92 60 86 Q70 80 80 86\"/></g></svg>", "t": {"pt": ["Acidente de carro", "8 passos e frases para mostrar"], "en": ["Car accident", "8 steps and phrases to show"], "ru": ["ДТП", "8 шагов и фразы для португальца"], "es": ["Accidente de coche", "8 pasos y frases para enseñar"], "de": ["Autounfall", "8 Schritte und Sätze zum Zeigen"]}}, "prazos": {"url": {"kind": "q", "base": "https://prazos.seedwave.pt/"}, "icon": "<svg viewBox=\"0 0 64 64\" xmlns=\"http://www.w3.org/2000/svg\" aria-hidden=\"true\"><rect width=\"64\" height=\"64\" rx=\"16\" fill=\"#D9890B\"/><path d=\"M24 46V16h11a9.5 9.5 0 0 1 0 19H24\" fill=\"none\" stroke=\"#1B1200\" stroke-width=\"6\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/><path d=\"M12 53c6.5-4 13-4 19.5 0s13 4 19.5 0\" fill=\"none\" stroke=\"#1B1200\" stroke-width=\"3.5\" stroke-linecap=\"round\"/></svg>", "t": {"pt": ["Prazos", "Nenhum prazo passa: SS, IRS, IVA"], "en": ["Deadlines", "No deadline slips: SS, IRS, VAT"], "ru": ["Сроки", "Ни один срок не пройдёт: SS, IRS, IVA"], "es": ["Plazos", "Ningún plazo se escapa: SS, IRS, IVA"], "de": ["Fristen", "Keine Frist verpasst: SS, IRS, IVA"]}}, "apoios": {"url": {"kind": "q", "base": "https://apoios.seedwave.pt/"}, "icon": "<svg viewBox=\"0 0 100 100\" fill=\"none\" stroke=\"#4C8DFF\" stroke-width=\"7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" xmlns=\"http://www.w3.org/2000/svg\" aria-hidden=\"true\"><rect width=\"100\" height=\"100\" rx=\"23\" fill=\"#E8F0FF\" stroke=\"none\"/><path d=\"M30 72 L50 16 L70 72\"/><path d=\"M37 52 Q43.5 46 50 52 Q56.5 58 63 52\"/><path d=\"M15 88 Q28 82 39 88 Q50 94 61 88 Q72 82 85 88\"/></svg>", "t": {"pt": ["Apoios", "Apoios à empresa na Madeira, explicados"], "en": ["Subsidies", "Business support in Madeira, explained"], "ru": ["Субсидии", "Поддержка бизнеса на Мадейре, по-человечески"], "es": ["Apoyos", "Apoyos a la empresa en Madeira, explicados"], "de": ["Förderung", "Unternehmensförderung auf Madeira, erklärt"]}}, "guias": {"url": {"kind": "q", "base": "https://g.seedwave.pt/"}, "icon": "<svg viewBox=\"0 0 100 100\" fill=\"none\" stroke=\"#E14B6A\" stroke-width=\"7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" xmlns=\"http://www.w3.org/2000/svg\"><rect width=\"100\" height=\"100\" rx=\"23\" fill=\"#FCE6EB\" stroke=\"none\"/><path d=\"M72 36 A26 26 0 1 0 72 64 L72 50 L54 50\"/><path d=\"M20 84 Q30 78 40 84 Q50 90 60 84 Q70 78 80 84\"/></svg>", "t": {"pt": ["Guias", "Madeira, Paris, Málaga — com plano para o dia"], "en": ["Guides", "Madeira, Paris, Málaga — with a plan for the day"], "ru": ["Гиды", "Мадейра, Париж, Малага — с планом на день"], "es": ["Guías", "Madeira, París, Málaga — con plan para el día"], "de": ["Guides", "Madeira, Paris, Málaga — mit Tagesplan"]}}, "carro": {"url": {"kind": "q", "base": "https://seedwave.pt/carro/"}, "icon": "<svg viewBox=\"0 0 100 100\" fill=\"none\" stroke=\"#E0623F\" stroke-width=\"7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" xmlns=\"http://www.w3.org/2000/svg\" aria-hidden=\"true\"><rect width=\"100\" height=\"100\" rx=\"23\" fill=\"#FDECE6\" stroke=\"none\"/><path d=\"M66 31 A21 21 0 1 0 66 59\"/><circle cx=\"75\" cy=\"25\" r=\"3\"/><path d=\"M14 84 Q26 78 38 84 Q50 90 62 84 Q74 78 86 84\"/></svg>", "t": {"pt": ["Tenho carro!", "Inspeção, IUC, seguro — lembro a tempo"], "en": ["I've got a car!", "Inspection, IUC, insurance — reminded on time"], "ru": ["У меня есть авто!", "Инспекция, IUC, страховка — напомню вовремя"], "es": ["¡Tengo coche!", "Inspección, IUC, seguro — aviso a tiempo"], "de": ["Ich hab ein Auto!", "Inspektion, IUC, Versicherung — rechtzeitig erinnert"]}}, "avatar": {"url": {"kind": "path", "base": "https://seedwave.pt/avatar/"}, "icon": "<img src=\"https://seedwave.pt/avatar/avatar-icon.svg\" alt=\"\" width=\"44\" height=\"44\" loading=\"lazy\">", "t": {"pt": ["Avatar SeedWave", "Faz uma pergunta — conta-te todos os projetos"], "en": ["SeedWave Avatar", "Ask a question — it knows every project"], "ru": ["Аватар SeedWave", "Задай вопрос — он расскажет обо всех проектах"], "es": ["Avatar SeedWave", "Haz una pregunta: te cuenta todos los proyectos"], "de": ["SeedWave-Avatar", "Stell eine Frage — er kennt alle Projekte"]}}, "quem": {"url": {"kind": "root", "base": "https://seedwave.pt/quem/"}, "icon": "<img src=\"https://seedwave.pt/quem/quem-icon.svg\" alt=\"\" width=\"44\" height=\"44\" loading=\"lazy\">", "t": {"pt": ["Tenho quem!", "Profissionais de confiança na Madeira, com tradução"], "en": ["Tenho quem!", "Trusted local pros in Madeira, with translation"], "ru": ["Tenho quem!", "Проверенные мастера Мадейры с переводом"], "es": ["Tenho quem!", "Profesionales de confianza en Madeira, con traducción"], "de": ["Tenho quem!", "Vertrauenswürdige Handwerker auf Madeira, mit Übersetzung"]}}}, "head": {"pt": ["Mais no SeedWave", "Projetos de uma pessoa e dos seus pilotos de IA."], "en": ["More from SeedWave", "Projects by one person and their AI pilots."], "ru": ["Ещё на SeedWave", "Проекты человека и его ИИ-пилотов."], "es": ["Más en SeedWave", "Proyectos de una persona y sus pilotos de IA."], "de": ["Mehr von SeedWave", "Projekte eines Menschen und seiner KI-Piloten."]}}

CSS = """<style>
.swdoors{box-sizing:border-box;max-width:560px;margin:36px auto 8px;padding:0 2px;text-align:left;
 font:400 16px/1.4 "IBM Plex Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink,#1A1512)}
.swdoors *{box-sizing:border-box}
.swdoors h2{margin:0 0 2px;font:600 20px/1.3 "IBM Plex Sans",system-ui,sans-serif;color:var(--ink,#1A1512)}
.swdoors .sub{margin:0 0 12px;font-size:14.5px;color:var(--ink-soft,#6B5C51)}
.swdoors a.door{display:flex;align-items:center;gap:14px;padding:12px;margin:8px 0;border:1px solid var(--line,#E5DCD3);border-radius:16px;
 background:var(--card,var(--surface,#fff));color:inherit;text-decoration:none;min-height:64px;transition:border-color .15s,transform .15s}
.swdoors a.door:hover,.swdoors a.door:focus-visible{border-color:var(--accent,#B23A0E);transform:translateY(-1px);outline:none}
.swdoors .ic{width:44px;height:44px;flex:none}
.swdoors .ic svg,.swdoors .ic img{width:44px;height:44px;border-radius:11px;display:block}
.swdoors b{display:block;font-weight:600}
.swdoors small{display:block;font-size:14px;color:var(--ink-soft,#6B5C51)}
.swdoors .ar{margin-left:auto;color:var(--accent,#B23A0E);font-weight:700}
@media(prefers-reduced-motion:reduce){.swdoors a.door{transition:none}.swdoors a.door:hover{transform:none}}
@media print{.swdoors{display:none}}
</style>
"""

JS = """<script>
(function(){
var D=%(data)s,box=document.getElementById('swDoors');if(!box)return;
var guide=box.getAttribute('data-guide');
function L(){var h=(document.documentElement.getAttribute('lang')||'pt').slice(0,2).toLowerCase();return D.head[h]?h:'pt';}
function href(id,k){var u=D.items[id].url,q='utm_source=ndm&utm_medium=door&utm_campaign='+guide;
  if(u.kind==='ajuda')return '/'+u.slug+'/'+(k==='pt'?'':k+'/')+'?'+q;
  if(u.kind==='path')return u.base+k+'/?'+q;
  if(u.kind==='root')return u.base+(k==='pt'?'':k+'/')+'?'+q;
  return u.base+'?lang='+k+'&'+q;}
function paint(){var k=L();var h=box.querySelector('h2'),s=box.querySelector('.sub');
  if(h.textContent!==D.head[k][0])h.textContent=D.head[k][0];if(s.textContent!==D.head[k][1])s.textContent=D.head[k][1];
  box.querySelectorAll('a.door').forEach(function(a){var id=a.getAttribute('data-door'),t=D.items[id].t[k]||D.items[id].t.pt;
    var b=a.querySelector('b'),m=a.querySelector('small');if(b.textContent!==t[0])b.textContent=t[0];if(m.textContent!==t[1])m.textContent=t[1];
    var v=href(id,k);if(a.getAttribute('href')!==v)a.setAttribute('href',v);});}
function tr(ev,p){try{window.swTrack&&window.swTrack(ev,p);}catch(e){}}
paint();
if(window.MutationObserver)new MutationObserver(paint).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
box.querySelectorAll('a.door').forEach(function(a){a.addEventListener('click',function(){tr('door_click',{guide:guide,to:a.getAttribute('data-door'),lang:L()});});});
if(window.IntersectionObserver){var seen=false,io=new IntersectionObserver(function(en){if(seen||!en[0].isIntersecting)return;seen=true;io.disconnect();
  var n=0;(function go(){if(window.swTrack)tr('door_view',{guide:guide,lang:L()});else if(n++<20)setTimeout(go,500);})();},{threshold:.5});io.observe(box);}
})();
</script>
"""


def _door(id_):
    it = DATA["items"][id_]
    t = it["t"]["pt"]
    u = it["url"]
    if u["kind"] == "ajuda":
        h = "/%s/" % u["slug"]
    elif u["kind"] == "path":
        h = u["base"] + "pt/"
    elif u["kind"] == "root":
        h = u["base"]
    else:
        h = u["base"] + "?lang=pt"
    return ('<a class="door" data-door="%s" href="%s"><span class="ic">%s</span>'
            '<span><b>%s</b><small>%s</small></span><span class="ar" aria-hidden="true">\u2192</span></a>'
            % (id_, h, it["icon"], t[0], t[1]))


def doors_block(p, s):
    """Три двери — прямо перед подвалом (после сторожа сроков и моста к Лису)."""
    p = p.replace("\\", "/")
    d = DOORS_PAGES.get(p)
    if not d or 'id="swDoors"' in s:
        return s
    i = s.find("<footer")
    if i < 0:
        return s
    near, third = d
    html = (CSS + '<nav class="swdoors" id="swDoors" data-guide="%s" aria-label="SeedWave">\n'
            '  <h2>%s</h2>\n  <p class="sub">%s</p>\n  %s\n  %s\n  %s\n</nav>\n'
            % (GUIDE[p], DATA["head"]["pt"][0], DATA["head"]["pt"][1], _door(near), _door("avatar"), _door(third))
            + JS % {"data": json.dumps(DATA, ensure_ascii=False)})
    return s[:i] + html + s[i:]
