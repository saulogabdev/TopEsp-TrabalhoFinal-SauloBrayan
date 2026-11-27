# Casos de Uso - AquaCare

## Atores

- **Aquarista:** usuário comum (papel USER). Cuida dos próprios aquários.
- **Administrador:** usuário com papel ADMIN. Mantém o catálogo de animais e plantas.
- **Sistema:** o backend ou o app, quando fazem uma ação sozinhos (análise, diagnóstico, notificação).

## Regras que valem para todos os casos de uso

- Menos cadastro, login, recuperar senha e redefinir senha, todo caso de uso exige estar logado. Sem token JWT válido, a API responde **401**.
- Quando o caso de uso mexe em um recurso (aquário, registro, equipamento, lembrete etc.), o sistema confere se ele é do usuário logado. Se não for, a API responde **403 (acesso negado)**.
- Se o recurso não existir, a API responde **404**. Se uma regra de negócio for violada, responde **400** com a mensagem do erro.
- No app, se a API responder 401 ou 403, o app sai da conta e mostra "Sua sessão expirou. Entre novamente.". Sem internet, mostra "Não foi possível conectar ao servidor. Verifique sua internet e tente de novo.".
- No app, quase tudo depende do **aquário selecionado** no Dashboard. Sem aquário selecionado, as abas pedem para escolher um.
- As regras citadas como **RNxx** estão em [requisitos.md](requisitos.md).

Cada caso de uso tem uma linha **Situação**, que diz o que já está pronto no app e no backend.

---

## UC-01 - Cadastrar Usuário (RF01)

**Ator:** Aquarista
**Pré-condição:** Não pode existir outro usuário com o mesmo e-mail.
**Situação:** Implementado. Tela `cadastro.tsx` + `POST /usuarios/cadastrar`.

**Fluxo principal:**
1. Na tela de login, o usuário toca em "Não tem conta? Criar conta".
2. O usuário informa nome, e-mail, senha e a confirmação da senha.
3. O usuário toca em "Criar conta".
4. O sistema salva a senha com hash BCrypt e cria a conta com o papel USER.
5. O app já entra na conta e abre as abas principais.

**Fluxos alternativos e exceções:**
- Campo vazio: o app mostra "Preencha nome, e-mail e senha.".
- E-mail em formato inválido: o app mostra "Informe um e-mail válido.".
- Senha com menos de 6 caracteres: o app mostra "A senha precisa ter pelo menos 6 caracteres.". Essa regra existe só no app.
- Senha e confirmação diferentes: o app mostra "As senhas não conferem.".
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
- A sessão expirou: o app volta para o login e mostra "Sua sessão expirou. Entre novamente.".
- Sair: o botão "Sair da conta" (aba Perfil) ou o ícone de saída no cabeçalho apaga o token, cancela as notificações agendadas e volta para o login.

---

## UC-03 - Recuperar Senha (RF02)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um e-mail cadastrado.
**Situação:** Implementado. Tela `recuperar-senha.tsx` + `/usuarios/recuperar-senha` e `/usuarios/redefinir-senha`.

**Fluxo principal:**
1. Na tela de login, o usuário toca em "Esqueci minha senha".
2. O usuário informa o e-mail e toca em "Enviar código".
3. O sistema gera um código e envia por e-mail. O código vale por 30 minutos.
4. O usuário cola o código, informa a nova senha e a confirmação e toca em "Redefinir senha".
5. O sistema troca a senha e marca o código como usado.
6. O app mostra que deu certo e oferece o botão "Ir para o login".

**Fluxos alternativos e exceções:**
- E-mail em formato inválido: o app mostra "Informe um e-mail válido.".
- E-mail não cadastrado: o sistema mostra "Email não encontrado." (400).
- Nova senha com menos de 6 caracteres ou diferente da confirmação: o app avisa e não envia.
- Código inexistente: o sistema responde 404.
- Código expirado ou já usado: o sistema mostra "Token foi expirado ou já foi usado." (400).
- O usuário quer outro código: ele volta para a etapa do e-mail e pede de novo.

---

## UC-04 - Gerenciar Conta (RF03)

**Ator:** Aquarista
**Pré-condição:** O usuário deve estar logado.
**Situação:** Parcial. O app só **mostra** os dados. Alterar e excluir a conta existem só no backend (`PUT` e `DELETE /usuarios/{id}`).

**Fluxo principal:**
1. O usuário abre a aba Perfil.
2. O app busca os dados do usuário (`GET /usuarios/me`) e mostra nome, e-mail, o selo "Administrador" (se for ADMIN), a data de cadastro ("Membro desde") e a quantidade de aquários.
3. *(Só no backend)* O usuário altera nome e e-mail, ou pede para excluir a conta.
4. *(Só no backend)* O sistema salva a alteração e devolve um **token novo** (o token é ligado ao e-mail). Na exclusão, apaga a conta junto com os aquários, lembretes e celulares cadastrados (RN20).

**Fluxos alternativos e exceções:**
- Tentar alterar ou excluir a conta de outra pessoa: "Você só pode alterar/excluir sua conta!" (403).
- Nome vazio ou e-mail inválido: o sistema recusa (400).
- O novo e-mail já é de outra conta: o sistema mostra "E-mail já cadastrado." (400).

---

## UC-05 - Cadastrar Aquário (RF04)

**Ator:** Aquarista
**Pré-condição:** O usuário deve estar logado.
**Situação:** Implementado. Dashboard (`AquarioForm.tsx`) + `POST /aquarios/cadastrar`.

**Fluxo principal:**
1. No card "Meus Aquários" do Dashboard, o usuário toca em "Novo".
2. O usuário informa nome e litragem, escolhe o tipo de água (Doce ou Marinho) e o nível de plantas (Poucas, Médias ou Muitas), e marca se tem injeção de CO2 e se o aquário já está ciclado.
3. O usuário toca em "Criar aquário".
4. O sistema salva o aquário. A data de montagem é a data do cadastro.
5. O app atualiza a lista e já seleciona o aquário novo.

**Fluxos alternativos e exceções:**
- Nome vazio ou litragem que não é um número maior que zero: o app mostra "Informe o nome e a litragem do aquário.".
- Aquário não marcado como ciclado: ele fica **em ciclagem** por 30 dias (RN11).

---

## UC-06 - Visualizar e Selecionar Aquário (RF04)

**Ator:** Aquarista
**Pré-condição:** O usuário deve estar logado.
**Situação:** Implementado. Dashboard + `GET /aquarios/meus`.

**Fluxo principal:**
1. O usuário abre o Dashboard.
2. O app busca os aquários do usuário e mostra um card para cada um, com nome, litragem e tipo de água.
3. O primeiro aquário já vem selecionado.
4. O usuário toca em um card. Esse aquário passa a ser o selecionado (com ✓) e é usado nas abas Parâmetros, Espécies e Lembretes.
5. Para o aquário selecionado, o Dashboard mostra: um banner com litragem, tipo de água, data de montagem, ciclagem, CO2 e nível de plantas; o diagnóstico (UC-19); as espécies do aquário; os equipamentos (UC-22); o total de peixes e de espécies; e atalhos para "Registrar Parâmetros" e "Ver Catálogo de Espécies".

**Fluxos alternativos e exceções:**
- O usuário não tem aquários: o app mostra "Nenhum aquário criado. Toque em + Novo para criar o primeiro.".
- Erro na API: o app mostra a mensagem de erro em vermelho.

---

## UC-07 - Editar Aquário e Encerrar Ciclagem (RF04)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado.
**Situação:** Implementado. Dashboard (`ModalEditarAquario.tsx`, `ModalEncerrarCiclagem.tsx`) + `PUT /aquarios/{id}`.

**Fluxo principal:**
1. No card do aquário, o usuário toca no ícone de editar.
2. O app abre uma janela com os dados atuais.
3. O usuário altera nome, litragem, tipo de água, nível de plantas ou injeção de CO2.
4. O usuário toca em "Salvar alterações".
5. O sistema salva os dados e o app recarrega o diagnóstico.

**Fluxo alternativo (encerrar ciclagem):**
1. Se o aquário está em ciclagem, o banner mostra "Em ciclagem · dia X de 30" e um botão para encerrar.
2. O app abre uma janela que explica o que é a ciclagem e pede para só encerrar se os testes mostrarem amônia e nitrito zerados.
3. O usuário confirma e o sistema marca o aquário como ciclado.

**Fluxos alternativos e exceções:**
- Trocar o tipo de água (DOCE ↔ MARINHO) de um aquário que já tem animais ou plantas: o sistema recusa com "Não é possível alterar o tipo de água de um aquário que já possui espécies associadas." (400) (RN17).
- Aquário de outro usuário: acesso negado (403).

---

## UC-08 - Excluir Aquário (RF04)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário cadastrado.
**Situação:** Implementado. Dashboard (`ModalExcluirAquario.tsx`) + `DELETE /aquarios/{id}`.

**Fluxo principal:**
1. No card do aquário, o usuário toca no ícone de lixeira.
2. O app abre uma janela "Excluir <nome>?", avisa que a ação não pode ser desfeita e lista o que será apagado junto.
3. O usuário toca em "Excluir aquário".
4. O sistema exclui o aquário e, junto com ele, os equipamentos, animais, plantas, registros e lembretes desse aquário (RN20).

**Fluxos alternativos e exceções:**
- O usuário cancela: nada muda.
- Aquário de outro usuário: acesso negado (403).

---

## UC-09 - Associar Animal ao Aquário (RF05, RF09)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário selecionado.
**Situação:** Implementado. Aba Espécies (`EspecieCard.tsx`) + `POST /animal-aquario/associar`.

**Fluxo principal:**
1. Na aba Espécies (Peixes), o usuário escolhe um animal do catálogo e toca para adicionar.
2. O usuário informa a quantidade e confirma.
3. O sistema confere se o animal é do mesmo tipo de água do aquário (RN17).
4. O sistema salva a associação.
5. O sistema devolve a lista de alertas da associação (hoje, só o alerta de ciclagem). O app mostra esses alertas logo abaixo do cartão do animal.

**Fluxos alternativos e exceções:**
- Quantidade que não é um número inteiro maior que zero: o app mostra "Informe uma quantidade inteira maior que zero.".
- Animal de água doce em aquário marinho: o cadastro **é bloqueado** com "<animal> é uma espécie de água doce e não pode ser adicionada a um aquário marinho." (400).
- Animal de água salgada em aquário de água doce: o cadastro **é bloqueado** com "<animal> é uma espécie de água salgada e não pode ser adicionada a um aquário de água doce." (400).
- O animal já está no aquário: o sistema soma a quantidade nova à existente (RN14).
- Aquário em ciclagem: o app mostra um aviso amarelo no topo da aba ("Não é indicado adicionar animais agora"), mas não bloqueia. O cadastro é feito e volta um alerta ATENCAO de ciclagem (RN11).
- O animal é incompatível com outro animal ou com uma planta do aquário: o cadastro **não é bloqueado**. A incompatibilidade aparece como alerta ATENCAO no diagnóstico (UC-14, UC-19, RN05 e RN06).
- Aquário de outro usuário: acesso negado (403).

---

## UC-10 - Associar Planta ao Aquário (RF06, RF09)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário selecionado.
**Situação:** Implementado. Aba Espécies (`PlantaCard.tsx`) + `POST /planta-aquario/associar`.

**Fluxo principal:**
1. Na aba Espécies (Plantas), o usuário escolhe uma planta do catálogo e toca para adicionar.
2. O usuário informa a quantidade de mudas e confirma.
3. O sistema confere se o aquário é de água doce (RN17).
4. O sistema salva a associação.
5. O app mostra "✓ Adicionada ao aquário. Confira o diagnóstico no Dashboard.". A API não devolve alertas aqui: a análise das plantas aparece no diagnóstico.

**Fluxos alternativos e exceções:**
- Quantidade inválida: o app mostra "Informe uma quantidade inteira maior que zero.".
- Aquário marinho: o cadastro **é bloqueado** com "As plantas do catálogo são de água doce e não podem ser adicionadas a um aquário marinho." (400).
- A planta já está no aquário: o sistema soma a quantidade nova à existente (RN14).
- A faixa de pH ou de temperatura da planta não se cruza com a de algum animal ou planta do aquário: o cadastro **não é bloqueado**. A incompatibilidade aparece como alerta ATENCAO no diagnóstico (UC-14, UC-19 e RN06).
- Aquário de outro usuário: acesso negado (403).

---

## UC-11 - Alterar Quantidade ou Remover Espécie do Aquário (RF05, RF06)

**Ator:** Aquarista
**Pré-condição:** O aquário deve ter pelo menos um animal ou planta associado.
**Situação:** Parcial. **Remover** está implementado no app (Dashboard e aba Espécies) + `DELETE` em `/animal-aquario/{id}` e `/planta-aquario/{id}`. **Alterar a quantidade** existe só no backend (`PUT`).

**Fluxo principal (remover):**
1. No card "Espécies do Aquário" do Dashboard, ou na lista do aquário na aba Espécies, o usuário toca na lixeira da espécie.
2. O sistema remove a associação.
3. O app atualiza a lista e, no Dashboard, recarrega o diagnóstico.

**Fluxo alternativo (alterar quantidade, só no backend):**
1. O usuário informa a nova quantidade da espécie.
2. O sistema salva a nova quantidade.

**Fluxos alternativos e exceções:**
- No app, para aumentar a quantidade, o usuário pode adicionar a mesma espécie de novo (a quantidade é somada, RN14). Não há como diminuir sem remover.
- Associação não encontrada: 404.
- Associação de aquário de outro usuário: acesso negado (403).

---

## UC-12 - Consultar Enciclopédia de Espécies (RF07)

**Ator:** Aquarista, Administrador
**Pré-condição:** O usuário deve estar logado.
**Situação:** Parcial. Implementado no app: catálogo, busca por nome e detalhes (aba Espécies + `GET /animal/listar-todos` e `GET /planta/listar-todos`). Os filtros existem só no backend.

**Fluxo principal:**
1. O usuário abre a aba Espécies e escolhe Peixes ou Plantas.
2. O app mostra o catálogo completo.
3. O usuário digita na busca. O app filtra pelo nome popular ou científico (basta parte do nome, sem diferenciar maiúsculas).
4. Cada cartão mostra os detalhes da espécie. Nos peixes: nome científico, faixas de pH e temperatura, agressividade, região de nado, tamanho médio e grupo mínimo. Nas plantas: descrição, dificuldade, luz e se precisa de CO2.

**Fluxos alternativos e exceções:**
- Nenhuma espécie encontrada na busca: o app mostra "Nenhuma espécie encontrada." (ou "Nenhuma planta encontrada.").
- Nenhum aquário selecionado: o catálogo aparece, mas sem o botão de adicionar.
- *(Só no backend)* Filtros por agressividade e região de nado (animais) e por dificuldade e iluminação (plantas).

---

## UC-13 - Gerenciar Catálogo de Espécies (RF08)

**Ator:** Administrador
**Pré-condição:** O usuário deve estar logado com o papel ADMIN.
**Situação:** Parcial. Pronto no backend (`POST`, `PUT` e `DELETE` em `/animal` e `/planta`). Sem tela no app: ele só mostra o selo "Administrador" no perfil.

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
**Situação:** Implementado. Backend (`CompatibilidadeService` e `DiagnosticoService`). No app, os alertas aparecem no card de diagnóstico do Dashboard.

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
**Pré-condição:** O usuário deve ter um aquário selecionado.
**Situação:** Implementado. Aba Parâmetros (`ModalNovoRegistro.tsx`, `RegistroForm.tsx`) + `POST /registro/cadastrar`.

**Fluxo principal:**
1. Na aba Parâmetros, o usuário toca em "Novo".
2. O app abre o painel de registro do aquário selecionado.
3. O usuário informa pH, temperatura e amônia (obrigatórios) e, se quiser, nitrito, nitrato, gH, kH e CO2. No aquário **marinho**, o painel também mostra salinidade, cálcio e magnésio.
4. O usuário toca em "Salvar".
5. O sistema salva o registro com a data e a hora atuais.
6. O sistema analisa o registro (UC-18) e devolve a lista de alertas.
7. O app atualiza o histórico, o gráfico e os alertas do último registro.

**Fluxos alternativos e exceções:**
- Falta pH, temperatura ou amônia: o app mostra "Informe o pH, a temperatura e a amônia.". O app aceita vírgula como separador decimal.
- Aquário **marinho** sem salinidade: o registro é recusado com a mensagem "Salinidade é obrigatória para o registro de parâmetros em aquários marinhos." (400).
- Aquário de outro usuário: acesso negado (403).

---

## UC-16 - Editar ou Excluir Registro de Parâmetros (RF10)

**Ator:** Aquarista
**Pré-condição:** O aquário deve ter pelo menos um registro.
**Situação:** Implementado. Aba Parâmetros (`RegistroCard.tsx`) + `PUT` e `DELETE /registro/{id}`.

**Fluxo principal:**
1. No histórico (UC-17), o usuário toca no ícone de editar ou de lixeira de um registro.
2. Na edição, o app abre o mesmo painel do UC-15 já preenchido. O usuário altera os valores e toca em "Salvar alterações".
3. O sistema salva os novos valores, **mantendo a data e a hora originais** do registro.
4. O sistema **refaz a análise** (UC-18), troca os alertas antigos do registro pelos novos e devolve a nova lista de alertas.
5. Na exclusão, o app pede confirmação no próprio cartão. O usuário confirma e o sistema apaga o registro e os alertas dele (RN20).

**Fluxos alternativos e exceções:**
- Aquário marinho e a edição remove a salinidade: o sistema recusa (400).
- O usuário desiste da exclusão: nada muda.
- Registro de outro usuário: acesso negado (403).
- Registro não encontrado: 404.

---

## UC-17 - Visualizar Histórico de Registros (RF11)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário selecionado.
**Situação:** Implementado. Aba Parâmetros + `GET /registro/aquario/{id}`.

**Fluxo principal:**
1. O usuário abre a aba Parâmetros.
2. O app busca todos os registros do aquário selecionado.
3. Em "Registros Diários", o app mostra um cartão por registro, do mais novo para o mais antigo, com a data, a quantidade de alertas e os valores de pH, temperatura, amônia, nitrito e nitrato.
4. Cada valor aparece colorido conforme os alertas do registro: verde (ok), amarelo (atenção), vermelho (crítico) ou cinza (não medido).

**Fluxos alternativos e exceções:**
- Não há registros: o app mostra "Nenhum registro ainda. Toque em + Novo para registrar a primeira medição.".
- Aquário de outro usuário: acesso negado (403).

---

## UC-18 - Analisar Registro (RF12)

**Ator:** Sistema
**Pré-condição:** Um registro de parâmetros acabou de ser cadastrado (UC-15) ou editado (UC-16).
**Situação:** Implementado. Backend (`AnaliseParametroService`). No app, a aba Parâmetros mostra os alertas do último registro.

**Fluxo principal:**
1. O sistema pega os animais associados ao aquário.
2. Para cada animal, o sistema compara:
   - pH e temperatura com a faixa do animal. Fora da faixa: alerta **CRITICO**.
   - Amônia tóxica (NH3, calculada pela RN03) com o limite seguro do animal (RN04). Acima do limite: alerta **CRITICO**.
   - Nitrito (se informado) com o limite seguro do animal (RN04). Acima do limite: alerta **ATENCAO**.
3. Se o aquário é **marinho**, o sistema também confere cálcio (380–450 ppm) e magnésio (1250–1400 ppm), quando informados. Fora da faixa: alerta **ATENCAO** (RN10).
4. Cada alerta tem o parâmetro, a mensagem, a severidade e uma recomendação de ação.
5. O sistema salva os alertas junto do registro, para o histórico, e devolve a lista.
6. O app mostra o card "Alertas do último registro", com a recomendação de cada alerta e um link "Ver diagnóstico do aquário →".

**Fluxos alternativos e exceções:**
- O aquário não tem animais: o sistema cria o alerta ATENCAO "Cadastre espécies para receber análises.". No aquário marinho, ainda confere cálcio e magnésio.
- Todos os valores estão dentro do limite: a lista de alertas volta vazia e o app mostra "Registro salvo. Nenhum parâmetro fora do ideal.".

---

## UC-19 - Diagnosticar Aquário (RF13)

**Ator:** Aquarista (pede o diagnóstico), Sistema (faz a análise)
**Pré-condição:**
- O usuário deve estar logado e o aquário deve ser dele.
- O aquário deve ter pelo menos um registro de parâmetros.
**Situação:** Implementado. Dashboard (`DiagnosticoCard.tsx`) + `GET /aquarios/{id}/diagnostico`.

**Fluxo principal:**
1. O usuário abre o Dashboard com um aquário selecionado. O app pede o diagnóstico sozinho e pede de novo depois de cada mudança feita na tela.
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
11. O app mostra o card "Diagnóstico do aquário" com o estado em cores (verde: Saudável; amarelo: Atenção; vermelho: Crítico), a quantidade de alertas e cada alerta com a recomendação.

**Fluxos alternativos e exceções:**
- **Aquário marinho sem salinidade:** o registro sem salinidade é recusado no cadastro (UC-15). Por isso, ele nunca chega a entrar no diagnóstico.
- **Aquário sem nenhum registro:** o sistema não gera o diagnóstico e responde "O aquário ainda não possui registros de parâmetros para gerar um diagnóstico." (400). O app mostra "Sem diagnóstico ainda. Registre os parâmetros da água para receber a análise.".
- **Aquário sem espécies:** o diagnóstico é gerado com o alerta ATENCAO "Cadastre espécies para receber análises.", pedindo o cadastro de espécies. O estado fica pelo menos ATENCAO.
- **Aquário não ciclado com menos de 30 dias:** o sistema adiciona o alerta ATENCAO "Aquário em ciclagem (dia X de 30)…", recomendando monitorar amônia e nitrito e não adicionar novos animais.
- **Sem problemas:** o app mostra "Nenhum problema encontrado no último registro.".
- **Recurso de outro usuário:** o sistema nega o acesso (403) e não mostra nada.
- **Aquário não encontrado:** 404.

---

## UC-20 - Recomendar Parâmetros Ideais (RF15)

**Ator:** Aquarista
**Pré-condição:** O aquário deve ter pelo menos um animal associado.
**Situação:** Implementado. Aba Parâmetros (`ParametrosIdeaisCard.tsx`) + `GET /aquarios/{id}/parametros-ideais`.

**Fluxo principal:**
1. O usuário abre a aba Parâmetros com um aquário selecionado.
2. O sistema pega os animais do aquário.
3. O sistema calcula a faixa de pH e de temperatura que serve para todos eles (o cruzamento das faixas, RN15).
4. O app mostra o card "Parâmetros Ideais" com o pH mínimo e máximo e a temperatura mínima e máxima.

**Fluxos alternativos e exceções:**
- O aquário não tem animais: o sistema responde "Aquário não possui animais associados para calcular parâmetros ideais." (400). O app mostra "Sem espécies no aquário. Adicione espécies para calcular a faixa ideal.".
- Os animais não têm uma faixa de pH ou temperatura em comum: o sistema responde "As espécies deste aquário não têm uma faixa de pH ou temperatura em comum. Consulte os alertas de compatibilidade no diagnóstico." (400). **Atenção:** o app trata todo erro 400 como "sem espécies", então nesse caso ele também mostra "Sem espécies no aquário".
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
**Pré-condição:** O usuário deve ter um aquário selecionado.
**Situação:** Implementado. Dashboard (`EquipamentosCard.tsx`, `EquipamentoForm.tsx`) + `/equipamento`. Editar equipamento existe só no backend (`PUT`).

**Fluxo principal:**
1. No card "Equipamentos" do Dashboard, o usuário toca em "Adicionar".
2. O usuário escolhe o tipo (Filtro, Termostato ou Iluminação), informa nome, marca e modelo (opcionais) e o valor principal do tipo: vazão em L/h, potência em W ou luminosidade em lúmens.
3. Enquanto o usuário preenche, o app mostra a faixa recomendada para a litragem. Exemplo para 100 L: "Recomendado: 300 a 500 L/h".
4. O usuário toca em "Adicionar equipamento".
5. O sistema compara o valor com a litragem do aquário (RN09):
   - Filtro: vazão de 3 a 5 vezes o volume por hora.
   - Termostato: pelo menos 1 W por litro.
   - Iluminação: de 30 a 60 lúmens por litro.
6. O sistema salva o equipamento. O app mostra "✓ Bem dimensionado" ou "⚠ Fora da faixa" e recarrega o diagnóstico (a iluminação conta na análise das plantas, RN18).

**Fluxos alternativos e exceções:**
- Nome vazio: o app mostra "Informe o nome do equipamento.".
- Valor principal vazio ou menor ou igual a zero: o app pede o valor (por exemplo, "Informe a vazão (L/h).").
- Algum equipamento fora da faixa: o app mostra uma nota com as referências (3 a 5× o volume, cerca de 1 W/L, 30 a 60 lm/L).
- Excluir: o usuário toca na lixeira do equipamento.
- *(Pela API, sem o app)* Equipamento sem o valor do seu tipo: a verificação falha com erro interno (500). Pelo app isso não acontece, porque o formulário exige o valor.
- Aquário ou equipamento de outro usuário: acesso negado (403).

---

## UC-23 - Gerenciar Lembrete (RF17)

**Ator:** Aquarista
**Pré-condição:** O usuário deve ter um aquário selecionado.
**Situação:** Parcial. Implementado no app: criar, concluir, reabrir e excluir (aba Lembretes + `/lembrete`). Editar o título ou a data existe só no backend (`PUT`).

**Fluxo principal:**
1. Na aba Lembretes, o usuário toca em "Novo".
2. O usuário escreve o título (até 100 caracteres) ou toca em uma sugestão pronta ("Trocar parte da água", "Testar parâmetros", "Limpar o filtro", "Fertilizar as plantas") e escolhe a data e a hora.
3. O usuário toca em "Salvar".
4. Se as notificações estiverem desligadas, o app pede a permissão.
5. O sistema salva o lembrete do aquário selecionado como não concluído e não notificado.
6. O app mostra os lembretes do aquário em "Próximos" (do mais próximo para o mais distante) e "Concluídos". Lembrete vencido aparece como "Atrasado".
7. O usuário pode tocar no círculo ao lado do lembrete para marcar como concluído (ou voltar para pendente) e pode excluir com confirmação ("Excluir este lembrete?").

**Fluxos alternativos e exceções:**
- Título vazio: o app mostra "Informe o que precisa ser feito.".
- Data no passado: o app mostra "Escolha um horário no futuro.".
- *(Pela API, sem o app)* Sem título ou sem data: o banco não aceita o lembrete. O backend não tem validação com mensagem amigável para esse caso.
- Aquário ou lembrete de outro usuário: acesso negado (403).

---

## UC-24 - Notificar Lembrete (RF18)

**Ator:** Sistema (app)
**Pré-condição:**
- O usuário deve ter pelo menos um lembrete pendente com data no futuro.
- O usuário deve ter permitido as notificações no celular.
**Situação:** Implementado com **notificações locais** no app (`utils/notificacoes.ts`, com `expo-notifications`). O backend também tem um envio por push, mas o app não usa esse caminho (veja o fluxo alternativo).

**Fluxo principal:**
1. Ao abrir o app e sempre que a lista de lembretes muda, o app busca todos os lembretes do usuário (`GET /lembrete/meus`).
2. O app apaga as notificações agendadas no celular e agenda de novo uma para cada lembrete pendente com data no futuro (até 60, por limite do iOS).
3. Na hora do lembrete, o celular mostra a notificação com o título e o texto "Lembrete do aquário <nome>", mesmo com o app aberto.

**Fluxos alternativos e exceções:**
- Notificações desligadas: a aba Lembretes mostra um aviso. Ao tocar nele, o app pede a permissão.
- Versão web: o app avisa "As notificações funcionam apenas no app do celular." e não agenda nada.
- Lembrete concluído ou com data no passado: não é agendado.
- O usuário sai da conta: o app cancela todas as notificações agendadas.
- *(Push pelo backend, não usado pelo app)* A cada 60 segundos, o backend procura lembretes vencidos, não concluídos e não notificados, envia um push pela API do Expo para os celulares cadastrados em `/dispositivo` e marca o lembrete como notificado (RN13). Como o app não cadastra o celular em `/dispositivo`, nenhum push é enviado, mas os lembretes vencidos são marcados como notificados mesmo assim.

---

## UC-25 - Gerar Gráficos (RF14)

**Ator:** Aquarista
**Pré-condição:** O aquário deve ter registros de parâmetros.
**Situação:** Implementado. Aba Parâmetros (`GraficoParametros.tsx`, com `react-native-svg`). Não tem endpoint próprio: usa os dados de `GET /registro/aquario/{id}`.

**Fluxo principal:**
1. O usuário abre a aba Parâmetros com um aquário selecionado.
2. O usuário escolhe o parâmetro nos botões: pH, Temp, Amônia, NO₂ ou NO₃.
3. O app desenha um gráfico de linha com um ponto para cada registro, do mais antigo para o mais novo, com as datas do primeiro e do último registro.
4. O app mostra embaixo o último valor medido.

**Fluxos alternativos e exceções:**
- Menos de 2 registros com aquele parâmetro: o app mostra "Faça pelo menos 2 registros com <parâmetro> para ver a evolução.".
- Registros sem o parâmetro (por exemplo, sem nitrito): esses registros ficam fora do gráfico daquele parâmetro.
