# -*- coding: utf-8 -*-
"""Пост-шаг сборки ajuda (после prerender.py). Идемпотентный — можно гонять сколько угодно.

1. Карточка сущности SeedWave — одна фраза на языке страницы под строкой © в подвале
   (PU-809; тексты те же, что в meta description Хаба seedwave.pt/hub/{язык}/).
2. Лайт-версии (…/lite/) — noindex,follow и вне sitemap: это сокращённые копии полных гидов
   на том же языке, Google считает их дублями и не берёт ни ту, ни другую.
3. Честный lastmod в sitemap: дата последнего коммита исходника гида, а не дата сборки
   (когда у всех адресов одна дата, Google перестаёт верить lastmod).
4. JSON-LD publisher → ссылка на единую сущность https://seedwave.pt/#organization.

Запуск: python3 _src/seo_post.py   (из корня репозитория)
"""
import io, os, re, subprocess

SITE = "https://ajuda.seedwave.pt"
ENTITY = {
    "pt": "SeedWave — estúdio de Igor Kartuzov no Funchal (Madeira): guias gratuitos sobre prazos, apoios e serviços públicos em Portugal e assistentes de IA para pequenos negócios, em 5 línguas.",
    "ru": "SeedWave — студия Игоря Картузова в Фуншале (Мадейра): бесплатные гиды по срокам, субсидиям и госуслугам Португалии и ИИ-помощники для малого бизнеса, на 5 языках.",
    "en": "SeedWave — Igor Kartuzov’s studio in Funchal, Madeira: free guides to deadlines, subsidies and public services in Portugal, and AI assistants for small businesses, in 5 languages.",
    "es": "SeedWave — el estudio de Igor Kartuzov en Funchal (Madeira): guías gratuitas sobre plazos, ayudas y servicios públicos en Portugal y asistentes de IA para pequeños negocios, en 5 idiomas.",
    "de": "SeedWave — das Studio von Igor Kartuzov in Funchal (Madeira): kostenlose Ratgeber zu Fristen, Förderungen und Behördengängen in Portugal und KI-Assistenten für kleine Unternehmen, in 5 Sprachen.",
}
ORG_ID = "https://seedwave.pt/#organization"
P_RE = re.compile(r'\n?<p class="entity-card"[^>]*>.*?</p>\n?', re.S)


def pages():
    for d, _, files in os.walk("."):
        if d.startswith(("./.git", "./_src")) or "index.html" not in files:
            continue
        yield os.path.join(d, "index.html")


def lang_of(html):
    m = re.search(r'<html[^>]*\blang="([a-zA-Z]+)', html)
    return (m.group(1).lower() if m else "pt")[:2]


def entity_footer(html):
    lang = lang_of(html)
    html = P_RE.sub("", html)
    p = ('\n<p class="entity-card" style="margin:10px auto 0;max-width:640px;font-size:13px;'
         'line-height:1.45;opacity:.85">%s</p>\n' % ENTITY.get(lang, ENTITY["pt"]))
    # последний подвал страницы
    i = html.rfind("</footer>")
    return html if i < 0 else html[:i] + p + html[i:]


def lite_noindex(path, html):
    if "/lite/" not in path.replace("\\", "/"):
        return html
    html = re.sub(r'\n?<meta name="robots"[^>]*>', "", html)
    return html.replace("<head>", '<head>\n<meta name="robots" content="noindex, follow">', 1)


def publisher(html):
    return html.replace('"publisher": {"@type": "Organization", "name": "SeedWave", "url": "https://seedwave.pt/"}',
                        '"publisher": {"@type": "Organization", "@id": "%s", "name": "SeedWave", "url": "https://seedwave.pt/"}' % ORG_ID)


def git_date(slug):
    files = ["_src/root-body.html", "index.html"] if slug == "" else ["_src/%s-*" % slug, "%s/index.html" % slug]
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--"] + files,
                             capture_output=True, text=True).stdout.strip()
    except Exception:
        out = ""
    return out


def sitemap():
    sm = io.open("sitemap.xml", encoding="utf-8").read()
    blocks = re.findall(r"  <url>.*?</url>\n", sm, re.S)
    keep, cache = [], {}
    for b in blocks:
        loc = re.search(r"<loc>([^<]+)", b).group(1)
        rel = loc[len(SITE) + 1:]
        if "/lite/" in "/" + rel:
            continue
        slug = rel.split("/")[0]
        if slug in ("en", "ru", "es", "de"):
            slug = ""
        if slug not in cache:
            cache[slug] = git_date(slug)
        if cache[slug]:
            b = re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod>%s</lastmod>" % cache[slug], b)
        keep.append(b)
    head = sm[:sm.index("  <url>")]
    io.open("sitemap.xml", "w", encoding="utf-8").write(head + "".join(keep) + "</urlset>\n")
    return len(blocks), len(keep)


if __name__ == "__main__":
    n = 0
    for f in pages():
        h0 = io.open(f, encoding="utf-8").read()
        h = publisher(lite_noindex(f, entity_footer(h0)))
        if h != h0:
            io.open(f, "w", encoding="utf-8").write(h)
            n += 1
    a, b = sitemap()
    try:
        import json
        ij = json.load(io.open("indexnow.json", encoding="utf-8"))
        ij["urlList"] = [u for u in ij["urlList"] if "/lite/" not in u]
        io.open("indexnow.json", "w", encoding="utf-8").write(json.dumps(ij, ensure_ascii=False, indent=2) + "\n")
    except Exception as e:
        print("indexnow.json не тронут:", e)
    print("seo_post: страниц изменено %d; sitemap %d → %d адресов (лайт-версии убраны)" % (n, a, b))
