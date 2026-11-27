# Visão do Produto — AquaCare

## O que é o AquaCare

O AquaCare é um aplicativo para gerenciamento e análise de aquários. Ele foi feito para ajudar aquaristas, principalmente iniciantes, a manterem seus aquários saudáveis sem precisar entender a fundo de química da água.

A ideia central é simples. O usuário mede os parâmetros da água (pH, temperatura, amônia etc.) com kits de teste comuns, vendidos em qualquer loja de aquarismo, e registra esses valores no app. O AquaCare analisa esses dados automaticamente e cruza com as necessidades das espécies cadastradas naquele aquário. No fim, ele devolve um diagnóstico: se está tudo certo, o que está fora do ideal e o que fazer.

O sistema tem duas partes:

- **App** (React Native + TypeScript + Expo): a tela que o usuário usa no celular.
- **Backend** (Java + Spring Boot + MySQL): a API que guarda os dados e faz os cálculos e as análises.

## Qual problema ele resolve

Cuidar de um aquário parece simples. Na prática, é preciso manter vários fatores em equilíbrio ao mesmo tempo: pH, temperatura, amônia, nitrito, compatibilidade entre as espécies, tamanho certo dos equipamentos etc. Um iniciante geralmente não sabe interpretar esses números. Ele também não sabe se duas espécies podem viver juntas no mesmo aquário. Isso leva a erros de manejo que, no pior caso, matam os animais.

Os aplicativos que já existem (como Acuaryo, Diário do Aquário e AquaPeixe) só guardam os dados registrados. Eles não cruzam essas informações com o que cada espécie precisa. O AquaCare se diferencia justamente por fazer essa análise: ele não é só um caderno digital, é uma ferramenta que interpreta os dados e avisa o usuário quando algo está errado.

## O que o sistema faz, na prática

- O usuário cadastra seus aquários, de **água doce** ou **marinha**, e informa quais peixes e plantas tem em cada um. O sistema não deixa colocar espécie de água doce em aquário marinho, nem o contrário.
- O usuário registra as medições da água. pH, temperatura e amônia são obrigatórios. Nitrito, nitrato, gH, kH, CO2, salinidade, cálcio e magnésio são opcionais (no aquário marinho, a salinidade é obrigatória).
- O sistema compara os parâmetros com a faixa que cada espécie do aquário tolera e gera alertas com uma ação recomendada.
- O sistema calcula quanto da amônia é realmente tóxica (NH3). Esse valor depende do pH e da temperatura, e da salinidade no aquário marinho.
- O sistema verifica se as espécies do aquário são compatíveis entre si, tanto pela água quanto pelo comportamento (agressividade, territorialismo e risco de predação). A incompatibilidade não impede o cadastro, mas aparece como alerta no diagnóstico.
- O sistema verifica se as plantas recebem luz suficiente e se têm o CO2 de que precisam.
- O sistema classifica o estado do aquário em **SAUDAVEL**, **ATENCAO** ou **CRITICO**.
- O usuário vê o histórico das medições e um gráfico com a variação de cada parâmetro ao longo dos dias.
- O sistema verifica se o filtro, o termostato e a iluminação cadastrados têm o tamanho certo para a litragem do aquário.
- O sistema sugere a faixa ideal de pH e temperatura para o aquário. O backend também sabe sugerir as espécies que combinam com ele (essa tela ainda não existe no app).
- O usuário pode criar lembretes de manutenção (como trocas de água) e recebe uma notificação no celular na hora de cada um.
- O usuário pode consultar uma enciclopédia de espécies. Só o administrador cadastra e edita as espécies do catálogo.

> **Situação atual:** as funções principais estão prontas no app e no backend: conta, aquários, espécies, registros com análise, diagnóstico, gráfico, equipamentos e lembretes com notificação. Algumas funções existem só no backend, como alterar a conta, as telas de administração do catálogo e as espécies recomendadas. O status de cada função está em [requisitos.md](requisitos.md).

## Para quem é

O foco principal são **aquaristas iniciantes**, que ainda não têm experiência para interpretar sozinhos os parâmetros da água ou avaliar se as espécies que escolheram combinam entre si.

Também existe o papel de **administrador**, que mantém o catálogo de animais e plantas usado pela enciclopédia e pelas análises.

## Proposta de valor

O app funciona como um **apoio à decisão**. Ele não substitui o julgamento do usuário, mas dá informação suficiente para que ele tome decisões melhores sobre o manejo do aquário:

- transforma números soltos em alertas claros, cada um com uma ação recomendada;
- leva em conta as espécies daquele aquário, e não uma tabela genérica;
- avisa antes que o problema fique grave, com diagnóstico e lembretes.
