# Código de conduta

> **Adaptação própria.** Este documento foi escrito para este projeto e segue os
> princípios do [Contributor Covenant](https://www.contributor-covenant.org/)
> (v2.1), sem reproduzir seu texto — que é licenciado sob CC BY-SA 4.0 e cuja
> atribuição completa está na seção 8. Usamos as mesmas quatro dimensões de
> comportamento esperado, adaptadas ao contexto específico deste repositório.

---

## 1. Por que este projeto tem um código de conduta próprio

Um código de conduta genérico não cobre o risco específico daqui.

Este repositório produz material destinado a **mães de crianças atípicas** —
pessoas que chegam, em sua maioria, cansadas, sem diagnóstico fechado, muitas
vezes sem rede de apoio, procurando orientação. O conteúdo fala com elas.

A consequência prática: uma discussão técnica neste repositório pode, sem
perceber, **converter-se em afirmação sobre a vida dessas pessoas.** Um debate
sobre a força de uma promessa de resultado é, na prática, um debate sobre o que é
honesto dizer a alguém desesperado. Isso eleva o padrão de conduta em três
pontos que um código genérico não alcança:

1. **Nenhuma discussão aqui é "só técnica".** O material fala de crianças e de
   mães reais.
2. **Ninguém aqui precisa provar nada sobre sua própria vida.** Este repositório
   não é lugar de relatar a experiência pessoal para fundamentar um argumento
   técnico — nem para contestá-lo.
3. **Divergência de opinião sobre neurodivergência não é bem-vinda.** O projeto
   não toma posição sobre diagnóstico, tratamento ou etiologia. Não é o fórum
   para esse debate.

---

## 2. Escopo

Aplica-se a todos os espaços do projeto: issues, pull requests, discussões,
comentários de revisão, mensagens de commit e qualquer canal onde alguém esteja
representando o projeto.

Aplica-se também quando alguém está representando o projeto em espaço público —
por exemplo, defendendo uma decisão deste repositório em outro fórum.

---

## 3. Comportamento esperado

### 3.1 Trate o material como ele é

O conteúdo deste repositório é publicado em nome de **uma profissional
identificada**, para pessoas reais. Antes de propor uma alteração editorial,
pergunte-se se você diria a mesma coisa olhando nos olhos de uma mãe que acabou de
receber um diagnóstico.

### 3.2 Critique o código, não a pessoa

Diga "esta regex tem um falso positivo porque a classe de caracteres está
case-insensitive". Não diga "você não entende de regex". A distinção não é
formalidade: um projeto que depende de revisão cuidadosa morre quando as pessoas
param de criticar porque a crítica machuca.

### 3.3 Reconheça que você pode não saber

Ninguém que contribui aqui é, simultaneamente, especialista em psicanálise,
legislação de proteção de dados, desenvolvimento em Python, redação editorial e
acessibilidade. Quando você entrar em um domínio que não é o seu, diga. "Não
conheço o suficiente de LGPD para avaliar isso" é uma contribuição melhor do que
uma opinião confiante e errada.

### 3.4 Presuma boa-fé nas salvaguardas

Uma salvaguarda pode estar mal implementada — e apontar isso é valioso. O que não
é aceitável é presumir que ela existe por paranoia, excesso de zelo ou vontade de
dificultar. Se você não entende por que uma salvaguarda existe, **pergunte**. A
resposta provavelmente está em um [ADR](./docs/adr/), e se não estiver, isso é um
defeito de documentação que vale registrar.

### 3.5 Seja específico e verificável

"Não gostei" não é revisão. "Este teste passa mesmo se a função retornar `None`
sempre, porque o assert não verifica o valor" é revisão. Ancore afirmações em
evidência: comando, arquivo, linha, saída.

### 3.6 Acolha a resposta negativa

Uma contribuição pode ser recusada. As razões estão em
[`CONTRIBUTING.md`](./CONTRIBUTING.md#o-que-não-aceitamos), e o documento explica
o motivo de cada recusa. Se você discorda, o caminho é abrir uma issue com
argumento — não insistir no pull request nem levar a discordância para outro
canal.

### 3.7 Seja eficiente

Ironia, sarcasmo e respostas curtas de efeito não atravessam um texto escrito com
a intenção que você imaginou. Escreva como se a mensagem fosse lida por alguém
cansado, tentando ajudar de boa-fé, e que não tem obrigação de interpretar seu
tom.

---

## 4. Comportamento inaceitável

| # | Comportamento |
|---|---|
| 1 | Assédio, discriminação ou comentário depreciativo por deficiência, neurodivergência, gênero, raça, etnia, orientação sexual, religião, classe social, idade ou condição de saúde |
| 2 | Linguagem capacitista: usar deficiência como metáfora de defeito, chamar código de "retardado" ou "autista" |
| 3 | Ataque pessoal, insulto, provocação, ou comentário sobre aparência, capacidade ou reputação de alguém |
| 4 | Atenção sexual indesejada, em qualquer forma, em qualquer espaço do projeto |
| 5 | Divulgação de informação privada de terceiros (doxxing), com ou sem intenção |
| 6 | **Inserir dado de paciente, cliente ou terceiro no repositório, em qualquer forma** — texto, imagem, comentário, commit, metadado ou issue |
| 7 | **Enfraquecer, contornar ou desativar uma salvaguarda de guardrail** — inclusive marcando um teste de guardrail como `skip` |
| 8 | **Regerar o manifesto ou a linha de base de PII para fazer a CI passar**, sem investigar a diferença |
| 9 | **Propor redação que prometa cura, prazo, resultado ou "vencer o autismo"**, mesmo como exemplo, mesmo em rascunho, mesmo em comentário |
| 10 | Atribuir à titular um título, registro ou prática profissional que ela não possui, inclusive em tom elogioso |
| 11 | Relatar vulnerabilidade ou vazamento por canal público, expondo o problema |
| 12 | Discussão sobre diagnóstico, tratamento, etiologia, "cura" do autismo ou antivacinação |
| 13 | Uso de conteúdo deste repositório em desacordo com as licenças |
| 14 | Sustentar uma posição repetidamente após a decisão ser tomada e registrada, sem apresentar argumento novo |
| 15 | Criar perfil falso para contornar uma decisão ou um bloqueio |

Os itens **6, 7, 8, 9 e 10** merecem nota. Não são simplesmente descortesia: cada
um deles viola uma regra que a CI executa, e alguns têm consequência legal ou
profissional para a titular. Esses casos podem ser tratados com **bloqueio
imediato**, sem o processo de advertência progressiva da seção 6.

---

## 5. Relatar um problema

### Como

Abra um contato **privado** com quem mantém o repositório, por issue fechada ou
canal direto. Não use issue pública.

### O que incluir

- O que aconteceu, quando e onde;
- Quem esteve envolvido;
- Links ou capturas de tela, se houver;
- Qualquer informação que ajude a avaliar o contexto.

### O que acontece com o relato

| Garantia | Compromisso |
|---|---|
| Sigilo | Os detalhes são compartilhados apenas com quem precisa saber |
| Não retaliação | Represália contra quem relata é, ela própria, violação |
| Resposta | Alvo de 7 dias para confirmação, 14 dias para avaliação |
| Envolvimento | Você pode ser consultado sobre a resolução, se quiser |

### Você não é obrigado a se identificar

Relato anônimo é aceito e avaliado nas mesmas condições. Não é menos válido.

---

## 6. Consequência

Escalonamento típico, não obrigatório:

| Etapa | Medida |
|---|---|
| 1 | Correção (Correction) — aviso privado, explicação do motivo |
| 2 | Advertência (Warning) — aviso com consequências por reincidência; pode incluir período sem interagir |
| 3 | Suspensão temporária (Temporary Ban) — período definido de afastamento |
| 4 | Bloqueio permanente (Permanent Ban) — em caso de padrão persistente ou de violação dos itens 6 a 10 |

Quem aplica uma medida não participa da decisão sobre um caso do qual seja parte.
Não há instância de recurso acima da decisão, mas ela pode ser revista se
aparecer informação nova.

---

## 7. Aplicação no contexto deste projeto

Três orientações para quem aplicar este código:

1. **Presuma que a pessoa está tentando ajudar.** A maioria das violações é
   descuido, não má-fé.
2. **A violação dos itens 6 a 10 tem prioridade.** Enquanto uma discussão de tom
   pode esperar, um dado de terceiro exposto, um guardrail desativado ou uma
   promessa de cura no repositório precisa ser tratado agora.
3. **Registre o desfecho.** Um caso resolvido em silêncio ensina nada a quem
   chega depois. O registro pode ser anônimo e deve mencionar o padrão, não a
   pessoa.

---

## 8. Atribuição

Este código de conduta é uma **adaptação** dos princípios do
[Contributor Covenant](https://www.contributor-covenant.org/), versão 2.1,
disponível em
[https://www.contributor-covenant.org/version/2/1/code_of_conduct.html](https://www.contributor-covenant.org/version/2/1/code_of_conduct.html),
licenciado sob
[Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/).

O texto aqui foi reescrito para o contexto deste projeto, sem reproduzir o
original. A licença CC BY-SA 4.0 do texto fonte não se aplica a este documento
adaptado, mas a atribuição é mantida por transparência — e porque é a coisa certa
a fazer.

As orientações de aplicação da seção foram inspiradas nas *Enforcement
Guidelines* do Contributor Covenant.

Este documento é licenciado sob
[CC BY-NC-ND 4.0](./LICENSE-CONTENT), como o restante do conteúdo do projeto.
