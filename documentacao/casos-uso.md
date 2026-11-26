# Casos de Uso - AquaCare

## Atores

- **Aquarista:** usuário comum (papel USER). Cuida dos próprios aquários.
- **Administrador:** usuário com papel ADMIN. Mantém o catálogo de animais e plantas.
- **Sistema:** o backend, quando faz uma ação sozinho (análise, diagnóstico, notificação).

## Regras que valem para todos os casos de uso

- Menos cadastro, login, recuperar senha e redefinir senha, todo caso de uso exige estar logado. Sem token JWT válido, a API responde **401**.
- Quando o caso de uso mexe em um recurso (aquário, registro, equipamento, lembrete etc.), o sistema confere se ele é do usuário logado. Se não for, a API responde **403 (acesso negado)**.
- Se o recurso não existir, a API responde **404**. Se uma regra de negócio for violada, responde **400** com a mensagem do erro.
- As regras citadas como **RNxx** estão em [requisitos.md](requisitos.md).

Cada caso de uso tem uma linha **Situação**, que diz o que já está pronto no app e no backend.

---

## UC-01 - Cadastrar Usuário (RF01)

**Ator:** Aquarista
**Pré-condição:** Não pode existir outro usuário com o mesmo e-mail.
**Situação:** Parcial. Pronto no backend (`POST /usuarios/cadastrar`). O app ainda não tem tela de cadastro.

**Fluxo principal:**
1. O usuário acessa a tela de cadastro.
2. O usuário informa nome, e-mail e senha.
3. O usuário confirma.
4. O sistema valida os dados, salva a senha com hash BCrypt e cria a conta com o papel USER.

**Fluxos alternativos e exceções:**
- Campo vazio ou e-mail em formato inválido: o sistema recusa (400).
- E-mail já cadastrado: o sistema mostra "E-mail já cadastrado." (400).

---

## UC-02 - Realizar Login (RF01)

**Ator:** Aquarista, Administrador
**Pré-condição:** O usuário deve estar cadastrado.
**Situação:** Implementado. Tela `login.tsx` + `POST /usuarios/login`.

**Fluxo principal:**
1. O usuário abre o app. Se não tem token salvo, o app mostra a tela de login.
2. O usuário informa e-mail e senha e toca em "Entrar".
3. O sistema confere a senha e gera um token JWT válido por 7 dias.
4. O app guarda o token com segurança (SecureStore) e abre as abas principais.

**Fluxos alternativos e exceções:**
- E-mail ou senha errados: o app mostra "E-mail ou senha inválidos.".
- O usuário já tem um token salvo: o app abre direto nas abas, sem pedir login.
- Sair: na aba Perfil, o botão "Sair" apaga o token e volta para o login.

---

## UC-03 - Recuperar Senha (RF02)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um e-mail cadastrado.
**Situação:** Parcial. Pronto no backend (`/usuarios/recuperar-senha` e `/usuarios/redefinir-senha`). Sem tela no app.

**Fluxo principal:**
1. O usuário informa o e-mail.
2. O sistema gera um código e envia por e-mail. O código vale por 30 minutos.
3. O usuário informa o código e a nova senha.
4. O sistema troca a senha e marca o código como usado.

**Fluxos alternativos e exceções:**
- E-mail não cadastrado: o sistema mostra "Email não encontrado." (400).
- Código inexistente: o sistema responde 404.
- Código expirado ou já usado: o sistema mostra "Token foi expirado ou já foi usado." (400).

---

## UC-04 - Gerenciar Conta (RF03)

**Ator:** Aquarista
**Pré-condição:** O usuário deve estar logado.
**Situação:** Parcial. Pronto no backend (`GET /usuarios/me`, `PUT` e `DELETE /usuarios/{id}`). No app, a tela Perfil só tem o botão Sair.

**Fluxo principal:**
1. O usuário acessa a tela de perfil.
2. O sistema mostra nome, e-mail, data de cadastro e papel.
3. O usuário altera nome e e-mail e confirma, ou escolhe excluir a conta.
4. O sistema salva a alteração e devolve um **token novo**, que o app deve guardar no lugar do antigo (o token é ligado ao e-mail). Se o usuário escolheu excluir, o sistema apaga a conta junto com os aquários, lembretes e celulares cadastrados (RN20).

**Fluxos alternativos e exceções:**
- Tentar alterar ou excluir a conta de outra pessoa: "Você só pode alterar/excluir sua conta!" (403).
- Nome vazio ou e-mail inválido: o sistema recusa (400).
- O novo e-mail já é de outra conta: o sistema mostra "E-mail já cadastrado." (400).

---

## UC-05 - Cadastrar Aquário (RF04)

**Ator:** Aquarista
**Pré-condição:** O usuário deve estar logado.
**Situação:** Parcial. Pronto no backend (`POST /aquarios/cadastrar`). No app, o formulário existe na aba Dashboard, mas o aquário fica **só na memória do app** e não é enviado para a API.

**Fluxo principal:**
1. O usuário acessa a aba Dashboard.
2. O usuário informa nome, litragem e tipo de água (Doce ou Marinho).
3. O usuário toca em "Adicionar".
4. O sistema salva o aquário com o nível de plantas, se está ciclado e se tem injeção de CO2. A data de montagem é a data do cadastro.

**Fluxos alternativos e exceções:**
- Nome vazio ou litragem que não é um número maior que zero: o app não salva.

---

## UC-06 - Visualizar e Selecionar Aquário (RF04)

**Ator:** Aquarista
**Pré-condição:** O usuário deve estar logado.
**Situação:** Implementado (listagem). Aba Dashboard + `GET /aquarios/meus`. O detalhe por id (`GET /aquarios/{id}`) só existe no backend.

**Fluxo principal:**
1. O usuário abre a aba Dashboard.
2. O app busca os aquários do usuário na API e mostra um card para cada um, com nome, litragem e tipo de água.
3. O primeiro aquário já vem selecionado.
4. O usuário toca em um card. Esse aquário passa a ser o selecionado (borda ciano e ✓) e é usado na aba Parâmetros.

**Fluxos alternativos e exceções:**
- O usuário não tem aquários: o app mostra "Você ainda não tem aquários. Cadastre o primeiro!".
- Erro na API: o app mostra a mensagem de erro em vermelho.

---

## UC-07 - Editar Aquário (RF04)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado.
**Situação:** Parcial. Pronto no backend (`PUT /aquarios/{id}`). Sem tela no app.

**Fluxo principal:**
1. O usuário escolhe o aquário e abre a edição.
2. O usuário altera nome, litragem, tipo de água, nível de plantas, se está ciclado e se tem CO2.
3. O usuário confirma.
4. O sistema salva os dados.

**Fluxos alternativos e exceções:**
- Trocar o tipo de água (DOCE ↔ MARINHO) de um aquário que já tem animais ou plantas: o sistema recusa com "Não é possível alterar o tipo de água de um aquário que já possui espécies associadas." (400) (RN17).
- Aquário de outro usuário: acesso negado (403).

---

## UC-08 - Excluir Aquário (RF04)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado.
**Situação:** Parcial. Pronto no backend (`DELETE /aquarios/{id}`). Sem tela no app.

**Fluxo principal:**
1. O usuário escolhe o aquário e toca em "Excluir".
2. O sistema pede confirmação.
3. O usuário confirma.
4. O sistema exclui o aquário e, junto com ele, os equipamentos, animais, plantas, registros e lembretes desse aquário (RN20).

**Fluxos alternativos e exceções:**
- O usuário cancela: nada muda.
- Aquário de outro usuário: acesso negado (403).

---

## UC-09 - Associar Animal ao Aquário (RF05, RF09)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado.
**Situação:** Parcial. Pronto no backend (`POST /animal-aquario/associar`). Sem tela no app.

**Fluxo principal:**
1. O usuário escolhe o aquário e toca em "Adicionar animal".
2. O usuário escolhe o animal no catálogo e informa a quantidade.
3. O usuário confirma.
4. O sistema confere se o animal é do mesmo tipo de água do aquário (RN17).
5. O sistema salva a associação.
6. O sistema devolve a lista de alertas da associação (hoje, só o alerta de ciclagem).

**Fluxos alternativos e exceções:**
- Animal de água doce em aquário marinho: o cadastro **é bloqueado** com "<animal> é uma espécie de água doce e não pode ser adicionada a um aquário marinho." (400).
- Animal de água salgada em aquário de água doce: o cadastro **é bloqueado** com "<animal> é uma espécie de água salgada e não pode ser adicionada a um aquário de água doce." (400).
- O animal já está no aquário: o sistema soma a quantidade nova à existente (RN14).
- Aquário não ciclado com menos de 30 dias: o cadastro é feito, mas volta um alerta ATENCAO de ciclagem (RN11).
- O animal é incompatível com outro animal ou com uma planta do aquário: o cadastro **não é bloqueado**. A incompatibilidade aparece como alerta ATENCAO no diagnóstico (UC-14, UC-19, RN05 e RN06).
- Aquário de outro usuário: acesso negado (403).

---

## UC-10 - Associar Planta ao Aquário (RF06, RF09)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado.
**Situação:** Parcial. Pronto no backend (`POST /planta-aquario/associar`). Sem tela no app.

**Fluxo principal:**
1. O usuário escolhe o aquário e toca em "Adicionar planta".
2. O usuário escolhe a planta no catálogo e informa a quantidade.
3. O usuário confirma.
4. O sistema confere se o aquário é de água doce (RN17).
5. O sistema salva a associação.

**Fluxos alternativos e exceções:**
- Aquário marinho: o cadastro **é bloqueado** com "As plantas do catálogo são de água doce e não podem ser adicionadas a um aquário marinho." (400).
- A planta já está no aquário: o sistema soma a quantidade nova à existente (RN14).
- A faixa de pH ou de temperatura da planta não se cruza com a de algum animal ou planta do aquário: o cadastro **não é bloqueado**. A incompatibilidade aparece como alerta ATENCAO no diagnóstico (UC-14, UC-19 e RN06).
- Aquário de outro usuário: acesso negado (403).

---

## UC-11 - Alterar Quantidade ou Remover Espécie do Aquário (RF05, RF06)

**Ator:** Aquarista
**Pré-condição:** O aquário deve ter pelo menos um animal ou planta associado.
**Situação:** Parcial. Pronto no backend (`PUT` e `DELETE` em `/animal-aquario/{id}` e `/planta-aquario/{id}`). Sem tela no app.

**Fluxo principal:**
1. O usuário escolhe o aquário e abre a lista de espécies dele.
2. O usuário altera a quantidade de uma espécie, ou toca na lixeira para remover.
3. O usuário confirma.
4. O sistema salva a nova quantidade ou remove a associação.

**Fluxos alternativos e exceções:**
- Associação não encontrada: 404.
- Associação de aquário de outro usuário: acesso negado (403).

---

## UC-12 - Consultar Enciclopédia de Espécies (RF07)

**Ator:** Aquarista, Administrador
**Pré-condição:** O usuário deve estar logado.
**Situação:** Parcial. Pronto no backend (`GET` em `/animal` e `/planta`). No app, a aba Espécies existe, mas está vazia.

**Fluxo principal:**
1. O usuário abre a aba Espécies.
2. O sistema lista os animais e as plantas do catálogo.
3. O usuário busca por nome popular ou nome científico (basta parte do nome, sem diferenciar maiúsculas), ou filtra (animais por agressividade ou região de nado; plantas por dificuldade ou iluminação).
4. O usuário toca em uma espécie e vê os detalhes (faixas de pH e temperatura, tamanho médio, comportamento etc.).

**Fluxos alternativos e exceções:**
- Nenhuma espécie encontrada na busca: o sistema mostra a lista vazia.
- Espécie não encontrada pelo id: 404.

---

## UC-13 - Gerenciar Catálogo de Espécies (RF08)

**Ator:** Administrador
**Pré-condição:** O usuário deve estar logado com o papel ADMIN.
**Situação:** Parcial. Pronto no backend (`POST`, `PUT` e `DELETE` em `/animal` e `/planta`). Sem tela no app.

**Fluxo principal:**
1. O administrador acessa o catálogo.
2. O administrador escolhe cadastrar, editar ou excluir um animal ou planta.
3. Para cadastrar ou editar, informa os dados da espécie (nomes, faixas de pH e temperatura, comportamento, tamanho médio, sensibilidades etc.).
4. O administrador confirma.
5. O sistema salva ou exclui a espécie.

**Fluxos alternativos e exceções:**
- Usuário com papel USER tenta escrever no catálogo: acesso negado (403).
- Cadastrar um animal (ou uma planta) com nome científico que já existe: "Já existe uma espécie cadastrada com esse nome científico." (400).
- Excluir uma espécie que está em algum aquário: "Esta espécie está associada a aquários e não pode ser excluída." (400).
- Espécie não encontrada: 404.

---

## UC-14 - Verificar Compatibilidade (RF09)

**Ator:** Sistema
**Pré-condição:** O aquário deve ter espécies associadas.
**Situação:** Parcial. Pronto no backend (`CompatibilidadeService` e `DiagnosticoService`). Sem tela no app.

A incompatibilidade entre espécies **não bloqueia** nenhum cadastro, nem de animal nem de planta. Ela sempre aparece como alerta ATENCAO no diagnóstico. O único bloqueio na hora de associar é o tipo de água (RN17).

**Fluxo principal (animais):**
1. Durante o diagnóstico (UC-19), o sistema pega todos os animais do aquário.
2. O sistema compara cada par de animais diferentes pelas regras da RN05: faixas de pH, temperatura, gH e salinidade; agressividade e territorialismo na mesma região de nado; e risco de predação (um animal com 3 vezes ou mais o tamanho do outro).
3. Para cada par incompatível, o sistema cria um alerta ATENCAO: "<A> pode ser incompatível com <B>.", com a recomendação de observar os animais e separá-los se houver estresse.

**Fluxo principal (plantas):**
1. Durante o diagnóstico (UC-19), o sistema pega todas as plantas do aquário.
2. O sistema compara as faixas de pH e temperatura de cada planta com as de cada animal e de cada outra planta (RN06).
3. Para cada par sem faixa em comum, o sistema cria um alerta ATENCAO: "<planta> e <espécie> não têm faixa de pH ou temperatura em comum.", com a recomendação de manter a água na faixa da espécie mais sensível ou trocar a planta.

**Fluxos alternativos e exceções:**
- O aquário tem só uma espécie, ou só animais da mesma espécie: não há par para comparar e nenhum alerta é criado.

---

## UC-15 - Registrar Parâmetros (RF10)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado e selecionado.
**Situação:** Parcial. Pronto no backend (`POST /registro/cadastrar`). No app, o formulário existe na aba Parâmetros, mas o registro fica **só na memória do app** e não é enviado para a API.

**Fluxo principal:**
1. O usuário abre a aba Parâmetros. O app mostra qual aquário está sendo monitorado.
2. O usuário informa pH, temperatura e amônia (obrigatórios) e, se quiser, nitrito e nitrato. A API também aceita gH, kH, CO2, salinidade, cálcio e magnésio.
3. O usuário toca em "Salvar".
4. O sistema salva o registro com a data e a hora atuais.
5. O sistema analisa o registro (UC-18) e devolve a lista de alertas.

**Fluxos alternativos e exceções:**
- Falta pH, temperatura ou amônia, ou o valor não é um número: o app não salva. O app aceita vírgula como separador decimal.
- Aquário **marinho** sem salinidade: o registro é recusado com a mensagem "Salinidade é obrigatória para o registro de parâmetros em aquários marinhos." (400).
- Aquário de outro usuário: acesso negado (403).

---

## UC-16 - Editar ou Excluir Registro de Parâmetros (RF10)

**Ator:** Aquarista
**Pré-condição:** O aquário deve ter pelo menos um registro.
**Situação:** Parcial. Pronto no backend (`PUT` e `DELETE /registro/{id}`). Sem tela no app.

**Fluxo principal:**
1. O usuário abre o histórico (UC-17) e escolhe um registro.
2. O usuário altera os valores e confirma, ou toca em "Excluir" e confirma.
3. Se foi edição, o sistema salva os novos valores, **mantendo a data e a hora originais** do registro.
4. O sistema **refaz a análise** (UC-18), troca os alertas antigos do registro pelos novos e devolve a nova lista de alertas.
5. Se foi exclusão, o sistema apaga o registro e os alertas dele (RN20).

**Fluxos alternativos e exceções:**
- Aquário marinho e a edição remove a salinidade: o sistema recusa (400).
- Registro de outro usuário: acesso negado (403).
- Registro não encontrado: 404.

---

## UC-17 - Visualizar Histórico de Registros (RF11)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado.
**Situação:** Parcial. Pronto no backend (`GET /registro/aquario/{id}`). No app, a aba Parâmetros só mostra quantos registros foram feitos na sessão.

**Fluxo principal:**
1. O usuário escolhe o aquário e abre o histórico.
2. O sistema busca todos os registros do aquário.
3. O sistema mostra cada registro com a data, os valores medidos e os alertas que foram gerados naquele registro.

**Fluxos alternativos e exceções:**
- Não há registros: a API devolve uma lista vazia, e a tela deve avisar que não há dados.
- Aquário de outro usuário: acesso negado (403).

---

## UC-18 - Analisar Registro (RF12)

**Ator:** Sistema
**Pré-condição:** Um registro de parâmetros acabou de ser cadastrado (UC-15) ou editado (UC-16).
**Situação:** Parcial. Pronto no backend (`AnaliseParametroService`). O app ainda não mostra os alertas.

**Fluxo principal:**
1. O sistema pega os animais associados ao aquário.
2. Para cada animal, o sistema compara:
   - pH e temperatura com a faixa do animal. Fora da faixa: alerta **CRITICO**.
   - Amônia tóxica (NH3, calculada pela RN03) com o limite seguro do animal (RN04). Acima do limite: alerta **CRITICO**.
   - Nitrito (se informado) com o limite seguro do animal (RN04). Acima do limite: alerta **ATENCAO**.
3. Se o aquário é **marinho**, o sistema também confere cálcio (380–450 ppm) e magnésio (1250–1400 ppm), quando informados. Fora da faixa: alerta **ATENCAO** (RN10).
4. Cada alerta tem o parâmetro, a mensagem, a severidade e uma recomendação de ação.
5. O sistema salva os alertas junto do registro, para o histórico, e devolve a lista ao usuário.

**Fluxos alternativos e exceções:**
- O aquário não tem animais: o sistema cria o alerta ATENCAO "Cadastre espécies para receber análises.". No aquário marinho, ainda confere cálcio e magnésio.
- Todos os valores estão dentro do limite: a lista de alertas volta vazia.

---

## UC-19 - Diagnosticar Aquário (RF13)

**Ator:** Aquarista (pede o diagnóstico), Sistema (faz a análise)
**Pré-condição:**
- O usuário deve estar logado e o aquário deve ser dele.
- O aquário deve ter pelo menos um registro de parâmetros.
**Situação:** Parcial. Pronto no backend (`GET /aquarios/{id}/diagnostico`). Sem tela no app.

**Fluxo principal:**
1. O usuário escolhe o aquário e pede o diagnóstico.
2. O sistema confere se o aquário pertence ao usuário.
3. O sistema pega o **registro mais recente** do aquário.
4. O sistema analisa esse registro contra as espécies do aquário (mesmas regras do UC-18).
5. O sistema confere o grupo mínimo de cada espécie (RN12).
6. O sistema confere a compatibilidade entre os animais (UC-14). Cada par incompatível gera um alerta ATENCAO.
7. O sistema confere as plantas (RN06 e RN18). Cada caso gera um alerta ATENCAO:
   - planta sem faixa de pH ou temperatura em comum com um animal ou com outra planta;
   - planta que precisa de mais luz do que as luminárias do aquário oferecem;
   - planta que precisa de CO2 em aquário sem injeção de CO2.
8. O sistema confere a ciclagem do aquário (RN11).
9. O sistema classifica o estado (RN08):
   - **SAUDAVEL:** nenhum alerta.
   - **ATENCAO:** há alertas, mas nenhum crítico.
   - **CRITICO:** há pelo menos um alerta crítico.
10. O sistema devolve o estado e a lista de alertas, cada um com a recomendação.

**Fluxos alternativos e exceções:**
- **Aquário marinho sem salinidade:** o registro sem salinidade é recusado no cadastro (UC-15). Por isso, ele nunca chega a entrar no diagnóstico.
- **Aquário sem nenhum registro:** o sistema não gera o diagnóstico e mostra "O aquário ainda não possui registros de parâmetros para gerar um diagnóstico." (400).
- **Aquário sem espécies:** o diagnóstico é gerado com o alerta ATENCAO "Cadastre espécies para receber análises.", pedindo o cadastro de espécies. O estado fica pelo menos ATENCAO.
- **Aquário não ciclado com menos de 30 dias:** o sistema adiciona o alerta ATENCAO "Aquário em ciclagem (dia X de 30)…", recomendando monitorar amônia e nitrito e não adicionar novos animais.
- **Recurso de outro usuário:** o sistema nega o acesso (403) e não mostra nada.
- **Aquário não encontrado:** 404.

---

## UC-20 - Recomendar Parâmetros Ideais (RF15)

**Ator:** Aquarista
**Pré-condição:** O aquário deve ter pelo menos um animal associado.
**Situação:** Parcial. Pronto no backend (`GET /aquarios/{id}/parametros-ideais`). Sem tela no app.

**Fluxo principal:**
1. O usuário escolhe o aquário e pede os parâmetros ideais.
2. O sistema pega os animais do aquário.
3. O sistema calcula a faixa de pH e de temperatura que serve para todos eles (o cruzamento das faixas, RN15).
4. O sistema mostra o pH mínimo e máximo e a temperatura mínima e máxima.

**Fluxos alternativos e exceções:**
- O aquário não tem animais: "Aquário não possui animais associados para calcular parâmetros ideais." (400).
- Os animais não têm uma faixa de pH ou temperatura em comum: "As espécies deste aquário não têm uma faixa de pH ou temperatura em comum. Consulte os alertas de compatibilidade no diagnóstico." (400).
- Aquário de outro usuário: acesso negado (403).

---

## UC-21 - Recomendar Espécies (RF15)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado.
**Situação:** Parcial. Pronto no backend (`GET /aquarios/{id}/especies-recomendadas`). Sem tela no app.

**Fluxo principal:**
1. O usuário escolhe o aquário e pede espécies recomendadas.
2. O sistema percorre os animais do catálogo que são do mesmo tipo de água do aquário (DOCE ou MARINHO).
3. O sistema tira os animais que já estão no aquário.
4. Para cada animal que sobrou, o sistema verifica se ele é compatível com todos os animais e plantas do aquário (RN16).
5. O sistema mostra a lista dos animais compatíveis.

**Fluxos alternativos e exceções:**
- O aquário está vazio: aparecem todos os animais do catálogo com o mesmo tipo de água.
- Nenhum animal compatível: a lista volta vazia.
- Aquário de outro usuário: acesso negado (403).

---

## UC-22 - Dimensionar Equipamento (RF16)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado.
**Situação:** Parcial. Pronto no backend (`/equipamento`). Sem tela no app. O sistema **verifica** o equipamento informado, mas não calcula sozinho um valor ideal para sugerir.

**Fluxo principal:**
1. O usuário escolhe o aquário e cadastra um equipamento: tipo (FILTRO, TERMOSTATO ou ILUMINACAO), nome, marca, modelo e o valor principal (vazão em L/h, potência em W ou lúmens).
2. O sistema compara o valor com a litragem do aquário (RN09):
   - Filtro: vazão de 3 a 5 vezes o volume por hora.
   - Termostato: pelo menos 1 W por litro.
   - Iluminação: de 30 a 60 lúmens por litro.
3. O sistema salva o equipamento e mostra se ele está dimensionado corretamente (sim ou não).

**Fluxos alternativos e exceções:**
- Editar, listar ou excluir equipamentos: `PUT`, `GET` e `DELETE` em `/equipamento`, sempre com a mesma verificação.
- Equipamento sem o valor do seu tipo (filtro sem vazão, termostato sem potência, iluminação sem lúmens): a verificação falha com erro interno (500). Ainda não há validação com mensagem amigável.
- Aquário ou equipamento de outro usuário: acesso negado (403).

---

## UC-23 - Gerenciar Lembrete (RF17)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado.
**Situação:** Parcial. Pronto no backend (`/lembrete`). No app, a aba Lembretes existe, mas está vazia.

**Fluxo principal:**
1. O usuário abre a aba Lembretes e escolhe criar um lembrete.
2. O usuário escolhe o aquário e informa o título e a data e hora do lembrete.
3. O usuário confirma.
4. O sistema salva o lembrete. Os campos "concluído" e "notificado" vêm na requisição e devem ir como falso em um lembrete novo.
5. Depois, o usuário pode ver os lembretes (todos os seus ou os de um aquário), editar, marcar como concluído ou excluir.

**Fluxos alternativos e exceções:**
- Sem título ou sem data: o banco não aceita o lembrete. Ainda não há validação com mensagem amigável para esse caso.
- Aquário ou lembrete de outro usuário: acesso negado (403).

---

## UC-24 - Notificar Lembrete (RF18)

**Ator:** Sistema
**Pré-condição:**
- O usuário deve ter pelo menos um lembrete.
- O celular do usuário deve ter registrado o token de push do Expo (`POST /dispositivo/cadastrar`).
**Situação:** Parcial. Pronto no backend (`LembreteSchedulerService` e `NotificacaoPushService`). O app ainda não registra o token de push.

**Fluxo principal:**
1. A cada 60 segundos, o sistema procura lembretes com data e hora já passadas, não concluídos e ainda não notificados.
2. Para cada lembrete, o sistema envia uma notificação push, pela API do Expo, para todos os celulares cadastrados do usuário.
3. O sistema marca o lembrete como notificado, para não enviar de novo.

**Fluxos alternativos e exceções:**
- Não há lembretes vencidos: o sistema não faz nada até a próxima verificação.
- Lembrete já concluído: o sistema pula esse lembrete.
- O usuário não tem celular cadastrado: nenhum push é enviado, mas o lembrete é marcado como notificado.

---

## UC-25 - Gerar Gráficos (RF14)

**Ator:** Aquarista
**Situação:** **Não implementado (planejado).** Não existe tela de gráfico nem endpoint próprio.

**Fluxo planejado:**
1. O usuário escolhe o aquário e um parâmetro (pH, temperatura, amônia etc.).
2. O app busca o histórico de registros (`GET /registro/aquario/{id}`).
3. O app mostra um gráfico com a variação do parâmetro ao longo dos dias.

**Exceção planejada:**
- Menos de dois registros: o app avisa que não há dados suficientes para o gráfico.
