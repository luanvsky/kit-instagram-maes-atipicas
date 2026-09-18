# Kit de Conteúdo — Instagram | Psicanálise de Mães Atípicas

Este material é um pacote pronto para copiar e colar. Ele contém:
posicionamento, bio, 1 carrossel de autoridade, 1 carrossel de benefícios,
1 post de oferta, roteiro de Reel, sequência de Stories, 30 ideias de conteúdo,
banco de hashtags, respostas prontas de Direct e roteiro da primeira conversa.

**Arquivos que vêm com este kit:** `COMEÇAR-AQUI.txt` (o guia rápido do
dia a dia), `imagens\` (40 artes prontas), `galeria.html` (revisão das
artes), `Agenda-Diaria.md` e `Agenda-Diaria.html` (o que postar em cada um
dos 21 dias — ver seção 0-C), `site\` (o site publicado na Vercel — ver
seção 0-D) e os scripts `gerar_imagens.py` / `gerar_agenda.py` /
`preparar_site.py`, que regeram tudo se você mudar um texto.

---

## 0. Dados já preenchidos

Este kit já está personalizado com:

| Campo | Valor aplicado em todo o material |
|---|---|
| Profissional | Diana Santos de Melo |
| Título | Psicanalista (não psicóloga — sem CRP) |
| Atendimento | Online e presencial |
| Formato | Sessões de 50 minutos, frequência combinada em conjunto |
| Valores | Em aberto — tratado na seção 10-B |
| Contato | https://wa.me/5579998169562 |

**Ainda falta você decidir/completar (3 itens):**

1. **Cidade** — usei `#sergipe` nas hashtags. Troque pela sua cidade
   (ex.: `#aracaju`) para aparecer nas buscas locais.
2. **Instituição de formação** — no texto do Post 3, Tela 5, está
   `[INSTITUIÇÃO]`. As **imagens já geradas usam a versão sem citar a
   instituição** ("Sou Diana Santos de Melo, psicanalista, com escuta
   voltada para a maternidade atípica"). Se quiser citar a escola, troque
   também a frase na arte ou inclua no começo da legenda.
3. **Valor** — quando decidir, substitua o bloco marcado na seção 10-B.

> Muito importante: como você é **psicanalista** (e não psicóloga), nunca
> use "Psicóloga", "CRP", "tratamento psicológico" ou "psicoterapia" nos
> seus materiais. Seu título é **Psicanalista** — e isso é suficiente
> (ver seção 13).

---

## 0-B. Artes prontas (imagens já geradas)

As artes estão prontas em `imagens\` (pasta ao lado deste arquivo), na
resolução nativa do Instagram. Para ver tudo junto, abra **`galeria.html`**
no navegador: ela mostra as 40 telas com o nome do arquivo embaixo.
Para salvar, clique com o botão direito na imagem → "Salvar imagem como…".

| Arquivos | O que é | Tamanho | Onde está o texto |
|---|---|---|---|
| `carrossel1-01.png` … `-07.png` | Carrossel 1 — "Ninguém pergunta como está a mãe" | 1080×1350 | seção 2 |
| `carrossel2-01.png` … `-06.png` | Carrossel 2 — "O luto do filho imaginado" | 1080×1350 | seção 3 |
| `oferta-01.png` … `-06.png` | Post de oferta do atendimento | 1080×1350 | seção 4 |
| `reel-01.png` | Capa do Reel | 1080×1920 | seção 5 |
| `story-01.png` … `-05.png` | Stories de lançamento | 1080×1920 | seção 6 |
| `frase-01.png` … `-15.png` | Frases avulsas | 1080×1080 | seção 7 |

- As **capas dos carrosséis e a última tela** de cada conjunto têm fundo
  verde escuro; as demais, fundo creme ou verde-claro.
- Nos Stories e no Reel, deixei as faixas de cima e de baixo livres para
  suas figurinhas, enquete e caixinha de perguntas.
- **Rodapé padrão** em todas as peças: Diana Santos de Melo · Psicanalista ·
  (79) 9 9816-9562. Se mudar o número, é só editar e regerar.
- As legendas, roteiros e DMs continuam nas seções 2 a 12 — as imagens
  trazem apenas o texto que aparece **dentro** da arte.

**Quer mudar alguma frase da arte?** Abra `gerar_imagens.py`, ache o
trecho (ex.: `C1 = [`, `C2 = [`, `C3 = [`, `STORIES`, `FRASES`), edite o
texto entre aspas e rode `python gerar_imagens.py`. As 46 imagens e a
galeria são regeradas em segundos. Requer Python com `pip install Pillow`.

---

## 0-C. Agenda diária (21 dias) — o que postar em cada dia

Para não precisar decidir "o que eu posto hoje", a agenda já está montada:

- **`Agenda-Diaria.md`** — o roteiro completo, dia por dia (17/09/2026 a
  07/10/2026): qual imagem usar, legenda pronta, hashtags e sugestão de
  stories.
- **`Agenda-Diaria.html`** — abra no navegador (funciona no celular). Ele
  **marca automaticamente o dia de hoje**, tem o botão *Copiar mensagem do
  dia* e o botão *Abrir WhatsApp com o texto*, que abre a conversa já
  escrita — basta anexar a imagem e enviar.
- Depois do Dia 21, o ciclo **recomeça no Dia 1**. A repetição é o que
  consolida a sua imagem como referência para mães atípicas.
- Para mudar qualquer legenda da agenda, edite `gerar_agenda.py` e rode
  `python gerar_agenda.py`.

> Transparência: eu não tenho acesso à sua conta do Instagram nem do
> WhatsApp, então **não publico e não envio mensagens por você**. O que
> entrego é o conteúdo pronto + a página que copia e abre o WhatsApp em um
> clique. Publicar continua sendo você quem faz (leva menos de um minuto
> por dia).

---

## 0-D. Site no ar (Vercel) — o link que vai na bio

O material deixou de ser só arquivo local: ele está publicado e pode ir
direto para o link da bio do Instagram.

| Página | Endereço | Para que serve |
|---|---|---|
| **Página pública** | https://dianasilvas.vercel.app | o que a cliente vê: quem é, como funciona, dúvidas e o botão do WhatsApp |
| Área de trabalho | https://dianasilvas.vercel.app/trabalho | só sua — atalhos para agenda, artes, kit e posts |
| Agenda | https://dianasilvas.vercel.app/agenda | a agenda dos 21 dias com o botão de WhatsApp |
| Artes | https://dianasilvas.vercel.app/galeria | as 40 telas para salvar no celular |

**O que já está configurado:**

- A página pública pode ser encontrada no Google (é a sua vitrine).
- Agenda, galeria, área de trabalho, kit e posts estão com `noindex` e
  fora do `robots.txt`: quem tem o link abre, mas ninguém chega até eles
  por busca. Isso protege suas legendas e seus textos internos.
- O botão do WhatsApp já abre a conversa com a mensagem escrita, nos três
  pontos da página (topo, meio e "sobre mim").
- O link compartilhado mostra uma prévia com a frase "Ninguém pergunta como
  está a mãe." (imagem 1200×630 gerada para isso, com o rodapé
  "Instagram @_dianasilvas · (79) 9 9816-9562").
- A página tem **4 atalhos para o seu Instagram** (topo, começo, "sobre mim"
  e rodapé) e usa o mesmo tom do perfil — ver seção 0-E.

**Como atualizar o site** (depois de rodar `gerar_agenda.py` ou
`gerar_imagens.py`, ou de mudar um texto do `site\index.html`):

```powershell
cd "C:\Users\victo.000\OneDrive\Área de Trabalho\Instagram-Maes-Atipicas"
python preparar_site.py          # remonta a pasta site\ inteira
cd site
npx vercel deploy --prod --yes   # publica
```

O projeto publicado é o **`dianasilvas`** — o mesmo nome do seu perfil do
Instagram, para o endereço ficar fácil de lembrar e de falar em voz alta.

O primeiro endereço (`dianacard.vercel.app`) era um projeto que já existia
na sua conta Vercel e foi reaproveitado no começo. Agora ele **não serve
mais o site**: qualquer link antigo que alguém tenha salvo continua
funcionando, porque a Vercel responde com um redirecionamento automático
para o endereço novo (308). Se um dia você quiser voltar atrás, é só
reapontar o projeto no painel da Vercel — o site em si não muda.

> Se você trocar de endereço outra vez (por exemplo, para um domínio próprio),
> me diga o nome novo: eu atualizo o site, os textos e o redirecionamento do
> endereço antigo em um passo só — é o mesmo `vercel.json` com `redirects`
> que está publicado no projeto `dianacard`.

---

## 0-E. Identidade do site = identidade do seu Instagram (@_dianasilvas)

O site foi reescrito para parecer **a continuação do seu perfil**, e não
outro lugar. Quem sai do Instagram e clica no link da bio reconhece a mesma
paleta, as mesmas palavras e os mesmos emojis.

**O que foi lido no seu perfil** (fonte: https://www.instagram.com/_dianasilvas/):

| O que aparecia no perfil | Como entrou no site |
|---|---|
| Nome do perfil: `Maternidade🦋Autocuidado 🦋Rotina` | virou o subtítulo do topo: **Maternidade · Autocuidado · Rotina** |
| Bio: "Apoio mães a encontrarem equilíbrio e autocuidado" e "Criadora do Método AME+" | virou a abertura da página e a seção **Método AME+** |
| Paleta do feed (rosa-chá, lilás, creme, tons de ameixa, flores e luz natural) | virou a paleta do site, da agenda e da galeria |
| Emojis 💜 🦋 🌷 | usados no topo e nas citações |
| Suas frases: "A maternidade exige (auto)cuidado" · "Quem se cuida, melhor cuida" · "Há dias em que descansar é só conseguir respirar mais devagar" | viraram a seção **"Do meu Instagram"** — e a primeira abre a página |

**Paleta aplicada** (vale para o site, a agenda e a galeria):

| Papel | Cor |
|---|---|
| Fundo | `#fbf6f2` (creme) |
| Fundos alternados | `#f7e8ea` (rosa-chá) · `#efe8f3` (lilás) |
| Texto | `#3b2a33` |
| Títulos, links e botões | `#83506a` (ameixa) |
| Blocos escuros (topo, "sobre mim", rodapé) | `#422a36` |
| Decoração, linhas e molduras | `#cba6b4` |
| Botão do WhatsApp | `#1b7a43` |

Todos os pares de cor foram calculados para leitura confortável (contraste
mínimo de acessibilidade / WCAG AA) — inclusive o verde do WhatsApp, que
foi escurecido de propósito.

**Método AME+ no site:** aparece como `A · M · E` = Autocuidado, Maternidade
e Equilíbrio, com o `+` descrito como **você entrando na conta** ("o que você
quer, o que você sente, o que você precisa"). O texto deixa claro que é a sua
forma de trabalhar e **não uma promessa de resultado**.

> **Confira um ponto:** a leitura do `+` como "você na conta" é a minha
> interpretação a partir do que a bio diz. Se no seu método o `+` significa
> outra coisa (o filho, a família, a rede de apoio, o tempo), me diga que eu
> reescrevo a seção em um minuto.

**Também entrou na página:**

- Uma pergunta nova no FAQ: **"Você é psicóloga?"** — explica que você é
  psicanalista, que não faz diagnóstico nem prescrição, e que a escuta é da
  mãe (nunca do filho). Isso protege você e evita que a cliente chegue com
  a expectativa errada.
- Outra pergunta nova: **"Você atende presencialmente em qual cidade?"** —
  a resposta está sem citar cidade, esperando você me dizer qual é.
- Botão do Instagram em 4 pontos (topo, começo, "sobre mim" e rodapé).
- **A sua foto de perfil** — redonda no topo (ao lado do seu nome) e em
  tamanho maior na seção **"Sobre mim"**. Também entrou na imagem que aparece
  quando alguém compartilha o link no WhatsApp.

**Sua foto no site — de onde veio:** foi baixada do seu próprio perfil
(`@_dianasilvas`). O Instagram entrega a foto em **150×150** para quem não
está logado (é o máximo que ele libera), então o arquivo publicado foi
ampliado para **320×320** com suavização. Em tela fica bem; se um dia você me
mandar a foto **original** (do celular, em alta resolução), eu troco e a
qualidade sobe mais um degrau.

Para trocar a foto depois:

1. Salve a nova imagem como `foto-perfil.jpg` **nesta mesma pasta** (quadrada
   funciona melhor — o site recorta em círculo pelo centro).
2. Rode `python preparar_site.py` e publique de novo. O site, o favicon e a
   imagem de compartilhamento se atualizam juntos.

**Como ajustar qualquer texto:** abra `site\index.html`, use Ctrl+F para
achar a frase, troque, salve e rode de novo:

```powershell
python preparar_site.py          # remonta a pasta site\
cd site ; npx vercel deploy --prod --yes
```

**O que ficou fora, de propósito:** as 40 artes de `imagens\` continuam na
paleta verde original do kit. Se quiser que elas também fiquem na paleta do
Instagram, é só pedir — são 5 cores para trocar em `gerar_imagens.py` e as
46 telas são regeradas na hora.

---

## 1. Posicionamento, bio e destaques

**Nome do perfil (campo de busca):**
`Diana Santos de Melo | Psicanálise de Mães Atípicas`

**Bio (versão 1 — acolhedora):**
```
Psicanalista | Mães atípicas
Um lugar de escuta para a mãe que cuida de todos
e também precisa ser cuidada.
Atendimento online e presencial 🦋 Agende ↓
https://wa.me/5579998169562
```

**Bio (versão 2 — direta):**
```
Psicanalista de mães atípicas
Você não precisa dar conta de tudo sozinha.
Análise online e presencial | Sessões de 50 minutos
Primeira conversa sem compromisso ↓
https://wa.me/5579998169562
```

**Bio (versão 3 — posicionamento de dor):**
```
Psicanalista
Para a mãe que descobriu que a maternidade
não seria como ela imaginou.
Escuta sem julgamento, sem manual.
https://wa.me/5579998169562 🦋
```

**Destaques (Highlights) sugeridos:**
1. `Comece aqui` — quem você é, o que é psicanálise, como funciona
2. `Mães atípicas` — os carrosséis sobre culpa, luto, exaustão
3. `Como funciona` — formato, frequência, sigilo, online
4. `Depoimentos` — só com autorização por escrito e sem promessa de resultado
5. `Dúvidas` — respostas em story fixado
6. `Contato` — WhatsApp/link

**Bio (versão 4 — mantém o seu perfil como ele já é, só encaixa a profissão):**

Hoje sua bio fala de apoio, autocuidado e do Método AME+ — a palavra
**psicanalista** não aparece nela. Como o site já se apresenta assim, vale
alinhar as duas coisas. Sugestão (editada a partir da sua bio atual):

```
💜 Apoio mães a encontrarem equilíbrio e autocuidado
🦋 Criadora do Método AME+ (Autocuidado · Maternidade · Equilíbrio)
Psicanalista | Escuta para mães atípicas
Atendimento online e presencial
Link e WhatsApp ↓
https://dianasilvas.vercel.app
```

Trocar a bio é opcional: em nenhum lugar do site você aparece como algo que
não é. Mas quem chega pela busca do Instagram passa a entender, em uma linha,
que existe um serviço profissional por trás do perfil.

---

## 2. Carrossel 1 — Autoridade e acolhimento (7 telas)

**Objetivo:** fazer a mãe atípica se reconhecer e salvar/compartilhar.
**Formato:** carrossel 1080x1350, fundo claro, texto grande, pouco texto por tela.

**Tela 1 (capa):**
```
Ninguém pergunta
como está a mãe.
```

**Tela 2:**
```
Quando a suspeita chega — e depois o laudo —
a vida inteira se reorganiza.

Agenda, casa, trabalho, casamento, amizades.
Tudo passa a girar em torno das
necessidades do seu filho.
```

**Tela 3:**
```
E no meio de tanta terapia, exame,
fila de espera e opinião de todo mundo...

uma pergunta desaparece:

"E você? Como você está?"
```

**Tela 4:**
```
O que quase ninguém diz em voz alta:

a mãe atípica vive um luto.

O luto do filho imaginado.
Da maternidade que ela sonhou.
Da versão de si mesma
que ficou pelo caminho.
```

**Tela 5:**
```
Esse luto não é fraqueza.
Não é ingratidão.
Não significa que você ama menos.

É humano.

E quando não encontra lugar para ser falado,
ele vira culpa, exaustão, insônia, silêncio.
```

**Tela 6:**
```
A psicanálise oferece um lugar para isso.

Uma escuta individual, sem julgamento,
sem manual e sem fórmula pronta.

Um espaço onde você não é a mãe que resolve.
Você é a pessoa que sente.
```

**Tela 7 (CTA):**
```
Você cuida de tudo e de todos.

Aqui, você é cuidada.

Primeira conversa sem compromisso.
Manda "ESCUTA" no direct 🦋
```

**Legenda do post:**
```
A maternidade atípica não vem com manual.
Mas vem com uma mãe que precisa ser escutada.

Se você é mãe de uma criança neurodivergente,
provavelmente já ouviu muito sobre o seu filho
e quase nada sobre você.

Este espaço é sobre isso: sobre a mulher
que existe para além do cuidado.

Se esse texto fez sentido para você,
salva para ler depois e me conta nos comentários:
qual foi a última vez que alguém te perguntou
como VOCÊ estava?

Escuta online e presencial para mães atípicas.
Link para agendar na bio 🦋
```

---

## 3. Carrossel 2 — Benefícios (6 telas)

**Objetivo:** justificar o serviço sem prometer cura.
**Regra de ouro:** falar em *processo*, *espaço*, *possibilidade* — nunca em cura, garantia ou resultado.

**Tela 1 (capa):**
```
O que a análise pode
oferecer a uma mãe atípica
```

**Tela 2:**
```
1. Um espaço que é só seu

50 minutos em que ninguém te pede nada.
Sem lista, sem cobrança, sem culpa.
```

**Tela 3:**
```
2. Um nome para o que você sente

Culpa, raiva, cansaço, medo, alívio.
Sentimentos que parecem "proibidos"
encontram um lugar seguro para existir.
```

**Tela 4:**
```
3. Recuperar sua voz

Voltar a reconhecer seus desejos,
seus limites e o que é seu —
e não apenas o que esperam de você.
```

**Tela 5:**
```
4. Mais recurso para o dia a dia

Quando a mãe é escutada, ela costuma
sustentar melhor o cotidiano,
os limites e as decisões da família.
```

**Tela 6 (CTA):**
```
5. Não estar sozinha nisso

Você não precisa dar conta de tudo
sozinha. Ninguém deveria.

Análise online e presencial | Sessões de 50 minutos
Manda "ESCUTA" no direct 🦋
```

**Legenda do post:**
```
Benefício não é promessa de cura — e é importante dizer isso.

A análise não vai "consertar" você, nem fazer o
diagnóstico do seu filho desaparecer.
O que ela oferece é outra coisa:

um lugar onde a sua experiência tem valor.

Mães atípicas chegam muitas vezes dizendo
"não tenho do que reclamar, ele é minha vida".
E saem descobrindo que dá para amar profundamente
e ainda assim estar exausta, triste, com raiva.

Essas duas coisas cabem na mesma pessoa.
E é sobre caber que a análise trabalha.

Quer conversar sobre isso? Direct aberto 🦋
```

---

## 4. Post 3 — Oferta do serviço (o "vendedor")

**Formato:** carrossel de 6 telas ou post único com fundo neutro e foto sua.

**Tela 1 (capa):**
```
Análise para mães atípicas

Um espaço de escuta
para quem cuida
e nunca é cuidada.
```

**Tela 2:**
```
PARA QUEM É

• Mães de crianças autistas,
  TDAH, com deficiência ou
  desenvolvimento atípico
• Mães em processo de diagnóstico
• Mães que se sentem exaustas,
  culpadas ou invisíveis
```

**Tela 3:**
```
COMO FUNCIONA

• Sessões de 50 minutos
• Online e presencial
• Frequência combinada em conjunto
• Sigilo absoluto
• Sem julgamento e sem receita de bolo
```

**Tela 4:**
```
COMO COMEÇA

1. Você me chama no direct
2. Marcamos uma primeira conversa
3. Nessa conversa entendemos se
   faz sentido seguir juntas
4. Se fizer, combinamos dia e horário
```

**Tela 5:**
```
POR QUE COMIGO

Sou Diana Santos de Melo, psicanalista formada
pelo(a) [INSTITUIÇÃO], com escuta voltada
para a maternidade atípica.

Mais do que teoria, eu ofereço
presença, escuta e constância.
```

**Tela 6 (CTA):**
```
Você não precisa esperar
chegar no limite.

Me manda "ESCUTA" no direct
e eu te conto os próximos passos 🦋
```

**Legenda:**
```
Abri minha agenda para atendimentos de análise
com mães atípicas 🦋

Atendo online e presencial, sessões de 50 minutos.
O trabalho é de escuta: a sua história,
seus sentimentos e o que a maternidade
atípica despertou em você.

Não é terapia do filho. É o seu espaço.
Não é um manual de como ser mãe.
É onde você pode ser pessoa.

Primeira conversa sem compromisso,
para entendermos juntas se faz sentido.

Me manda "ESCUTA" no direct que eu respondo 🦋
```

---

## 5. Roteiro de Reel (30 a 45 segundos)

**Formato:** você falando para a câmera, tom baixo e acolhedor, legenda queimada.
**Gancho (0–3s):** frase que para o dedo.
**Texto na tela:** curto, 4 a 6 palavras por cena.

```
[0-3s]  GANCHO
Fala: "Existe um luto de que ninguém fala:
a mãe que descobriu que a maternidade
não seria como ela imaginou."
Texto na tela: "O luto invisível das mães atípicas"

[3-10s]
"Quando o diagnóstico chega, todo mundo
pergunta sobre o desenvolvimento do filho.
Quase ninguém pergunta como está a mãe."
Texto: "Ninguém pergunta como está a mãe"

[10-20s]
"E ela vive um luto: do filho imaginado,
da rotina que ela sonhou, da vida
que ela achava que teria."
Texto: "O luto do filho imaginado"

[20-30s]
"Esse luto não é fraqueza. E quando ele
não tem onde ser dito, vira culpa,
exaustão e silêncio."
Texto: "Culpa, exaustão, silêncio"

[30-40s]  CTA
"É por isso que eu abri um espaço de
análise só para mães atípicas. Se você
se reconheceu, me manda ESCUTA no direct."
Texto: "Manda ESCUTA no direct 🦋"
```

**Áudio:** use um áudio em alta (trend) com volume baixo ou uma trilha
instrumental calma. Grave no fim da tarde, com luz natural de janela.

**Variações de gancho para testar:**
- "Você é mãe atípica? Então essa pergunta é para você."
- "Ninguém te avisou dessa parte da maternidade atípica."
- "3 frases que toda mãe atípica já disse — e o que elas escondem."
- "Se você se sente culpada por estar cansada, assista até o fim."

---

## 6. Sequência de Stories de lançamento (5 telas)

**Story 1 — Quebra de gelo (foto sua, fundo neutro):**
```
Hoje eu preciso te contar uma coisa
que eu venho amadurecendo há meses.
[enquete: "Quer saber?" | SIM / CLARO]
```

**Story 2 — A virada / o problema:**
```
Eu percebi que existe uma mãe
que é atendida por todo mundo...

e escutada por ninguém.
[enquete: "Você se identifica?" | SIM / MUITO]
```

**Story 3 — A oferta:**
```
Por isso abri minha agenda
para análise com mães atípicas.

Online e presencial · Sessões de 50 minutos
Primeira conversa sem compromisso.
[caixa de perguntas: "Me pergunta qualquer coisa"]
```

**Story 4 — Prova / explicação:**
```
Não é terapia do seu filho.
É o SEU espaço de escuta.

Sobre culpa, luto, cansaço, limites
e sobre quem você é além do cuidado.

[quiz: "O que você mais sente hoje?" | CULPA / EXAUSTÃO / SOLIDÃO]
```

**Story 5 — CTA final:**
```
Se você se reconheceu em algum desses,
me manda uma mensagem.

Uma palavra só:
ESCUTA 🦋

[sticker de link / DM]
```

**Dica:** repita essa sequência 1x por semana, mudando o
ângulo da primeira tela. É assim que vira venda, por repetição — não por um post só.

---

## 7. Frases para posts estáticos (banco de conteúdo)

Use com foto sua, fundo de cor sólida ou texto sobre papel.

1. "Você não precisa dar conta de tudo sozinha. Ninguém deveria."
2. "Cuidar de uma criança atípica é um trabalho de tempo integral. Cuidar de você também é."
3. "Culpa não é prova de amor. Presença é."
4. "Você pode amar muito a maternidade e ainda assim precisar de ajuda."
5. "Pedir ajuda não é falhar. É reconhecer que você é humana."
6. "O diagnóstico do seu filho não é a sua identidade. Você continua sendo você."
7. "Nem todo cansaço se resolve dormindo."
8. "Ninguém te avisou que a maternidade atípica traria um luto também."
9. "Seu filho precisa de uma mãe viva. Não de uma mãe perfeita."
10. "Existe uma diferença entre 'eu não dou conta' e 'eu não dou conta sozinha'."
11. "A frase que mais ouço: 'mas ele é minha vida'. E você, quem é?"
12. "Raiva de mãe também é amor que não caberia em nenhum outro lugar."
13. "Você já passou tempo demais sendo só a mãe que resolve."
14. "Escuta não é conselho. É o oposto de conselho."
15. "Não existe mãe que seja um problema a ser resolvido."

---

## 8. 30 ideias de conteúdo (calendário de 6 semanas)

**Semana 1 — Reconhecimento**
1. O luto do filho imaginado
2. "Ninguém pergunta como está a mãe"
3. 3 frases que toda mãe atípica já disse
4. Mitos sobre psicanálise ("é caro", "é coisa de gente rica", "demora anos")

**Semana 2 — Educação**
5. O que é psicanálise (em linguagem simples)
6. O que NÃO é psicanálise (não é conselho, não é coaching)
7. Diferença entre psicanálise, psicologia e terapia ocupacional do filho
8. O que acontece numa primeira sessão

**Semana 3 — Autoridade**
9. Como estou me formando/especializando nessa escuta
10. Minha leitura sobre culpa materna
11. Por que "só amor" não basta
12. Como a análise trabalha o luto sem apagar a dor

**Semana 4 — Benefícios**
13. Um espaço que é só seu
14. Nomear o que se sente
15. Recuperar a própria voz
16. Cuidar de si não é tirar do filho

**Semana 5 — Objeções**
17. "Não tenho tempo" — resposta honesta
18. "Não tenho dinheiro" — o que fazer quando não cabe
19. "Não preciso, eu dou conta"
20. "Meu marido acha que não é necessário"
21. "Acho que reclamar é ingratidão"

**Semana 6 — Oferta e comunidade**
22. Como funciona o atendimento (passo a passo)
23. O que esperar das primeiras semanas
24. Perguntas frequentes (Direct respondido em carrossel)
25. Antes e depois da escuta (sem promessa de cura, sobre a percepção)
26. Vaga aberta na agenda
27. Como apoiar uma amiga que é mãe atípica
28. Carta aberta para a mãe que está começando o processo
29. Convite para palestra/aulão ao vivo
30. Pergunta direta: "o que você mais precisa ouvir hoje?"

---

## 9. Banco de hashtags

Use de 8 a 15, misturando as três faixas. Cole no primeiro comentário
ou no fim da legenda.

**Nicho (baixo volume, alta intenção):**
```
#maesatipicas #maternidadeatipica #maesdeautistas #maesatipicasbrasil
#maequeescuta #psicanalisedemaes #maesneurodivergentes
```
**Tema:**
```
#maternidade #psicanalise #escutaanalitica #saudemental #culpamaterna
#exaustãomaterna #maedefilhoatipico #autismo #tdah #neurodiversidade
```
**Local / geral:**
```
#sergipe #aracaju #atendimentoonline #psicanalistaonline #psicanalista
```

> Troque `#aracaju` pela sua cidade e some as hashtags do bairro/região
> onde você atende presencialmente. É assim que mães perto de você
> te encontram na busca.

**Evite:** #depressao, #terapiamilagrosa, promessas de cura,
hashtags gigantes só para alcance (#love, #instagood) e
palavras que afastam o público (ex.: "doença", "doente").

---

## 10. Direct — respostas prontas

> Observação importante: envie Direct **apenas para quem interagir com
> você primeiro** (comentário, resposta em story, DM). Disparo em massa
> para desconhecidas é considerado spam, derruba o alcance da conta e
> não é ético em publicidade de saúde. O caminho é conteúdo → interação → DM.

**A) Quando alguém manda "ESCUTA" ou "quero saber mais":**
```
Oi, [NOME]! Que bom que você escreveu 🦋

Vou te explicar rapidinho e depois você me diz o que faz sentido pra você.

Meu trabalho é um espaço de análise para mães atípicas:
sessões de 50 minutos, online e presencial, com sigilo absoluto.
Não é terapia do seu filho — é o seu espaço de escuta,
para falar da maternidade, do cansaço, da culpa,
dos limites e de quem você é além do cuidado.

Antes de qualquer coisa, eu proponho uma primeira conversa,
sem compromisso, para a gente se conhecer e entender se faz sentido
seguir juntas.

Você prefere falar por aqui ou quer que eu te mande o link
para agendar essa conversa?
```

**B) Quando perguntam valores (enquanto o valor estiver em aberto):**
```
Claro, te explico com transparência 🦋

O atendimento é em sessões de 50 minutos, online e presencial,
com frequência combinada em conjunto.

Sobre valor, eu te conto na nossa primeira conversa — porque ele
depende do formato (individual ou grupo) e da frequência que fizer
sentido para você. Não trabalho com "pacote fechado" sem te escutar antes.

Se neste momento não couber no seu orçamento, me fala de verdade.
Eu tenho [lista de espera / valor social / indicação de serviço
gratuito ou de instituição] e prefiro te ajudar a encontrar um caminho
do que te deixar sem resposta.

Quer marcar essa primeira conversa?
```

> **Assim que você definir o valor**, substitua o terceiro parágrafo por
> algo direto, do tipo:
> `A sessão individual é R$ [VALOR], e o círculo de mães é R$ [VALOR] por encontro.`
> Falar valor com clareza filtra curioso e valoriza seu trabalho. O que
> **não** pode faltar é a segunda parte (o que fazer se não couber no
> orçamento) — ela evita perder a pessoa e mantém a ética.

**C) Quando dizem "não tenho tempo":**
```
Entendo total — e é exatamente esse o ponto, não é?

A falta de tempo costuma ser o sintoma, não o obstáculo.

A gente acha horário: as sessões são de 50 minutos, online e presencial,
e eu tenho [opções: manhã cedo, noite, sábado].
Tenho [opções de horário: manhã cedo, noite, sábado].

Se agora não der, tudo bem também. Fica com o convite em aberto:
um dia que você quiser um espaço só seu, me chama 🦋
```

**D) Quando dizem "vou pensar":**
```
Faz sentido pensar, é uma decisão sobre você — e talvez
seja a primeira coisa que você faz por você em muito tempo.

Vou deixar três perguntas que podem ajudar nessa reflexão:

1. Quando foi a última vez que alguém te escutou por 50 minutos sem interromper?
2. O que você tem sentido e não tem lugar para dizer?
3. Se nada mudar nos próximos 6 meses, como você imagina que vai estar?

Não precisa me responder agora.
Se quiser conversar, eu estou aqui 🦋
```

**E) Follow-up gentil (48h depois, se sumir):**
```
Oi, [NOME]! Passando só para não deixar você sem retorno 🦋

Se aquele momento não for agora, sem problema nenhum —
meu convite continua de pé.

Se preferir, me diz só o que está pesando mais agora
que eu te digo com honestidade se eu sou a pessoa certa
para te acompanhar ou se faz mais sentido outra indicação.
```

**F) Regra de ouro:** nunca prometa resultado, cura, "melhora do autismo",
previsão de tempo de análise ou diagnóstico. Escuta, sim. Promessa, não.

---

## 11. Roteiro da primeira conversa (entrevista inicial)

**Duração:** 30 a 40 minutos. Objetivo: acolher, entender a demanda e firmar contrato.

1. **Abertura (2 min)**
   "Antes de qualquer coisa, respira. Aqui você não precisa ter clareza
   sobre nada. Você pode começar por onde quiser."

2. **Escuta da demanda (15 min)** — perguntas abertas:
   - "O que te fez procurar um espaço de escuta agora?"
   - "Como está a sua rotina hoje?"
   - "O que mais pesa?"
   - "Já falou disso com alguém?"
   - "Como está o apoio que você tem?"
   - "O que você espera de um trabalho como esse?"

3. **Informações práticas (5 min)**
   - Formato, frequência, duração da sessão, modalidade
   - Sigilo e limites (o que é confidencial, o que não é)
   - Política de faltas e remarcações
   - Valor e forma de pagamento

4. **Fechamento (5 min)**
   - "Faz sentido para você começar? Quer sentir se essa escuta
     combina com você antes de decidir?"
   - Combinar data e horário fixos
   - Alinhar o que fazer em caso de urgência (rede de apoio, CVV 188)

---

## 12. Como transformar este kit em venda (sequência prática)

1. **Dia 1:** publicar o Carrossel 1 (autoridade/acolhimento).
2. **Dia 2:** Stories com a sequência de 5 telas + caixa de perguntas.
3. **Dia 3:** publicar o Carrossel 2 (benefícios).
4. **Dia 4:** Reel com o roteiro da seção 5.
5. **Dia 5:** Stories respondendo as perguntas recebidas (conteúdo puro, sem venda).
6. **Dia 6:** publicar o Post 3 (oferta) + stories de CTA.
7. **Semana 2 em diante:** 1 post salvável + 2 stories por semana, alternando
   os temas das 30 ideias. Repetir a oferta a cada 10 dias.

**Ideias extras para crescer (sugestões):**
- **Aulão gratuito ao vivo** ("O luto invisível da maternidade atípica") como
  porta de entrada para o atendimento individual.
- **Círculo de mães** (grupo de 6 a 8, com escuta analítica) — formato mais
  barato por pessoa e com forte efeito de rede.
- **Parcerias** com neuropediatras, fonoaudiólogos, TOs e escolas de educação
  inclusiva: eles têm exatamente o público que precisa da sua escuta.
- **Material gratuito (isca)** em PDF: "7 frases que toda mãe atípica já
  disse — e o que elas revelam sobre o que ninguém escuta".
- **Depoimentos autorizados** (por escrito, sem resultado prometido):
  "o que mudou no meu jeito de viver a maternidade".
- **Diário de conteúdo:** use as DMs e perguntas em stories como fonte
  infinita de posts.

---

## 13. Cuidados éticos e legais (leia antes de publicar)

- **Não prometa cura, resultado ou prazo.** Psicanálise não é tratamento
  de autismo e você não trata o filho — você escuta a mãe. Diga isso.
- **Não faça diagnóstico** de criança nem de adulto em rede social.
- **Nunca use nome, foto ou história de paciente** sem autorização escrita.
- **Psicanalista ≠ psicóloga.** Como você não tem CRP, jamais use
  "Psicóloga", "CRP", "psicologia", "tratamento psicológico" ou
  "psicoterapia" nos materiais. Use **psicanalista**, **análise**,
  **escuta analítica**, **espaço de escuta**. Isso não enfraquece seu
  posicionamento — delimita e protege.
- **Psicanálise é profissão livre no Brasil**, mas o preceito legal geral
  continua valendo: publicidade não pode ser enganosa, sensacionalista
  nem prometer cura ou resultado. Não use "antes e depois", nem
  "especialista" sem título reconhecido.
- **Anote o que você pode dizer sobre sua formação:** nome do instituto,
  carga horária, anos de formação e se está em formação continuada. Isso
  constrói autoridade sem precisar inventar credencial.
- **Não faça spam em Direct.** Publicidade ativa para desconhecidas em
  massa é antiética e queima sua imagem. Conteúdo → interação → conversa.
- **Termos de uso:** escreva e guarde um contrato simples de prestação de
  serviço (sigilo, faltas, pagamento, encerramento).

---

## 14. Bio + link: o que colocar no link da bio

Seu contato é o WhatsApp: **https://wa.me/5579998169562**

**Opção A (mais simples):** coloque o link do WhatsApp direto na bio
(como já está montado na seção 1) e use a mensagem automática:

> `Olá, Diana! Vi seu Instagram e quero saber mais sobre a análise para mães atípicas.`

Para isso, use: `https://wa.me/5579998169562?text=Ol%C3%A1%2C%20Diana!%20Vi%20seu%20Instagram%20e%20quero%20saber%20mais%20sobre%20a%20an%C3%A1lise%20para%20m%C3%A3es%20at%C3%ADpicas.`

**Opção B (recomendada quando você tiver 2+ links):** uma página única com botões:
1. `Agendar primeira conversa` → o link do WhatsApp acima
2. `Como funciona a análise` → texto curto ou carrossel fixado
3. `Material gratuito` → captura de e-mail (opcional)

**Opção C (a que já está pronta):** use o seu próprio site como link da
bio — `https://dianasilvas.vercel.app` (ver seção 0-D). Ele já reúne o que
a cliente precisa (quem é, como funciona, dúvidas) e leva ao WhatsApp com
a mensagem escrita. Assim você não depende de Linktree nem de página de
terceiros, e o link é seu.

Ferramentas gratuitas (se preferir linktree): Linktree, Beacons, ou uma
página simples no Notion.

**Verificação do número:** abra o link no celular antes de publicar.
O número precisa estar no formato internacional `55 + DDD + número`
(5579998169562). Se você tiver WhatsApp Business, aproveite para
configurar **mensagem de saudação** e **resposta rápida** com o texto
da seção 10-A — é o que mais economiza seu tempo no dia a dia.
