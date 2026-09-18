"""
Monta a pasta `site\\` pronta para deploy na Vercel.

Le os arquivos do kit (esta mesma pasta), gera as paginas protegidas
(agenda.html / galeria.html com noindex), copia as 40 artes, cria
favicon.png, foto-perfil.jpg, og.png, robots.txt e vercel.json.

Uso:  python preparar_site.py
"""

import re
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = Path(__file__).resolve().parent
SITE = BASE / "site"
IMG_SRC = BASE / "imagens"
IMG_DST = SITE / "imagens"

# Paleta do site — tirada do perfil do Instagram (@_dianasilvas):
# creme + rosa-chá + lilás + ameixa (💜 🦋 🌷)
CREAM = (251, 246, 242)
BLUSH = (247, 232, 234)
LILAC = (239, 232, 243)
DEEP = (66, 42, 54)
INK = (59, 42, 51)
INK_SOFT = (110, 90, 99)
ACCENT = (131, 80, 106)
DECO = (203, 166, 180)
INK_ON_DEEP = (246, 235, 239)
ACCENT_ON_DEEP = (217, 185, 198)

# Re-tinta as paginas de trabalho (que nascem na paleta verde do kit)
# para a paleta do Instagram, so na copia publicada.
RETINT = {
    "#f7f3ec": "#fbf6f2",
    "#fbfaf7": "#f9f1f2",
    "#2b3a32": "#3b2a33",
    "#5c685f": "#6e5a63",
    "#dfe6dc": "#f0e3e5",
    "#506e55": "#83506a",
    "#e7eee4": "#f7e8ea",
    "#2c4235": "#422a36",
    "#7a987d": "#cba6b4",
    "#1f8a4c": "#1b7a43",  # verde do WhatsApp: escurecido p/ passar em AA
}

GEORGIA = r"C:\Windows\Fonts\georgiab.ttf"
GEORGIA_I = r"C:\Windows\Fonts\georgiai.ttf"
SEGOE = r"C:\Windows\Fonts\segoeui.ttf"
SEGOE_L = r"C:\Windows\Fonts\segoeuil.ttf"
SEGOE_SB = r"C:\Windows\Fonts\seguisb.ttf"

NOINDEX = '<meta name="robots" content="noindex,nofollow">'
VOLTAR = (
    '<div style="margin:0 0 18px;display:flex;gap:18px;flex-wrap:wrap">'
    '<a href="./" style="font:600 14px/1 \'Segoe UI\',sans-serif;color:#83506a;'
    'text-decoration:none">&larr; Voltar ao início do site</a>'
    '<a href="https://www.instagram.com/_dianasilvas/" target="_blank" rel="noopener" '
    "style=\"font:600 14px/1 'Segoe UI',sans-serif;color:#83506a;"
    'text-decoration:none">Instagram @_dianasilvas &nearr;</a></div>'
)


def retintar(html: str) -> str:
    """Troca a paleta verde do kit pela paleta do Instagram (so na copia do site)."""
    for velho, novo in RETINT.items():
        html = re.sub(re.escape(velho), novo, html, flags=re.IGNORECASE)
    return html


def proteger(nome: str, origem: Path, destino: Path) -> None:
    """Copia uma pagina de trabalho e deixa ela fora dos buscadores."""
    html = origem.read_text(encoding="utf-8")
    if NOINDEX not in html:
        html = html.replace("<head>", "<head>\n" + NOINDEX, 1)
    if VOLTAR not in html:
        html = html.replace("<body>", "<body>\n" + VOLTAR, 1)
    html = retintar(html)
    destino.write_text(html, encoding="utf-8", newline="\n")
    print(f"  {nome:14s} {len(html) / 1024:6.1f} KB  (noindex + paleta)")


def font(ttf: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(ttf, size)


def trk(draw, xy, texto, f, fill, space=0):
    """Desenha texto com espacamento entre letras (Pillow nao tem tracking)."""
    x, y = xy
    for ch in texto:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + space
    return x


def trk_w(draw, texto, f, space=0):
    return sum(draw.textlength(c, font=f) for c in texto) + space * (len(texto) - 1)


def gerar_retrato() -> None:
    """Foto de perfil do Instagram -> asset do site.

    O Instagram so entrega 150x150 sem login, entao a versao publicada e
    ampliada para 320x320 (LANCZOS) e recebe um leve sharpen.
    """
    origem = BASE / "foto-perfil.jpg"
    img = Image.open(origem).convert("RGB")
    img = img.resize((320, 320), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))
    img.save(SITE / "foto-perfil.jpg", quality=88, optimize=True)
    print(
        f"  foto-perfil.jpg  {origem.stat().st_size / 1024:.1f} KB "
        f"-> {(SITE / 'foto-perfil.jpg').stat().st_size / 1024:.1f} KB (320x320)"
    )


def colar_retrato(img: Image.Image, caixa: tuple, anel: int = 4) -> None:
    """Cola a foto de perfil recortada em circulo, com anel claro."""
    x, y, lado = caixa
    grande = lado * 4  # desenha grande e reduz: borda do circulo sem serrilhado
    foto = Image.open(SITE / "foto-perfil.jpg").convert("RGB")
    foto = foto.resize((grande, grande), Image.LANCZOS).convert("RGBA")

    mascara = Image.new("L", (grande, grande), 0)
    ImageDraw.Draw(mascara).ellipse([0, 0, grande - 1, grande - 1], fill=255)
    foto.putalpha(mascara)
    foto = foto.resize((lado, lado), Image.LANCZOS)

    img.paste(foto, (x, y), foto)
    ImageDraw.Draw(img).ellipse(
        [x - anel, y - anel, x + lado + anel, y + lado + anel], outline=DECO, width=anel
    )


def gerar_favicon() -> None:
    tam = 256
    img = Image.new("RGB", (tam, tam), DEEP)
    d = ImageDraw.Draw(img)
    f = font(GEORGIA, 168)
    txt = "D"
    bbox = d.textbbox((0, 0), txt, font=f)
    d.text(
        ((tam - (bbox[2] - bbox[0])) / 2 - bbox[0], (tam - (bbox[3] - bbox[1])) / 2 - bbox[1] - 6),
        txt,
        font=f,
        fill=CREAM,
    )
    d.rectangle([0, tam - 14, tam, tam], fill=DECO)
    img.save(SITE / "favicon.png")


def gerar_og() -> None:
    largura, altura = 1200, 630
    m = 96
    img = Image.new("RGB", (largura, altura), DEEP)
    d = ImageDraw.Draw(img)

    # textura discreta: faixa clara no rodape
    d.rectangle([0, altura - 12, largura, altura], fill=DECO)

    kick = font(SEGOE_SB, 22)
    trk(d, (m, 96), "MATERNIDADE  ·  AUTOCUIDADO  ·  ROTINA", kick, ACCENT_ON_DEEP, 4.5)

    h = font(GEORGIA, 78)
    d.text((m, 156), "Ninguém pergunta", font=h, fill=CREAM)
    d.text((m, 254), "como está a mãe.", font=h, fill=CREAM)

    d.rectangle([m, 380, m + 150, 382], fill=DECO)

    sub = font(SEGOE_L, 34)
    d.text((m, 418), "Escuta para mães de crianças neurodivergentes.", font=sub, fill=INK_ON_DEEP)

    nome = font(SEGOE, 27)
    d.text((m, 486), "Diana Santos de Melo", font=nome, fill=CREAM)
    x = m + d.textlength("Diana Santos de Melo", font=nome) + 18
    d.text((x, 486), "·  Psicanalista", font=font(SEGOE_L, 27), fill=ACCENT_ON_DEEP)
    d.text(
        (m, 536), "Instagram @_dianasilvas  ·  (79) 9 9816-9562", font=font(SEGOE_L, 27), fill=ACCENT_ON_DEEP
    )

    colar_retrato(img, (908, 200, 200))

    img.save(SITE / "og.png")


def escrever_hub() -> None:
    """Pagina privada (noindex) com os atalhos que so a Diana usa."""
    (SITE / "trabalho.html").write_text(
        """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Área de trabalho — Diana Santos de Melo</title>
<style>
  :root{--cream:#fbf6f2;--ink:#3b2a33;--soft:#6e5a63;--line:#f0e3e5;--accent:#83506a;--blush:#f7e8ea}
  *{box-sizing:border-box}
  body{margin:0;background:var(--cream);color:var(--ink);
       font:16px/1.6 "Segoe UI",system-ui,sans-serif;padding:48px 6vw 80px}
  h1{font:600 34px/1.2 Georgia,serif;margin:0 0 8px}
  p.sub{color:var(--soft);max-width:70ch;margin:0 0 32px}
  .grid{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));max-width:900px}
  a.card{display:block;background:#fff;border:1px solid var(--line);border-radius:16px;
         padding:24px;text-decoration:none;color:var(--ink)}
  a.card:hover{border-color:var(--accent);background:var(--blush)}
  a.card b{display:block;font:600 21px/1.3 Georgia,serif;margin:0 0 6px}
  a.card span{color:var(--soft);font-size:15px}
  .volta{margin-top:36px;font-size:14px}
  a{color:var(--accent)}
</style></head>
<body>
<h1>Área de trabalho</h1>
<p class="sub">Esta página é só sua: não aparece no Google nem nos buscadores
(assim como a agenda e a galeria). Salve o endereço nos favoritos do celular.</p>
<div class="grid">
  <a class="card" href="agenda"><b>Agenda diária — 21 dias</b>
    <span>Legenda, hashtags, stories e o botão que abre o WhatsApp já com o texto pronto.</span></a>
  <a class="card" href="galeria"><b>Artes prontas — 40 telas</b>
    <span>Para salvar no celular e publicar no Instagram.</span></a>
  <a class="card" href="kit.md"><b>Kit completo (texto)</b>
    <span>Estratégia, bio, legendas, respostas de DM e regras de conduta.</span></a>
  <a class="card" href="posts.txt"><b>Posts prontos para publicar</b>
    <span>Só o texto que vai na legenda, em ordem.</span></a>
  <a class="card" href="https://www.instagram.com/_dianasilvas/" target="_blank" rel="noopener">
    <b>Seu Instagram — @_dianasilvas</b>
    <span>Abrir o perfil para conferir se as legendas e as artes estão no mesmo tom do site.</span></a>
</div>
<p class="volta"><a href="./">&larr; Voltar ao site público</a></p>
</body></html>
""",
        encoding="utf-8",
        newline="\n",
    )
    for src, dst in (
        ("Kit-Instagram-Psicanalise-Maes-Atipicas.md", "kit.md"),
        ("Posts-Prontos-Para-Publicar.txt", "posts.txt"),
    ):
        shutil.copy2(BASE / src, SITE / dst)
    print("  trabalho.html + kit.md + posts.txt (noindex)")


def copiar_imagens() -> tuple:
    IMG_DST.mkdir(parents=True, exist_ok=True)
    copiadas, total = 0, 0
    for p in sorted(IMG_SRC.glob("*.png")):
        if p.name.startswith("00-PREVIEW"):
            continue  # previas de conferencia: nao vao para o site
        shutil.copy2(p, IMG_DST / p.name)
        copiadas += 1
        total += p.stat().st_size
    print(f"  {copiadas} artes copiadas ({total / 1024 / 1024:.1f} MB)")
    return copiadas, total


def escrever_config() -> None:
    (SITE / "robots.txt").write_text(
        "User-agent: *\n"
        "Disallow: /agenda\n"
        "Disallow: /agenda.html\n"
        "Disallow: /galeria\n"
        "Disallow: /galeria.html\n"
        "Disallow: /trabalho\n"
        "Disallow: /trabalho.html\n"
        "Disallow: /kit.md\n"
        "Disallow: /posts.txt\n"
        "Allow: /\n",
        encoding="utf-8",
        newline="\n",
    )

    (SITE / "vercel.json").write_text(
        """{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "cleanUrls": true,
  "headers": [
    {
      "source": "/imagens/(.*)",
      "headers": [
        { "key": "Cache-Control", "value": "public, max-age=31536000, immutable" }
      ]
    },
    {
      "source": "/(agenda|galeria|trabalho)",
      "headers": [
        { "key": "X-Robots-Tag", "value": "noindex, nofollow" }
      ]
    },
    {
      "source": "/(kit.md|posts.txt)",
      "headers": [
        { "key": "X-Robots-Tag", "value": "noindex, nofollow" },
        { "key": "Content-Type", "value": "text/plain; charset=utf-8" }
      ]
    }
  ]
}
""",
        encoding="utf-8",
        newline="\n",
    )
    print("  robots.txt + vercel.json")


def main() -> None:
    SITE.mkdir(exist_ok=True)
    print("-> paginas de trabalho")
    proteger("agenda.html", BASE / "Agenda-Diaria.html", SITE / "agenda.html")
    proteger("galeria.html", BASE / "galeria.html", SITE / "galeria.html")
    escrever_hub()

    print("-> imagens")
    copiar_imagens()

    print("-> imagens de marca")
    gerar_retrato()
    gerar_favicon()
    gerar_og()

    print("-> configuracao")
    escrever_config()

    faltando = [
        n
        for n in (
            "index.html",
            "agenda.html",
            "galeria.html",
            "trabalho.html",
            "kit.md",
            "posts.txt",
            "foto-perfil.jpg",
            "favicon.png",
            "og.png",
            "robots.txt",
            "vercel.json",
        )
        if not (SITE / n).exists()
    ]
    if faltando:
        raise SystemExit(f"ERRO: faltando {faltando}")
    print("\nOK - pasta site\\ pronta para deploy.")


if __name__ == "__main__":
    main()
