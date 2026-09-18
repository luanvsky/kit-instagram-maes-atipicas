"""Gera as artes do kit de Instagram — Diana Santos de Melo, psicanalista de maes atipicas."""

import os
import re

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "imagens")
F = r"C:\Windows\Fonts"
os.makedirs(OUT, exist_ok=True)

GEO_B = os.path.join(F, "georgiab.ttf")
GEO_I = os.path.join(F, "georgiai.ttf")
SEG = os.path.join(F, "segoeui.ttf")
SEG_L = os.path.join(F, "segoeuil.ttf")
SEG_SL = os.path.join(F, "segoeuisl.ttf")

CREAM = (247, 243, 236)
SAGE_TINT = (231, 238, 228)
DEEP = (44, 66, 53)
INK = (43, 58, 50)
INK_SOFT = (92, 104, 95)
ACCENT = (80, 110, 85)  # texto: contraste 5,1:1 sobre o creme
ACCENT_DECO = (122, 152, 125)  # apenas linhas e losango decorativos
ON_DEEP = (245, 241, 233)
INK_ON_DEEP = (223, 234, 217)
ACCENT_ON_DEEP = (186, 208, 178)

NAME = "Diana Santos de Melo"
ROLE = "Psicanalista"
PHONE = "(79) 9 9816-9562"

EMOJI = re.compile(
    "[\U0001f000-\U0001faff\U00002600-\U000027bf\U00002b00-\U00002bff\U0000fe0f\U0001f1e6-\U0001f1ff]"
)

TYPES = {
    "kicker": {
        "path": SEG_SL,
        "size": 29,
        "leading": 1.3,
        "after": 32,
        "tracking": 6.5,
        "align": "center",
        "color": "accent",
        "upper": True,
    },
    "headline": {
        "path": GEO_B,
        "size": 84,
        "leading": 1.17,
        "after": 38,
        "tracking": 0,
        "align": "center",
        "color": "ink",
    },
    "lead": {
        "path": GEO_I,
        "size": 58,
        "leading": 1.34,
        "after": 34,
        "tracking": 0,
        "align": "center",
        "color": "ink",
    },
    "para": {
        "path": SEG,
        "size": 41,
        "leading": 1.55,
        "after": 28,
        "tracking": 0,
        "align": "left",
        "color": "ink",
    },
    "bullet": {
        "path": SEG,
        "size": 41,
        "leading": 1.5,
        "after": 32,
        "tracking": 0,
        "align": "left",
        "color": "ink",
    },
    "quote": {
        "path": GEO_I,
        "size": 60,
        "leading": 1.34,
        "after": 0,
        "tracking": 0,
        "align": "center",
        "color": "ink",
    },
    "cta": {
        "path": GEO_B,
        "size": 52,
        "leading": 1.32,
        "after": 30,
        "tracking": 0,
        "align": "center",
        "color": "ink",
    },
    "small": {
        "path": SEG_L,
        "size": 33,
        "leading": 1.48,
        "after": 0,
        "tracking": 0,
        "align": "center",
        "color": "soft",
    },
}

_fc = {}


def fnt(path, size):
    key = (path, size)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(path, size)
    return _fc[key]


def clean(t):
    return re.sub(r"\s+", " ", EMOJI.sub("", t)).strip()


def wrap(text, f, max_w, draw):
    out = []
    for para in text.split("\n"):
        para = para.strip()
        if not para:
            continue
        line = ""
        for word in para.split():
            probe = (line + " " + word).strip()
            if draw.textlength(probe, font=f) <= max_w or not line:
                line = probe
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


def tracked_w(draw, text, f, tracking):
    return sum(draw.textlength(c, font=f) + tracking for c in text) - tracking


def draw_tracked(draw, text, f, x, y, color, tracking):
    for c in text:
        draw.text((x, y), c, font=f, fill=color)
        x += draw.textlength(c, font=f) + tracking


def blocks_of(spec):
    out = []
    for b in spec.get("blocks", []):
        kind = b[0]
        if kind == "rule":
            out.append(("rule", "", ""))
        elif kind == "num":
            out.append(("bullet", clean(b[1][1]), b[1][0]))
        elif kind == "bullet":
            out.append(("bullet", clean(b[1]), "\u2014"))
        else:
            out.append((kind, clean(b[1]), ""))
    return out


def plan_for(blocks, spec, scale, width, draw):
    plans = []
    total = 0
    left = spec.get("align", "left")
    for kind, text, marker in blocks:
        if kind == "rule":
            h = 118 * scale
            plans.append({"kind": kind, "h": h})
            total += h
            continue
        conf = dict(TYPES[kind])
        conf.update(spec.get("type_over", {}).get(kind, {}))
        f = fnt(conf["path"], max(12, int(conf["size"] * scale)))
        indent = int(50 * scale) if kind == "bullet" else 0
        lines = wrap(text, f, width - indent, draw)
        lh = f.size * conf["leading"]
        align = conf["align"] if kind in ("kicker", "headline", "lead", "quote", "cta", "small") else left
        plans.append(
            {
                "kind": kind,
                "f": f,
                "lines": lines,
                "indent": indent,
                "lh": lh,
                "after": conf["after"] * scale,
                "align": align,
                "marker": marker,
                "tracking": conf["tracking"] * scale,
            }
        )
        total += lh * len(lines) + conf["after"] * scale
    return plans, total


def paint(draw, plans, top, width, left, dark):
    ink = INK_ON_DEEP if dark else INK
    soft = (198, 212, 194) if dark else INK_SOFT
    acc = ACCENT_ON_DEEP if dark else ACCENT
    colors = {"ink": ink, "soft": soft, "accent": acc}
    deco = ACCENT_ON_DEEP if dark else ACCENT_DECO
    y = top
    for p in plans:
        if p["kind"] == "rule":
            cy = y + p["h"] / 2
            cx = left + width / 2
            draw.line([(cx - 48, cy), (cx - 12, cy)], fill=deco, width=2)
            draw.line([(cx + 12, cy), (cx + 48, cy)], fill=deco, width=2)
            d = 7
            draw.polygon([(cx, cy - d), (cx + d, cy), (cx, cy + d), (cx - d, cy)], fill=deco)
            y += p["h"]
            continue
        conf = TYPES[p["kind"]]
        color = colors[conf["color"]]
        if p["kind"] == "kicker":
            line = p["lines"][0].upper()
            x = (
                left + (width - tracked_w(draw, line, p["f"], p["tracking"])) / 2
                if p["align"] == "center"
                else left
            )
            draw_tracked(draw, line, p["f"], x, y, acc, p["tracking"])
            y += p["lh"] + p["after"]
            continue
        marker_font = fnt(GEO_B if p["marker"].endswith(".") else SEG, max(12, int(p["f"].size * 0.95)))
        for line in p["lines"]:
            if p["kind"] == "bullet":
                draw.text((left, y), p["marker"], font=marker_font, fill=acc)
                draw.text((left + p["indent"], y), line, font=p["f"], fill=ink)
            elif p["align"] == "center":
                w = draw.textlength(line, font=p["f"])
                draw.text((left + (width - w) / 2, y), line, font=p["f"], fill=color)
            else:
                draw.text((left, y), line, font=p["f"], fill=color)
            y += p["lh"]
        y += p["after"]
    return y


def render(spec, largura, altura, ztop, zbot, dark=False, index=None, total=None):
    bg = spec.get("bg", DEEP if dark else CREAM)
    img = Image.new("RGB", (largura, altura), bg)
    draw = ImageDraw.Draw(img)
    if spec.get("frame"):
        draw.rectangle([56, 56, largura - 56, altura - 56], outline=DEEP, width=3)
    margin = 124 if not spec.get("frame") else 158
    width = largura - margin * 2
    blocks = blocks_of(spec)
    scale = 1.0
    plans, total_h = plan_for(blocks, spec, scale, width, draw)
    while total_h > (zbot - ztop) and scale > 0.45:
        scale -= 0.02
        plans, total_h = plan_for(blocks, spec, scale, width, draw)
    valign = spec.get("valign", "center")
    free = (zbot - ztop) - total_h
    top = ztop + (free / 2 if valign == "center" else (free / 3 if valign == "middle" else 0))
    paint(draw, plans, top, width, margin, dark)
    draw_footer(draw, largura, altura, dark, index, total)
    return img


def draw_footer(draw, largura, altura, dark, index, total):
    ink = INK_ON_DEEP if dark else INK_SOFT
    acc = ACCENT_ON_DEEP if dark else ACCENT
    muted = (110, 130, 114) if dark else (188, 196, 188)
    y = altura - 116
    draw.line([(100, y - 42), (largura - 100, y - 42)], fill=muted, width=1)
    draw.text((100, y - 16), NAME, font=fnt(GEO_B, 33), fill=ink)
    draw.text((100, y + 28), ROLE, font=fnt(SEG_L, 29), fill=ink)
    draw.text(
        (largura - 100 - draw.textlength(PHONE, font=fnt(SEG_L, 29)), y + 8),
        PHONE,
        font=fnt(SEG_L, 29),
        fill=ink,
    )
    if index and total:
        seg = (largura - 200 - (total - 1) * 9) / total
        for i in range(total):
            x = 100 + i * (seg + 9)
            draw.rounded_rectangle(
                [x, altura - 50, x + seg, altura - 44], radius=3, fill=acc if i == index - 1 else muted
            )


def make_set(prefix, specs, largura, altura, zone, dark=(), framed=()):
    paths = []
    for i, spec in enumerate(specs, 1):
        s = dict(spec)
        if i in framed:
            s["frame"] = True
        img = render(s, largura, altura, zone[0], zone[1], dark=(i in dark), index=i, total=len(specs))
        p = os.path.join(OUT, f"{prefix}-{i:02d}.png")
        img.save(p, "PNG")
        paths.append(p)
    return paths


def gallery(entries):
    """Escreve galeria.html para revisar/conferir todas as artes no navegador."""
    css = """
    :root{--cream:#f7f3ec;--ink:#2b3a32;--soft:#5c685f;--line:#dfe6dc}
    *{box-sizing:border-box}
    body{margin:0;background:var(--cream);color:var(--ink);
         font:16px/1.6 "Segoe UI",system-ui,sans-serif;padding:48px 4vw 80px}
    h1{font:600 40px/1.2 Georgia,serif;margin:0 0 8px}
    h2{font:600 26px/1.2 Georgia,serif;margin:56px 0 6px;border-top:1px solid var(--line);padding-top:32px}
    .sub,.nota{color:var(--soft);max-width:70ch;margin:0 0 18px}
    .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:20px}
    figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}
    figure img{display:block;width:100%;height:auto}
    figcaption{font-size:12px;color:var(--soft);padding:8px 10px;text-align:center}
    """
    parts = [
        f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Artes do Instagram — Diana Santos de Melo</title><style>{css}</style></head>
<body><h1>Artes do Instagram</h1>
<p class="sub">Prontas para publicar: 1080 px de largura. Para salvar, clique com o botão
direito sobre a imagem e escolha “Salvar imagem como…”, ou use os arquivos da pasta
<code>imagens</code>. Dimensões: carrossel 1080×1350, Reel/Stories 1080×1920,
frases 1080×1080.</p>"""
    ]

    for title, nota, paths in entries:
        parts.append(f"<section><h2>{title}</h2>")
        if nota:
            parts.append(f'<p class="nota">{nota}</p>')
        parts.append('<div class="grid">')
        for p in paths:
            n = os.path.basename(p)
            parts.append(f'<figure><img src="imagens/{n}" alt="{n}"><figcaption>{n}</figcaption></figure>')
        parts.append("</div></section>")

    parts.append("</body></html>")
    out = os.path.join(BASE, "galeria.html")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(parts))
    return out


def contact_sheet(paths, out_name, cols=3, thumb_w=520):
    imgs = [Image.open(p) for p in paths]
    ratio = imgs[0].height / imgs[0].width
    tw, th = thumb_w, int(thumb_w * ratio)
    rows = (len(imgs) + cols - 1) // cols
    gap = 22
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * gap, rows * th + (rows + 1) * gap), (252, 250, 246))
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (gap + c * (tw + gap), gap + r * (th + gap)))
    p = os.path.join(OUT, out_name)
    sheet.save(p, "PNG")
    return p


# --------------------------------------------------------------- CARROSSEL 1
C1 = [
    {
        "align": "center",
        "bg": SAGE_TINT,
        "blocks": [
            ("kicker", "Psicanálise · Maternidade atípica"),
            ("headline", "Ninguém pergunta como está a mãe."),
        ],
    },
    {
        "align": "left",
        "valign": "middle",
        "blocks": [
            ("para", "Quando a suspeita chega — e depois o laudo — a vida inteira se reorganiza."),
            (
                "para",
                "Agenda, casa, trabalho, casamento, amizades. Tudo passa a girar em torno das necessidades do seu filho.",
            ),
        ],
    },
    {
        "align": "center",
        "valign": "middle",
        "bg": SAGE_TINT,
        "blocks": [
            ("para", "E no meio de tanta terapia, exame, fila de espera e opinião de todo mundo…"),
            ("para", "uma pergunta desaparece:"),
            ("rule",),
            ("lead", "“E você? Como você está?”"),
        ],
    },
    {
        "align": "left",
        "valign": "top",
        "blocks": [
            ("headline", "O que quase ninguém diz em voz alta:"),
            ("para", "A mãe atípica vive um luto."),
            ("bullet", "O luto do filho imaginado."),
            ("bullet", "Da maternidade que ela sonhou."),
            ("bullet", "Da versão de si mesma que ficou pelo caminho."),
        ],
    },
    {
        "align": "left",
        "valign": "middle",
        "bg": SAGE_TINT,
        "blocks": [
            ("para", "Esse luto não é fraqueza. Não é ingratidão. Não significa que você ama menos."),
            ("para", "É humano."),
            (
                "para",
                "E quando não encontra lugar para ser falado, ele vira culpa, exaustão, insônia, silêncio.",
            ),
        ],
    },
    {
        "align": "left",
        "valign": "top",
        "blocks": [
            ("headline", "A psicanálise oferece um lugar para isso."),
            ("para", "Uma escuta individual, sem julgamento, sem manual e sem fórmula pronta."),
            ("para", "Um espaço onde você não é a mãe que resolve. Você é a pessoa que sente."),
        ],
    },
    {
        "align": "center",
        "dark": True,
        "blocks": [
            ("kicker", "Um convite"),
            ("headline", "Você cuida de tudo e de todos."),
            ("rule",),
            ("cta", "Aqui, você é cuidada."),
            ("small", "Primeira conversa sem compromisso. Me manda “ESCUTA” no direct."),
        ],
    },
]

# --------------------------------------------------------------- CARROSSEL 2
C2 = [
    {
        "align": "center",
        "bg": SAGE_TINT,
        "blocks": [
            ("kicker", "Benefícios da análise"),
            ("headline", "O que a análise pode oferecer a uma mãe atípica"),
        ],
    },
    {
        "valign": "middle",
        "align": "left",
        "blocks": [
            ("kicker", "Benefício 1 de 5"),
            ("headline", "Um espaço que é só seu"),
            ("para", "50 minutos em que ninguém te pede nada."),
            ("para", "Sem lista, sem cobrança, sem culpa."),
        ],
    },
    {
        "valign": "middle",
        "align": "left",
        "bg": SAGE_TINT,
        "blocks": [
            ("kicker", "Benefício 2 de 5"),
            ("headline", "Um nome para o que você sente"),
            ("para", "Culpa, raiva, cansaço, medo, alívio."),
            ("para", "Sentimentos que parecem “proibidos” encontram um lugar seguro para existir."),
        ],
    },
    {
        "valign": "middle",
        "align": "left",
        "blocks": [
            ("kicker", "Benefício 3 de 5"),
            ("headline", "Recuperar sua voz"),
            (
                "para",
                "Voltar a reconhecer seus desejos, seus limites e o que é seu — e não apenas o que esperam de você.",
            ),
        ],
    },
    {
        "valign": "middle",
        "align": "left",
        "bg": SAGE_TINT,
        "blocks": [
            ("kicker", "Benefício 4 de 5"),
            ("headline", "Mais recurso para o dia a dia"),
            (
                "para",
                "Quando a mãe é escutada, ela costuma sustentar melhor o cotidiano, os limites e as decisões da família.",
            ),
        ],
    },
    {
        "align": "center",
        "dark": True,
        "blocks": [
            ("kicker", "Benefício 5 de 5"),
            ("headline", "Não estar sozinha nisso"),
            ("rule",),
            ("cta", "Você não precisa dar conta de tudo sozinha. Ninguém deveria."),
            ("small", "Online e presencial · Sessões de 50 minutos · Me manda “ESCUTA” no direct."),
        ],
    },
]

# --------------------------------------------------------------- POST 3 (OFERTA)
C3 = [
    {
        "align": "center",
        "bg": SAGE_TINT,
        "blocks": [
            ("kicker", "Análise para mães atípicas"),
            ("headline", "Um espaço de escuta para quem cuida e nunca é cuidada."),
        ],
    },
    {
        "align": "left",
        "valign": "top",
        "blocks": [
            ("kicker", "Para quem é"),
            ("bullet", "Mães de crianças autistas, com TDAH, com deficiência ou desenvolvimento atípico"),
            ("bullet", "Mães em processo de diagnóstico"),
            ("bullet", "Mães que se sentem exaustas, culpadas ou invisíveis"),
        ],
    },
    {
        "align": "left",
        "valign": "top",
        "bg": SAGE_TINT,
        "blocks": [
            ("kicker", "Como funciona"),
            ("bullet", "Sessões de 50 minutos"),
            ("bullet", "Online e presencial"),
            ("bullet", "Frequência combinada em conjunto"),
            ("bullet", "Sigilo absoluto"),
            ("bullet", "Sem julgamento e sem receita de bolo"),
        ],
    },
    {
        "align": "left",
        "valign": "top",
        "blocks": [
            ("kicker", "Como começa"),
            ("num", ("1.", "Você me chama no direct")),
            ("num", ("2.", "Marcamos uma primeira conversa")),
            ("num", ("3.", "Nessa conversa entendemos se faz sentido seguir juntas")),
            ("num", ("4.", "Se fizer, combinamos dia e horário")),
        ],
    },
    {
        "align": "left",
        "valign": "top",
        "bg": SAGE_TINT,
        "blocks": [
            ("kicker", "Por que comigo"),
            (
                "para",
                "Sou Diana Santos de Melo, psicanalista, com escuta voltada para a maternidade atípica.",
            ),
            ("para", "Mais do que teoria, eu ofereço presença, escuta e constância."),
        ],
    },
    {
        "align": "center",
        "dark": True,
        "blocks": [
            ("kicker", "Vagas abertas"),
            ("headline", "Você não precisa esperar chegar no limite."),
            ("rule",),
            ("cta", "Me manda “ESCUTA” no direct e eu te conto os próximos passos."),
            ("small", "Primeira conversa sem compromisso · Online e presencial"),
        ],
    },
]

# --------------------------------------------------------------- REEL / STORIES
REEL = [
    {
        "align": "center",
        "bg": SAGE_TINT,
        "blocks": [
            ("kicker", "Psicanálise · Mães atípicas"),
            ("headline", "O luto invisível das mães atípicas"),
            ("rule",),
            ("small", "Assista até o fim"),
        ],
    }
]

STORIES = [
    {
        "align": "center",
        "bg": SAGE_TINT,
        "blocks": [
            ("kicker", "Preciso te contar uma coisa"),
            ("headline", "Eu venho amadurecendo isso há meses…"),
        ],
    },
    {
        "align": "center",
        "blocks": [
            ("headline", "Existe uma mãe que é atendida por todo mundo… e escutada por ninguém."),
            ("rule",),
            ("small", "Você se identifica? Responde aqui com SIM."),
        ],
    },
    {
        "align": "center",
        "blocks": [
            ("kicker", "Novidade"),
            ("headline", "Abri minha agenda para análise com mães atípicas."),
            ("rule",),
            ("small", "Online e presencial · Sessões de 50 minutos · Primeira conversa sem compromisso"),
            ("small", "Me pergunta qualquer coisa por aqui."),
        ],
    },
    {
        "align": "center",
        "bg": SAGE_TINT,
        "blocks": [
            ("headline", "Não é terapia do seu filho. É o seu espaço de escuta."),
            ("rule",),
            ("small", "Sobre culpa, luto, cansaço, limites — e sobre quem você é além do cuidado."),
        ],
    },
    {
        "align": "center",
        "dark": True,
        "blocks": [
            ("headline", "Se você se reconheceu, me manda uma mensagem."),
            ("rule",),
            ("cta", "Uma palavra só: ESCUTA"),
            ("small", "(79) 9 9816-9562 · Responde este story ou chama no direct"),
        ],
    },
]

FRASES = [
    "Você não precisa dar conta de tudo sozinha. Ninguém deveria.",
    "Nem todo cansaço se resolve dormindo.",
    "Culpa não é prova de amor. Presença é.",
    "Seu filho precisa de uma mãe viva. Não de uma mãe perfeita.",
    "Pedir ajuda não é falhar. É reconhecer que você é humana.",
    "Não existe mãe que seja um problema a ser resolvido.",
    "Você pode amar profundamente e ainda assim estar exausta.",
    "A frase que mais ouço: “mas ele é minha vida”. E você, quem é?",
    "Escuta não é conselho. É o oposto de conselho.",
    "Você já passou tempo demais sendo só a mãe que resolve.",
    "Nem tudo se resolve com mais esforço.",
    "Raiva de mãe também é amor que não caberia em nenhum outro lugar.",
    "Ninguém te avisou que a maternidade atípica traria um luto também.",
    "Você não é uma má mãe por estar cansada.",
    "A maternidade atípica não vem com manual — mas vem com uma mãe que precisa ser escutada.",
]

if __name__ == "__main__":
    for f in os.listdir(OUT):
        if f.startswith("00-PREVIEW-"):
            os.remove(os.path.join(OUT, f))

    fs = [
        {
            "align": "center",
            "valign": "middle",
            "frame": True,
            "type_over": {"quote": {"size": 76 if len(f) < 46 else (66 if len(f) < 76 else 58)}},
            "bg": SAGE_TINT if i % 3 == 2 else CREAM,
            "blocks": [("quote", f)],
        }
        for i, f in enumerate(FRASES)
    ]

    sets = [
        (
            "carrossel1",
            "Carrossel 1 — “Ninguém pergunta como está a mãe” (7 telas)",
            C1,
            1080,
            1350,
            (150, 1225),
            (7,),
            3,
            520,
            "Use as telas na ordem. Legenda na seção 4 do kit.",
        ),
        (
            "carrossel2",
            "Carrossel 2 — “O luto do filho imaginado” (6 telas)",
            C2,
            1080,
            1350,
            (150, 1225),
            (6,),
            3,
            520,
            "Publicar 2 a 3 dias depois do Carrossel 1. Legenda na seção 5 do kit.",
        ),
        (
            "oferta",
            "Post de oferta do atendimento (6 telas)",
            C3,
            1080,
            1350,
            (150, 1225),
            (6,),
            3,
            520,
            "Só publicar depois de definir o valor da sessão. Legenda na seção 6 do kit.",
        ),
        (
            "reel",
            "Capa de Reel (1080×1920)",
            REEL,
            1080,
            1920,
            (380, 1540),
            (),
            1,
            400,
            "Use como capa do vídeo. Roteiro falado na seção 7 do kit.",
        ),
        (
            "story",
            "Stories (5 telas 1080×1920)",
            STORIES,
            1080,
            1920,
            (380, 1540),
            (5,),
            3,
            400,
            "Zona superior e inferior livres para figurinhas, enquete e link da bio.",
        ),
        (
            "frase",
            "Frases avulsas (15 telas 1080×1080)",
            fs,
            1080,
            1080,
            (150, 920),
            (),
            3,
            360,
            "Poste uma por vez, sempre com a legenda curta da seção 9 do kit.",
        ),
    ]

    entries = []
    for prefix, title, specs, W, H, zone, dark, cols, tw, nota in sets:
        paths = make_set(prefix, specs, W, H, zone, dark=dark)
        contact_sheet(paths, f"00-PREVIEW-{prefix}.png", cols=cols, thumb_w=tw)
        entries.append((title, nota, paths))

    gal = gallery(entries)
    print("OK ->", OUT)
    print("galeria:", gal)
    print("total de imagens:", len([f for f in os.listdir(OUT) if f.endswith(".png")]))
