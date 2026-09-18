"""Gera a agenda diaria de publicacao (21 dias) + pagina de apoio com botao WhatsApp.

Uso:  python gerar_agenda.py
Saida: Agenda-Diaria.md  e  Agenda-Diaria.html  (na mesma pasta)
"""

import datetime
import html
import os

BASE = os.path.dirname(os.path.abspath(__file__))
WA = "5579998169562"
INICIO = datetime.date(2026, 9, 17)  # Dia 1 do ciclo

HASHTAGS = [
    "#maesatipicas #maternidadeatipica #maesdeautistas #maesneurodivergentes "
    "#psicanalisedemaes #maternidade #culpamaterna #sergipe #aracaju "
    "#atendimentoonline #psicanalista",
    "#maesatipicasbrasil #maequeescuta #escutaanalitica #saudemental "
    "#exaustaoemocional #maedefilhoatipico #neurodiversidade #autismo #tdah "
    "#psicanalise #atendimentoonline #psicanalista",
    "#maternidadeatipica #maesatipicas #cansacomaterno #culpamaterna "
    "#lugarmaterno #escutaanalitica #maesdeautistas #neurodiversidade "
    "#sergipe #atendimentoonline #psicanalista",
]

D = [
    {
        "titulo": "Publicar o Carrossel 1 — “Ninguém pergunta como está a mãe” (7 telas)",
        "formato": "Feed — carrossel",
        "horario": "19h",
        "imagens": [f"carrossel1-{i:02d}.png" for i in range(1, 8)],
        "legenda": """A maternidade atípica não vem com manual.
Mas vem com uma mãe que precisa ser escutada.

Se você é mãe de uma criança neurodivergente, provavelmente já ouviu muito sobre o seu filho e quase nada sobre você.

Este espaço é sobre isso: sobre a mulher que existe para além do cuidado.

Se esse texto fez sentido para você, salva para ler depois e me conta nos comentários: qual foi a última vez que alguém te perguntou como VOCÊ estava?

Escuta online e presencial para mães atípicas.
Primeira conversa sem compromisso — link do perfil 🦋""",
        "stories": "Reposte a tela 1 com a figurinha “arrasta para o lado” e uma enquete: “Você já se sentiu assim?” SIM / MUITO.",
    },
    {
        "titulo": "Stories de lançamento (5 telas)",
        "formato": "Stories",
        "horario": "12h e 20h",
        "imagens": [f"story-{i:02d}.png" for i in range(1, 6)],
        "legenda": """ROTEIRO DOS 5 STORIES (na ordem):

1) Hoje eu preciso te contar uma coisa que eu venho amadurecendo há meses.
[enquete: Quer saber? | SIM / CLARO]

2) Existe uma mãe que é atendida por todo mundo... e escutada por ninguém.
[enquete: Você se identifica? | SIM / MUITO]

3) Por isso abri minha agenda para análise com mães atípicas. Online e presencial · sessões de 50 minutos · primeira conversa sem compromisso.
[caixa de perguntas: Me pergunta qualquer coisa]

4) Não é terapia do seu filho. É o SEU espaço de escuta — sobre culpa, luto, cansaço, limites e sobre quem você é além do cuidado.
[quiz: O que você mais sente hoje? | CULPA / EXAUSTÃO / SOLIDÃO]

5) Se você se reconheceu em algum desses, me manda uma mensagem. Uma palavra só: ESCUTA 🦋
[sticker de link para o WhatsApp]""",
        "stories": "Use as 5 telas na sequência, com no máximo 1h entre a primeira e a última.",
    },
    {
        "titulo": "Publicar o Carrossel 2 — benefícios da análise (6 telas)",
        "formato": "Feed — carrossel",
        "horario": "19h",
        "imagens": [f"carrossel2-{i:02d}.png" for i in range(1, 7)],
        "legenda": """Benefício não é promessa de cura — e é importante dizer isso.

A análise não vai “consertar” você, nem fazer o diagnóstico do seu filho desaparecer. O que ela oferece é outra coisa: um lugar onde a sua experiência tem valor.

Mães atípicas chegam muitas vezes dizendo “não tenho do que reclamar, ele é minha vida”. E descobrem que dá para amar profundamente e ainda assim estar exausta, triste, com raiva.

Essas duas coisas cabem na mesma pessoa. E é sobre caber que a análise trabalha.

Quer conversar sobre isso? Me chama no link do perfil 🦋""",
        "stories": "Publique a mesma tela 1 nos stories com a caixinha: “O que você mais precisa ouvir hoje?”.",
    },
    {
        "titulo": "Publicar o Reel — “O luto invisível das mães atípicas”",
        "formato": "Reel — use reel-01.png como capa",
        "horario": "20h",
        "imagens": ["reel-01.png"],
        "legenda": """ROTEIRO FALADO (30 a 45s):

[0-10s] “Ninguém pergunta como está a mãe.”
Texto na tela: Ninguém pergunta como está a mãe

[10-20s] “E ela vive um luto: do filho imaginado, da rotina que ela sonhou, da vida que ela achava que teria.”
Texto na tela: O luto do filho imaginado

[20-30s] “Esse luto não é fraqueza. Quando ele não tem onde ser dito, vira culpa, exaustão e silêncio.”
Texto na tela: Culpa, exaustão, silêncio

[30-40s] “É por isso que eu abri um espaço de análise só para mães atípicas. Se você se reconheceu, me manda ESCUTA.”
Texto na tela: Manda ESCUTA 🦋

Grave no fim da tarde, com luz natural de janela. Áudio em alta com volume baixo ou trilha instrumental calma.

LEGENDA DO POST:
O luto do filho imaginado existe — e quase ninguém fala dele.

Não é fraqueza e não significa que você ama menos. É humano. E precisa de um lugar para ser dito.

Escuta online e presencial para mães atípicas · sessões de 50 minutos 🦋""",
        "stories": "Poste o Reel nos stories no dia seguinte, com a caixinha “Me pergunta qualquer coisa”.",
    },
    {
        "titulo": "Stories respondendo as perguntas recebidas (conteúdo puro, sem venda)",
        "formato": "Stories",
        "horario": "12h e 20h",
        "imagens": [f"story-{i:02d}.png" for i in (2, 4)],
        "legenda": """ROTEIRO:
- Escolha 3 perguntas que chegaram na caixinha e responda uma por story, com a calma que você responderia no atendimento.
- Fale olhando para a câmera. Nada de venda neste dia: o objetivo é confiança.
- Termine com: “Se a sua pergunta não apareceu aqui, me manda de novo — eu respondo todas.”""",
        "stories": "Use story-02 e story-04 como fundo das respostas.",
    },
    {
        "titulo": "Publicar o post de oferta do atendimento (6 telas)",
        "formato": "Feed — carrossel",
        "horario": "19h",
        "imagens": [f"oferta-{i:02d}.png" for i in range(1, 7)],
        "legenda": """Abri minha agenda para atendimentos de análise com mães atípicas 🦋

Atendo online e presencial, sessões de 50 minutos. O trabalho é de escuta: a sua história, seus sentimentos e o que a maternidade atípica despertou em você.

Não é terapia do filho. É o seu espaço.
Não é um manual de como ser mãe. É onde você pode ser pessoa.

Primeira conversa sem compromisso, para entendermos juntas se faz sentido.

Me manda ESCUTA no direct ou no WhatsApp do perfil 🦋

[se ainda não decidiu o valor, não publique este post — resolva a seção 10-B do kit antes]""",
        "stories": "Stories de CTA: reposte a tela 6 com o sticker de link do WhatsApp e diga “3 vagas nesta semana”.",
    },
    {
        "titulo": "Frase do dia — “dar conta sozinha”",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-01.png"],
        "legenda": """“Você não precisa dar conta de tudo sozinha. Ninguém deveria.”

Tem uma diferença enorme entre “eu não dou conta” e “eu não dou conta sozinha”.

A primeira vira culpa. A segunda vira pedido de ajuda.

Mãe atípica costuma confundir as duas — e eu trabalho com essa separação, aos poucos, junto com você.

Me manda ESCUTA no direct ou no WhatsApp do perfil 🦋""",
        "stories": "Reposte a frase nos stories e abra votação: “Você já disse ‘eu dou conta’ essa semana?” SIM / HOJE MESMO.",
    },
    {
        "titulo": "Frase do dia — cansaço que não passa dormindo",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-02.png"],
        "legenda": """“Nem todo cansaço se resolve dormindo.”

Existe o cansaço do corpo. E existe o cansaço de quem está de plantão há anos, sem folga e sem dizer em voz alta o que sente.

Esse segundo não passa com uma noite de sono. Ele passa a ser dito.

É disso que a análise cuida.

Primeira conversa sem compromisso — link do perfil 🦋""",
        "stories": "Stories: “Quantas horas você dormiu ontem?” com figurinha de número.",
    },
    {
        "titulo": "Frase do dia — culpa não é prova de amor",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-03.png"],
        "legenda": """“Culpa não é prova de amor. Presença é.”

A culpa chega dizendo que é sinal de que você ama. Mas ela cobra caro: consome justamente a energia que você usaria para estar presente.

Quando a culpa encontra um lugar para ser falada, ela perde força — e sobra mais mãe para o dia a dia.

Escuta online e presencial para mães atípicas · online e presencial, sessões de 50 minutos 🦋""",
        "stories": "Stories: “Qual culpa mais te visita?” com caixinha de perguntas.",
    },
    {
        "titulo": "Frase do dia — mãe viva, não perfeita",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-04.png"],
        "legenda": """“Seu filho precisa de uma mãe viva. Não de uma mãe perfeita.”

Nenhuma criança precisa de uma mãe que nunca erra. Precisa de uma mãe que existe — com nome, desejo, cansaço e voz própria.

Cuidar de você não é tirar do seu filho. É o que garante que você continue ali.

Me chama no link do perfil para a primeira conversa 🦋""",
        "stories": "Stories: reposte a frase e pergunte “o que você faz só por você hoje?”.",
    },
    {
        "titulo": "Frase do dia — pedir ajuda não é falhar",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-05.png"],
        "legenda": """“Pedir ajuda não é falhar. É reconhecer que você é humana.”

Na maternidade atípica, a mãe costuma virar a única estrutura que não pode falhar. Ninguém sustenta esse lugar por muito tempo — e não deveria precisar sustentar.

Pedir ajuda não é abandonar o seu filho. É escolher continuar com o que você tem, em vez de tentar continuar com o que não existe mais.

Qual foi a última vez que você pediu ajuda? Me conta nos comentários 🦋""",
        "stories": "Stories: encerre com o sticker de link do WhatsApp (“primeira conversa sem compromisso”).",
    },
    {
        "titulo": "Frase do dia — não existe mãe que seja um problema",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-06.png"],
        "legenda": """“Não existe mãe que seja um problema a ser resolvido.”

Existe uma mãe sobrecarregada, com uma história que ninguém perguntou, vivendo um luto que ninguém nomeou.

A análise não chega para consertar você. Ela chega para escutar.

É esse o meu trabalho: escuta de mães atípicas, online e presencial 🦋""",
        "stories": "Stories: “Você já se sentiu um problema para resolver?” com enquete SIM / ÀS VEZES.",
    },
    {
        "titulo": "Frase do dia — amar e estar exausta",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-07.png"],
        "legenda": """“Você pode amar profundamente e ainda assim estar exausta.”

Amar e não aguentar mais cabem na mesma pessoa — e na mesma semana.

Quem tenta escolher uma das duas acaba mentindo para si: ou “sou ingrata”, ou “não aguento nada”.

Na escuta, as duas podem existir juntas. E quando isso acontece, costuma vir um alívio que nenhum conselho dava.

Link do perfil para a primeira conversa, sem compromisso 🦋""",
        "stories": "Stories: reposte a frase e pergunte “o que ninguém te deixa dizer em voz alta?”.",
    },
    {
        "titulo": "Frase do dia — “mas ele é minha vida”",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-08.png"],
        "legenda": """“A frase que mais ouço: ‘mas ele é minha vida’. E você, quem é?”

Essa resposta costuma vir em branco. E o branco assusta.

Não porque ela deixou de ser alguém — mas porque ninguém perguntou isso a ela nos últimos anos.

Esse é um dos primeiros lugares onde a análise começa.

Se essa pergunta te incomodou, é sinal de que vale conversar. Link do perfil 🦋""",
        "stories": "Stories: mesma pergunta na caixinha — “E você, quem é?”.",
    },
    {
        "titulo": "Frase do dia — escuta não é conselho",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-09.png"],
        "legenda": """“Escuta não é conselho. É o oposto de conselho.”

Você provavelmente já recebeu muitos: dorme quando ele dormir, sai mais, não pensa nisso, é só uma fase.

Conselho fecha a conversa. Escuta abre.

Na análise, o assunto é você — e não o que você deveria estar fazendo.

Quer entender como funciona? Me chama no link do perfil 🦋""",
        "stories": "Stories: “Qual conselho você mais ouviu e não aguentava mais?” com caixinha.",
    },
    {
        "titulo": "Frase do dia — a mãe que resolve",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-10.png"],
        "legenda": """“Você já passou tempo demais sendo só a mãe que resolve.”

Resolver terapia, escola, laudo, rotina, crise, futuro. Tudo pensado, tudo antecipado, tudo organizado — quase sempre por você.

E a mulher que fazia tudo isso, o que ela queria? Essa pergunta também tem lugar aqui.

Espaço de escuta para mães atípicas · link do perfil 🦋""",
        "stories": "Stories: “Quem cuida de você?” com caixinha de respostas.",
    },
    {
        "titulo": "Frase do dia — nem tudo se resolve com mais esforço",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-11.png"],
        "legenda": """“Nem tudo se resolve com mais esforço.”

A maternidade atípica ensina a mãe que, se ainda não deu certo, é porque ela não se esforçou o suficiente.

Não é isso. Existe um limite, e ele é humano.

Reconhecer esse limite não é desistir do seu filho — é parar de se destruir para provar amor.

Primeira conversa sem compromisso no link do perfil 🦋""",
        "stories": "Stories: “O que você já tentou fazer ‘só com mais esforço’?”.",
    },
    {
        "titulo": "Frase do dia — raiva de mãe",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-12.png"],
        "legenda": """“Raiva de mãe também é amor que não caberia em nenhum outro lugar.”

Sentir raiva não anula o amor. A raiva aparece justamente onde o amor encontrou um limite.

Sentimentos que parecem proibidos, quando ditos em voz alta e sem julgamento, perdem a força de virar sintoma — insônia, aperto no peito, explosão no fim do dia.

É esse lugar que eu ofereço: escuta, online e presencial 🦋""",
        "stories": "Stories: “O que você sente e acha que não pode sentir?” com caixinha.",
    },
    {
        "titulo": "Frase do dia — o luto da maternidade atípica",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-13.png"],
        "legenda": """“Ninguém te avisou que a maternidade atípica traria um luto também.”

O luto do filho imaginado: da maternidade que você sonhou, das festinhas, das conversas, da versão de você mesma que ficou pelo caminho.

Esse luto não é fraqueza e não significa que você ama menos. Ele só precisa de um lugar para ser dito.

Se ninguém nunca te perguntou sobre isso, me chama no link do perfil 🦋""",
        "stories": "Stories: reposte a frase e escreva “se isso te tocou, responde esse story que eu te leio”.",
    },
    {
        "titulo": "Frase do dia — você não é uma má mãe por estar cansada",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-14.png"],
        "legenda": """“Você não é uma má mãe por estar cansada.”

Cansaço não é medida de amor. É medida de carga.

Se você está exausta, o problema provavelmente não é você — é o quanto você vem carregando praticamente sozinha.

Vamos falar sobre essa carga? Primeira conversa sem compromisso, link do perfil 🦋""",
        "stories": "Stories: enquete “Como você está hoje?” EXAUSTA / RESISTINDO / MELHORANDO.",
    },
    {
        "titulo": "Frase do dia — a mãe que precisa ser escutada (fechamento + oferta)",
        "formato": "Feed — frase",
        "horario": "19h",
        "imagens": ["frase-15.png"],
        "legenda": """“A maternidade atípica não vem com manual — mas vem com uma mãe que precisa ser escutada.”

É essa mãe que eu atendo: escuta individual para mães atípicas, online e presencial, sessões de 50 minutos, sigilo absoluto.

Não é terapia do seu filho. É o seu espaço — para falar do cansaço, da culpa, do luto, dos limites e de quem você é além do cuidado.

A primeira conversa é sem compromisso. Me manda ESCUTA no direct ou no WhatsApp do perfil 🦋""",
        "stories": "Stories: reposte a tela 1 do post de oferta + sticker de link. Depois recomece o ciclo de 21 dias.",
    },
]


def data_do_dia(i):
    return INICIO + datetime.timedelta(days=i - 1)


def pacote(dia):
    """Texto pronto para colar no WhatsApp."""
    return (
        f"*DIA {dia['dia']} — {dia['data']} — {dia['horario']}*\n\n"
        f"*{dia['titulo']}*\n"
        f"*Formato:* {dia['formato']}\n\n"
        f"*Imagens:* {', '.join(dia['imagens'])}\n\n"
        f"*Legenda / roteiro:*\n{dia['legenda']}\n\n"
        f"*Hashtags:*\n{dia['hashtags']}\n\n"
        f"*Stories de hoje:* {dia['stories']}"
    )


def build_dias():
    out = []
    for i, d in enumerate(D, 1):
        d = dict(d)
        d["dia"] = i
        d["data"] = data_do_dia(i).strftime("%d/%m/%Y")
        d["semana"] = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"][data_do_dia(i).weekday()]
        d["hashtags"] = HASHTAGS[(i - 1) % len(HASHTAGS)]
        out.append(d)
    return out


def write_md(dias):
    lines = [
        "# Agenda Diária de Publicação — 21 dias",
        "",
        "Este arquivo é o seu roteiro dia a dia: o que postar, que imagem usar,",
        "a legenda pronta, as hashtags e a sugestão de stories.",
        "",
        f"- **Início:** {INICIO.strftime('%d/%m/%Y')} (Dia 1) — **fim:** {dias[-1]['data']} (Dia 21)",
        "- **Ciclo:** depois do Dia 21, volte ao Dia 1. A repetição é o que vende.",
        "- **Legendas em texto puro**, prontas para colar no Instagram e no WhatsApp.",
        "- As imagens estão na pasta `imagens` (nomes iguais aos citados aqui).",
        "- Quer ver tudo com botão de copiar e link do WhatsApp? Abra `Agenda-Diaria.html`.",
        "- Não sabe em que dia do ciclo você está? O `Agenda-Diaria.html` calcula sozinho",
        "  e marca o dia de hoje no topo da página.",
        "- Quer mudar alguma legenda? Edite `gerar_agenda.py` e rode `python gerar_agenda.py`.",
        "",
        "---",
        "",
    ]
    for d in dias:
        lines += [
            f"## Dia {d['dia']} — {d['data']} ({d['semana']}) · {d['horario']}",
            "",
            f"**{d['titulo']}**",
            "",
            f"**Formato:** {d['formato']}",
            "",
            f"**Imagens:** {', '.join('`' + i + '`' for i in d['imagens'])}",
            "",
            "**Legenda / roteiro:**",
            "",
            "```",
            d["legenda"],
            "```",
            "",
            "**Hashtags:**",
            "",
            "```",
            d["hashtags"],
            "```",
            "",
            f"**Stories de hoje:** {d['stories']}",
            "",
            "---",
            "",
        ]
    lines += [
        "## Como enviar isso para o seu WhatsApp",
        "",
        "Não existe forma de um assistente publicar ou mandar mensagem no seu WhatsApp",
        "sem acesso à sua conta. O caminho seguro é este:",
        "",
        "1. Abra `Agenda-Diaria.html` no navegador (celular ou computador).",
        "2. Clique em **Copiar mensagem do dia** — o texto vai para a área de transferência.",
        "3. Clique em **Abrir WhatsApp** — abre a conversa com o texto já escrito",
        "   (escolha “Mensagem para você mesma” para guardar, ou envie para uma cliente).",
        "4. Anexe a imagem do dia (indicada na mensagem) e envie.",
        "",
        "Cada dia leva menos de um minuto.",
        "",
        "## Regras que valem todos os dias",
        "",
        "- Nunca escreva “Psicóloga”, “CRP”, “psicoterapia” ou “tratamento psicológico”.",
        "  Você é **psicanalista** e presta **análise / escuta** — isso te protege.",
        "- Nunca prometa cura, prazo ou resultado, nem fale do autismo como algo a ser",
        "  “vencido”. Você escuta a mãe, não trata o filho.",
        "- Nada de nome, foto ou história de paciente sem autorização por escrito.",
        "- Não faça disparo em massa no Direct: conteúdo → interação → conversa.",
        "- Publique mesmo nos dias em que ninguém responder. O algoritmo premia constância.",
        "",
    ]
    p = os.path.join(BASE, "Agenda-Diaria.md")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    return p


def write_html(dias):
    css = """
    :root{--cream:#f7f3ec;--ink:#2b3a32;--soft:#5c685f;--line:#dfe6dc;--accent:#506e55}
    *{box-sizing:border-box}
    body{margin:0;background:var(--cream);color:var(--ink);font:16px/1.6 "Segoe UI",system-ui,sans-serif;
         padding:40px 4vw 90px}
    h1{font:600 38px/1.2 Georgia,serif;margin:0 0 6px}
    .sub{color:var(--soft);max-width:78ch;margin:0 0 28px}
    .dia{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px;margin:0 0 20px}
    .top{display:flex;flex-wrap:wrap;gap:10px;align-items:baseline}
    .n{font:600 15px/1 "Segoe UI",sans-serif;letter-spacing:.14em;text-transform:uppercase;
       color:var(--accent);border:1px solid var(--accent);border-radius:999px;padding:6px 12px}
    .quando{color:var(--soft);font-size:14px}
    h2{font:600 23px/1.25 Georgia,serif;margin:12px 0 4px;width:100%}
    textarea{width:100%;min-height:220px;font:14px/1.55 Consolas,Menlo,monospace;
             border:1px solid var(--line);border-radius:10px;padding:14px;resize:vertical;background:#fbfaf7}
    .btns{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 6px}
    button,a.wa,a.ver{font:600 14px/1 "Segoe UI",sans-serif;border-radius:999px;padding:11px 18px;
             border:1px solid var(--accent);cursor:pointer;text-decoration:none;display:inline-block}
    button{background:var(--accent);color:#fff}
    a.wa{background:#1b7a43;border-color:#1b7a43;color:#fff}
    a.ver{background:#fff;color:var(--accent)}
    .thumbs{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
    .thumbs a{display:block;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff}
    .thumbs img{display:block;width:88px;height:auto}
    .ok{color:var(--accent);font-size:13px;margin-left:6px}
    #banner{position:sticky;top:12px;z-index:5;display:flex;flex-wrap:wrap;gap:12px;align-items:center;
            background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 16px;
            margin:0 0 20px;box-shadow:0 6px 18px rgba(59,42,51,.08)}
    #txtHoje{font:600 16px/1.4 "Segoe UI",sans-serif}
    #ir,#sel{font:600 14px/1 "Segoe UI",sans-serif;border:1px solid var(--accent);border-radius:999px;
             padding:11px 16px;background:#fff;color:var(--accent);cursor:pointer;max-width:100%}
    #ir{background:var(--accent);color:#fff}
    .chip{display:none}
    .dia.hoje{border-color:var(--accent);box-shadow:0 0 0 4px rgba(131,80,106,.16)}
    .dia.hoje .chip{display:inline-block;font:700 12px/1 "Segoe UI",sans-serif;letter-spacing:.12em;
             text-transform:uppercase;background:var(--accent);color:#fff;border-radius:999px;padding:6px 10px}
    """

    def card(d):
        thumbs = "".join(
            f'<a href="imagens/{html.escape(n)}" target="_blank" title="{html.escape(n)}">'
            f'<img src="imagens/{html.escape(n)}" alt="{html.escape(n)}"></a>'
            for n in d["imagens"]
        )
        texto = pacote(d)
        return f"""<section class="dia" id="dia{d["dia"]}">
  <div class="top">
    <span class="n">Dia {d["dia"]}</span>
    <span class="chip">hoje</span>
    <span class="quando">{d["data"]} ({d["semana"]}) · publicar às {d["horario"]} · {html.escape(d["formato"])}</span>
    <h2>{html.escape(d["titulo"])}</h2>
  </div>
  <div class="btns">
    <button onclick="copiar(this,'t{d["dia"]}')">Copiar mensagem do dia</button>
    <a class="wa" href="https://wa.me/{WA}?text={quote(texto)}" target="_blank">Abrir WhatsApp com o texto</a>
    <a class="ver" href="imagens/{html.escape(d["imagens"][0])}" target="_blank">Ver primeira imagem</a>
  </div>
  <textarea id="t{d["dia"]}" spellcheck="false">{html.escape(texto)}</textarea>
  <div class="thumbs">{thumbs}</div>
</section>"""

    cards = "\n".join(card(d) for d in dias)
    js = """
function copiar(btn, id){
  const ta = document.getElementById(id);
  ta.focus(); ta.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch(e) {}
  if(!ok && navigator.clipboard){ navigator.clipboard.writeText(ta.value).then(()=>{},()=>{}); ok = true; }
  ta.setSelectionRange(0,0);
  const span = document.createElement('span');
  span.className = 'ok'; span.textContent = ok ? 'copiado ✓' : 'selecione e use Ctrl+C';
  const antigo = btn.parentNode.querySelector('.ok');
  if(antigo) antigo.remove();
  btn.parentNode.appendChild(span);
  setTimeout(()=>span.remove(), 2500);
}

const INICIO = new Date(__ANO__, __MES__, __DIA__);
const CICLO = __CICLO__;

function diaDeHoje(){
  const h = new Date(); h.setHours(0,0,0,0);
  const dif = Math.round((h - INICIO) / 86400000);
  if (dif < 0) return null;
  return dif % CICLO + 1;
}

function irPara(id){
  const el = document.getElementById(id);
  if (el) el.scrollIntoView({behavior:'smooth', block:'start'});
}

function marcaHoje(){
  const n = diaDeHoje();
  const txt = document.getElementById('txtHoje');
  const botao = document.getElementById('ir');
  if (n === null){
    txt.textContent = 'O ciclo ainda não começou. O Dia 1 está marcado para ' +
                      INICIO.toLocaleDateString('pt-BR') + '.';
    botao.disabled = true; botao.style.opacity = '.45'; botao.style.cursor = 'default';
    botao.onclick = null;
    return;
  }
  const card = document.getElementById('dia' + n);
  card.classList.add('hoje');
  txt.textContent = 'Hoje é o Dia ' + n + ' do ciclo — ' +
                    card.querySelector('.quando').textContent.split(' · ')[0] + '.';
  botao.onclick = function(){ irPara('dia' + n); };
  document.getElementById('sel').onchange = function(){ irPara(this.value); this.value = ''; };
}
marcaHoje();
"""
    js = (
        js.replace("__ANO__", str(INICIO.year))
        .replace("__MES__", str(INICIO.month - 1))
        .replace("__DIA__", str(INICIO.day))
        .replace("__CICLO__", str(len(dias)))
    )
    opts = "".join(
        f'<option value="dia{d["dia"]}">Dia {d["dia"]} — {d["data"]} — '
        f"{html.escape(d['titulo'][:48])}{'…' if len(d['titulo']) > 48 else ''}</option>"
        for d in dias
    )
    doc = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Agenda diária — Diana Santos de Melo</title><style>{css}</style></head>
<body>
<h1>Agenda diária de publicação</h1>
<p class="sub">21 dias prontos: imagem, legenda, hashtags e stories. Clique em
<strong>Copiar mensagem do dia</strong> e depois em <strong>Abrir WhatsApp com o texto</strong> —
o WhatsApp abre com o texto já escrito (use “Mensagem para você mesma” para guardar, ou envie para
uma cliente). Depois é só anexar a imagem indicada. Início do ciclo:
{INICIO.strftime("%d/%m/%Y")}.</p>
<div id="banner">
  <span id="txtHoje">Calculando o dia de hoje…</span>
  <button id="ir" type="button">Ir para o dia de hoje</button>
  <select id="sel" aria-label="Ir para um dia do ciclo">
    <option value="">Ir para outro dia…</option>
    {opts}
  </select>
</div>
{cards}
<script>{js}</script>
</body></html>"""
    p = os.path.join(BASE, "Agenda-Diaria.html")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(doc)
    return p


def quote(text):
    from urllib.parse import quote as q

    return q(text, safe="")


if __name__ == "__main__":
    dias = build_dias()
    md = write_md(dias)
    ht = write_html(dias)
    print("agenda md:", md)
    print("agenda html:", ht)
    print("dias:", len(dias))
