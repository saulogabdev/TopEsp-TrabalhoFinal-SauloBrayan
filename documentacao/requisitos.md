# Requisitos do Sistema - AquaCare

## Como ler o status

O status foi conferido no código do app (branch `frontend`, pasta `frontend/src/`) e do backend ([aquacare-backend](https://github.com/Brayan-Alves/aquacare-backend)).

| Status | Significado |
|---|---|
| Implementado | Existe a tela no app **e** o endpoint no backend, e os dois funcionam juntos. |
| Parcial | Só uma das partes existe (normalmente só o backend), ou a tela ainda está incompleta. |
| Não implementado | Não existe nem a tela nem o endpoint. Fica como planejado. |

## Requisitos Funcionais

| ID | Nome do Requisito | Descrição | Prioridade | Status | Situação no código |
|---|---|---|---|---|---|
| RF01 | Autenticar Usuário | O sistema deve permitir que o usuário se cadastre e faça login com e-mail e senha. | Alta | Parcial | Backend: `POST /usuarios/cadastrar` e `POST /usuarios/login`. App: tem a tela de login (`login.tsx`), mas **não tem tela de cadastro**. |
| RF02 | Recuperar Senha | O sistema deve permitir que o usuário redefina a senha caso a tenha perdido. | Média | Parcial | Backend: `POST /usuarios/recuperar-senha` envia um código por e-mail, válido por 30 minutos, e `POST /usuarios/redefinir-senha` troca a senha. App: sem tela. |
| RF03 | Gerenciar Conta | O sistema deve permitir que o usuário altere seus dados e exclua a conta. | Média | Parcial | Backend: `GET /usuarios/me`, `PUT /usuarios/{id}` e `DELETE /usuarios/{id}`. App: a tela Perfil só tem o botão Sair. |
| RF04 | Gerenciar Aquário | O sistema deve permitir que o usuário cadastre, edite e exclua aquários. | Alta | Parcial | Backend: CRUD completo em `/aquarios`. App: lista os aquários vindos da API (`GET /aquarios/meus`), mas o botão Adicionar **só guarda o aquário na memória do app**, sem enviar para a API. Não tem editar nem excluir. |
| RF05 | Gerenciar Animal no Aquário | O sistema deve permitir que o usuário associe animais a um aquário, altere a quantidade e remova. | Alta | Parcial | Backend: `/animal-aquario` (associar, listar, alterar quantidade, excluir). Associar um animal incompatível **não bloqueia** (ver RN05). App: sem tela. |
| RF06 | Gerenciar Planta no Aquário | O sistema deve permitir que o usuário associe plantas a um aquário, altere a quantidade e remova. | Alta | Parcial | Backend: `/planta-aquario`. Associar uma planta incompatível **é bloqueado** com erro 400 (ver RN06). App: sem tela. |
| RF07 | Consultar Enciclopédia de Espécies | O sistema deve disponibilizar uma enciclopédia com as espécies cadastradas, com busca por nome, detalhes e filtros. | Média | Parcial | Backend: `/animal` (listar, por id, nome popular, nome científico, agressividade, região de nado) e `/planta` (listar, por id, nome popular, nome científico, dificuldade, iluminação). App: a aba Espécies é só um texto, sem conteúdo. |
| RF08 | Gerenciar Catálogo de Espécies | O sistema deve permitir que o administrador (papel ADMIN) cadastre, edite e exclua animais e plantas do catálogo. | Média | Parcial | Backend: `POST`, `PUT` e `DELETE` em `/animal` e `/planta`, liberados só para ADMIN. App: sem tela. |
| RF09 | Verificar Compatibilidade | O sistema deve analisar a compatibilidade entre as espécies do aquário. | Alta | Parcial | Backend: `CompatibilidadeService`. Animal × animal vira alerta no diagnóstico. Planta nova é validada e bloqueada. App: sem tela. |
| RF10 | Gerenciar Registro de Parâmetro | O sistema deve permitir que o usuário registre, edite e exclua medições da água de um aquário. | Alta | Parcial | Backend: CRUD em `/registro`. App: tem o formulário (`RegistroForm.tsx`) com pH, temperatura, amônia, nitrito e nitrato, mas **guarda só na memória do app**, sem enviar para a API. Não tem editar nem excluir. |
| RF11 | Visualizar Histórico de Registros | O sistema deve permitir que o usuário veja o histórico de medições de um aquário. | Média | Parcial | Backend: `GET /registro/aquario/{id}` devolve os registros com os alertas salvos de cada um. App: só mostra a quantidade de registros feitos na sessão. |
| RF12 | Analisar Registros | O sistema deve analisar os parâmetros registrados, comparar com as espécies do aquário e mostrar uma ação recomendada para cada parâmetro fora do tolerável. | Alta | Parcial | Backend: `AnaliseParametroService`. Ao cadastrar um registro, a API devolve a lista de alertas (parâmetro, mensagem, severidade e recomendação) e salva esses alertas no histórico. App: não mostra os alertas. |
| RF13 | Diagnosticar Aquário | O sistema deve classificar o estado do aquário em SAUDAVEL, ATENCAO ou CRITICO, com base na análise e na compatibilidade. | Alta | Parcial | Backend: `GET /aquarios/{id}/diagnostico`. App: sem tela. |
| RF14 | Gerar Gráficos | O sistema deve gerar gráficos com a variação de cada parâmetro ao longo dos dias. | Baixa | Não implementado | Planejado. Não há gráfico no app nem endpoint próprio. Os dados para o gráfico já podem vir de `GET /registro/aquario/{id}`. |
| RF15 | Recomendar Ações e Parâmetros | O sistema deve sugerir ações, espécies e parâmetros ideais para o aquário. | Média | Parcial | Backend: cada alerta traz uma recomendação; `GET /aquarios/{id}/parametros-ideais` (faixa de pH e temperatura) e `GET /aquarios/{id}/especies-recomendadas`. App: sem tela. |
| RF16 | Dimensionar Equipamento | O sistema deve verificar se os equipamentos do aquário (filtro, termostato e iluminação) têm o tamanho certo para a litragem. | Baixa | Parcial | Backend: `/equipamento` (CRUD). Cada equipamento volta com o campo `dimensionadoCorretamente` (ver RN09). O backend **verifica** o equipamento cadastrado, mas não calcula sozinho um valor ideal para sugerir. App: sem tela. |
| RF17 | Gerenciar Lembrete | O sistema deve permitir que o usuário crie, edite, conclua e exclua lembretes. | Média | Parcial | Backend: CRUD em `/lembrete` (título, data e hora, concluído). App: a aba Lembretes é só um texto, sem conteúdo. |
| RF18 | Notificar Lembrete | O sistema deve enviar uma notificação push para o celular do usuário quando chegar a hora de um lembrete. | Média | Parcial | Backend: `LembreteSchedulerService` roda a cada 60 segundos e envia o push pela API do Expo (ver RN11). O token do celular é salvo em `/dispositivo`. App: ainda **não registra** o token de push, então a notificação não chega. |

## Requisitos Não Funcionais

| ID | Nome do Requisito | Descrição | Prioridade | Status |
|---|---|---|---|---|
| RNF01 | Plataforma do app | O app deve ser feito em React Native com TypeScript e Expo (navegação com Expo Router). | Alta | Implementado |
| RNF02 | Plataforma do backend | O backend deve ser uma API REST em Java 21 com Spring Boot 3.5, usando MySQL 8 (subido com Docker Compose). | Alta | Implementado |
| RNF03 | Autenticação com JWT | O acesso à API deve usar token JWT com validade de **7 dias**, enviado no header `Authorization: Bearer <token>`. Só cadastro, login, recuperar senha e redefinir senha funcionam sem token. Sem token válido, a API responde 401. | Alta | Implementado |
| RNF04 | Senha criptografada | A senha deve ser salva com hash **BCrypt**, nunca em texto puro. | Alta | Implementado |
| RNF05 | Papéis de usuário | O sistema deve ter os papéis **USER** e **ADMIN**. Só ADMIN pode criar, editar e excluir animais e plantas do catálogo e listar todos os aquários (`GET /aquarios/listar-todos`). | Alta | Implementado |
| RNF06 | Dono do recurso | Cada endpoint deve conferir se o aquário, registro, equipamento, lembrete, associação ou dispositivo pertence ao usuário logado. Se não pertencer, a API responde 403 (acesso negado). | Alta | Parcial (falta em `GET /equipamento/listar-todos`, que devolve os equipamentos de todos os usuários para qualquer usuário logado) |
| RNF07 | Token guardado com segurança | O app deve guardar o token com `expo-secure-store` no celular (no navegador, usa `localStorage`). | Alta | Implementado |
| RNF08 | Mensagens em português | As mensagens de erro e os alertas devem estar em português. Erro de regra de negócio responde 400 e recurso não encontrado responde 404, com a mensagem no corpo. | Média | Implementado |
| RNF09 | Documentação da API | A API deve ter documentação Swagger em `/swagger-ui.html`. | Baixa | Implementado |
| RNF10 | Notificação push | As notificações devem ser enviadas pela API de push do Expo, sem usar o Firebase diretamente. | Média | Parcial (backend pronto; app ainda não registra o token) |

## Regras de Negócio

Os valores abaixo foram tirados direto do código do backend.

| ID | Regra | Onde está no código |
|---|---|---|
| RN01 | **Tipo de água:** o aquário é `DOCE` ou `MARINHO`. Não existe opção "salgada" nem "salobra". | `enums/TipoAgua` |
| RN02 | **Parâmetros obrigatórios:** pH, temperatura e amônia. Os outros (nitrito, nitrato, gH, kH, CO2, salinidade, cálcio e magnésio) são opcionais. No aquário **marinho**, a salinidade também é obrigatória: sem ela, o registro é recusado (erro 400). | `entity/RegistroParametro`, `RegistroParametroService` |
| RN03 | **Amônia tóxica (NH3):** a parte tóxica é `NH3 = amônia total × 1 / (1 + 10^(pKa − pH))`. Na água doce, o pKa depende da temperatura: `pKa = 0,09018 + 2729,92 / T(K)`. Na marinha, depende da temperatura e da salinidade: `pKa = 10,0423 − 0,0315536 × T(°C) + 0,003071 × salinidade`. | `ToxicidadeService` |
| RN04 | **Limite seguro de amônia e nitrito por espécie:** se a espécie tem CL50 cadastrada, o limite é `CL50 × massa molar × 0,10` (NH3: 17,03; nitrito: 46,01). Se não tem, usa uma base (NH3: 0,05; nitrito: 0,5) ajustada pela sensibilidade: ALTA × 0,5, MEDIA × 1, BAIXA × 1,5. | `AnaliseParametroService` |
| RN05 | **Compatibilidade entre animais:** dois animais são incompatíveis se: as faixas de pH ou de temperatura não se cruzam; as faixas de gH ou de salinidade (quando as duas estão cadastradas) não se cruzam; estão na mesma região de nado e pelo menos um é AGRESSIVO; estão na mesma região de nado e os dois são TERRITORIAL; ou um tem **3 vezes ou mais** o tamanho médio do outro (risco de predação). Associar um animal incompatível **não bloqueia** o cadastro: a incompatibilidade aparece como alerta **ATENCAO** no diagnóstico. | `CompatibilidadeService.saoCompativeis`, `DiagnosticoService.verificarCompatibilidade` |
| RN06 | **Compatibilidade de plantas:** uma planta nova é incompatível se a faixa de pH ou de temperatura dela não se cruza com a de algum animal ou planta já presente no aquário. Nesse caso, o cadastro **é bloqueado** e a API responde 400. | `CompatibilidadeService.validarNovaPlanta`, `PlantaAquarioService` |
| RN07 | **Severidade dos alertas:** pH, temperatura e amônia fora do limite geram alerta **CRITICO**. Nitrito, cálcio, magnésio, grupo mínimo, compatibilidade, ciclagem e "aquário sem espécies" geram alerta **ATENCAO**. | `AnaliseParametroService`, `DiagnosticoService` |
| RN08 | **Estado do aquário:** sem alertas, o estado é **SAUDAVEL**. Com pelo menos um alerta CRITICO, é **CRITICO**. Nos outros casos, é **ATENCAO**. | `DiagnosticoService.classificar` |
| RN09 | **Dimensionamento:** o filtro deve ter vazão de **3 a 5 vezes** o volume do aquário por hora. O termostato deve ter **pelo menos 1 W por litro**. A iluminação deve ter de **30 a 60 lúmens por litro**. | `DimensionamentoService` |
| RN10 | **Cálcio e magnésio:** só são analisados em aquário **marinho**. Faixa de referência: cálcio de **380 a 450 ppm** e magnésio de **1250 a 1400 ppm**. | `AnaliseParametroService.analisarCalcioMagnesio` |
| RN11 | **Ciclagem:** um aquário não ciclado com menos de **30 dias** de montagem gera alerta de ciclagem, tanto ao associar um animal quanto no diagnóstico. | `AnimalAquarioController`, `DiagnosticoService` |
| RN12 | **Grupo mínimo:** se a espécie tem quantidade mínima de grupo cadastrada e o aquário tem menos indivíduos, gera alerta ATENCAO. | `DiagnosticoService.verificarGrupos` |
| RN13 | **Notificação de lembrete:** a cada **60 segundos**, o backend procura lembretes vencidos, não concluídos e ainda não notificados. Envia o push para todos os celulares do usuário pela API do Expo (`https://exp.host/--/api/v2/push/send`) e marca o lembrete como notificado. | `LembreteSchedulerService`, `NotificacaoPushService` |
| RN14 | **Mesma espécie duas vezes:** associar de novo um animal que já está no aquário soma a quantidade, em vez de criar outra linha. | `AnimalAquarioService.associar` |
| RN15 | **Parâmetros ideais:** a faixa ideal de pH e temperatura é a interseção das faixas de todos os animais do aquário. Sem animais, a API responde 400. | `RecomendacaoService.sugerirParametrosIdeais` |
| RN16 | **Espécies recomendadas:** o sistema sugere os animais do catálogo que passariam na validação de compatibilidade com os animais e plantas do aquário. | `RecomendacaoService.sugerirEspecies` |
