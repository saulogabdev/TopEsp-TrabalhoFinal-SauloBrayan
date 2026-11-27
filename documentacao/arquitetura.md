# Arquitetura - AquaCare

O AquaCare tem duas partes que conversam por HTTP (API REST com JSON):

```
App (React Native + Expo)  --->  Backend (Spring Boot)  --->  MySQL
        celular                      API REST                 banco
```

- O **app** mostra as telas, guarda o token do usuário, desenha os gráficos e agenda as notificações dos lembretes no próprio celular.
- O **backend** guarda os dados e aplica as regras de negócio (análise, compatibilidade, diagnóstico, dimensionamento). Ele também tem um envio de push, que o app ainda não usa.

---

## App (React Native + TypeScript + Expo)

O código do app fica na branch `frontend`, na pasta `frontend/`. Todo o código-fonte está em `frontend/src/`. Os imports usam o atalho `@/`, que aponta para `src/` (exemplo: `@/contexts/AuthContext`).

### Estrutura de pastas

```
frontend/
├── assets/images/          imagens e ícones do app
├── docs/                   anotações, especificação da API e scripts SQL de exemplo
└── src/
    ├── app/                telas (rotas do Expo Router)
    │   ├── _layout.tsx     layout raiz: providers, proteção de rotas e notificações
    │   ├── login.tsx
    │   ├── cadastro.tsx
    │   ├── recuperar-senha.tsx
    │   └── (tabs)/         grupo das abas
    │       ├── _layout.tsx (abas com ícones e cabeçalho)
    │       ├── index.tsx   (Dashboard)
    │       ├── parametros.tsx
    │       ├── especies.tsx
    │       ├── lembretes.tsx
    │       └── perfil.tsx
    ├── components/         peças visuais reutilizáveis
    ├── contexts/           estado global (React Context)
    ├── hooks/              hooks próprios que carregam e alteram dados de uma tela
    ├── services/           comunicação com a API e com o armazenamento
    ├── types/              tipos TypeScript dos dados
    ├── utils/              funções de apoio (datas, formatação, ciclagem, notificações)
    └── theme.ts            cores, gradientes, cantos e sombra do app
```

### Camadas e responsabilidades

| Camada | Pasta | Responsabilidade | Padrão de nome | Exemplos |
|---|---|---|---|---|
| Telas (rotas) | `src/app/` | Cada arquivo é uma tela. O Expo Router cria a rota a partir do nome do arquivo. A tela junta componentes e usa os contexts e os hooks. | Nome da tela em minúsculas, sem acento, com hífen entre palavras: `nome.tsx`. `index.tsx` é a tela inicial do grupo. `_layout.tsx` define a navegação da pasta. Pastas entre parênteses, como `(tabs)`, agrupam telas sem mudar a URL. | `login.tsx`, `recuperar-senha.tsx`, `(tabs)/parametros.tsx`, `(tabs)/_layout.tsx` |
| Componentes | `src/components/` | Peças de interface reutilizáveis: cards, formulários, janelas (modais) e itens de lista. A maioria recebe dados e funções por props. Dois cards buscam os próprios dados na API: `EquipamentosCard` e `ParametrosIdeaisCard`. | PascalCase, `.tsx`: Entidade + tipo (`AquarioCard`, `EquipamentoForm`, `LembreteItem`) ou `Modal` + ação + entidade (`ModalExcluirAquario`). Exceção: `ui.tsx`, em minúsculas, reúne os componentes básicos (`Tela`, `Card`, `BotaoGradiente`, `EstadoVazio`, `MensagemErro` etc.). | `AquarioCard.tsx`, `RegistroForm.tsx`, `DiagnosticoCard.tsx`, `GraficoParametros.tsx`, `ModalEncerrarCiclagem.tsx`, `ui.tsx` |
| Contexts | `src/contexts/` | Guardam o estado compartilhado entre telas (token e usuário, aquários e aquário selecionado, catálogo de animais) e chamam os services. | PascalCase: Entidade + `Context.tsx`. Cada arquivo exporta um `EntidadeProvider` e um hook `useEntidadeContext`. | `AuthContext.tsx` (`AuthProvider`, `useAuthContext`), `AquarioContext.tsx`, `RegistroContext.tsx`, `EspecieContext.tsx` |
| Hooks | `src/hooks/` | Carregam e alteram os dados de um assunto (espécies do aquário, lembretes), recarregando quando a tela ganha foco. | camelCase: `use` + assunto, `.ts`. | `usePeixesDoAquario.ts`, `usePlantasDoAquario.ts`, `useLembretes.ts` |
| Services | `src/services/` | Fazem as chamadas HTTP para o backend com `fetch` (enviando o header `Authorization: Bearer <token>`), transformam erros em mensagens em português e guardam o token no aparelho. | camelCase: entidade + `Service.ts` para chamadas à API. Arquivos de apoio têm nome descritivo em camelCase. | `aquarioService.ts`, `registroService.ts`, `lembreteService.ts`, `api.ts` (URL da API, lida de `EXPO_PUBLIC_API_URL`, e tratamento de erros), `tokenStorage.ts` |
| Tipos | `src/types/` | Definem o formato dos dados que vêm da API e que vão para ela, espelhando os DTOs do backend. | Entidade em minúsculas e no singular: `entidade.ts`. Os tipos são PascalCase (`Aquario`, `NovoAquario`). `index.ts` reexporta tudo. | `aquario.ts`, `registro.ts`, `especie.ts`, `index.ts` |
| Utilitários | `src/utils/` | Funções sem tela: datas sem fuso, formatação, regra da ciclagem (30 dias) e agendamento das notificações locais. | camelCase pelo assunto, `.ts`. | `dataHora.ts`, `formatar.ts`, `ciclagem.ts`, `notificacoes.ts` |
| Tema | `src/theme.ts` | Cores, gradientes, raios dos cantos e sombra usados por todas as telas (ver [interface.md](interface.md)). | Arquivo único. | `cores`, `gradientes`, `raio`, `sombra` |

### Fluxo de uma ação no app

```
Tela (app/)  ->  Context (contexts/)  ->  Service (services/)  ->  API do backend
     ^                                                                  |
     +---------------------- estado atualizado <------------------------+
```

Exemplo: a aba Dashboard (`(tabs)/index.tsx`) lê os aquários do `AquarioContext`. O context chama `listarMeusAquarios` em `aquarioService.ts`, que faz `GET /aquarios/meus` com o token. Em algumas telas, um hook faz o papel do context (por exemplo, `useLembretes` na aba Lembretes).

### Navegação e login

- O `_layout.tsx` raiz envolve o app com `AuthProvider`, `AquarioProvider`, `RegistroProvider` e `EspecieProvider`.
- Ele usa `Stack.Protected`: sem token, só as telas `login`, `cadastro` e `recuperar-senha` ficam acessíveis. Com token, só as abas `(tabs)`.
- O token é salvo com `expo-secure-store` no celular (no navegador, `localStorage`).
- Se a API responder 401 ou 403, o app apaga o token e volta para o login com o aviso "Sua sessão expirou. Entre novamente.".

### Notificações dos lembretes

- O app usa **notificações locais** (`expo-notifications`), agendadas no próprio celular por `utils/notificacoes.ts`.
- Ao abrir as abas e sempre que os lembretes mudam, o app busca `GET /lembrete/meus`, apaga a agenda do celular e agenda de novo os lembretes pendentes no futuro (até 60).
- Ao sair da conta, o app cancela tudo. Na versão web, não há notificações.

### Situação atual do app

- As cinco abas e as três telas de entrada usam a API de verdade.
- Ainda não existem no app: alterar ou excluir a conta, alterar a quantidade de uma espécie, filtros do catálogo, telas de administração do catálogo, espécies recomendadas, editar equipamento e editar o título ou a data de um lembrete. Essas funções existem só no backend (ver [requisitos.md](requisitos.md)).

---

## Backend (Spring Boot)

Repositório: [aquacare-backend](https://github.com/Brayan-Alves/aquacare-backend) (o mesmo código está na branch `backend` deste repositório). Feito em Java 21, Spring Boot 3.5 e MySQL 8. Pacote base: `br.edu.ifpr.aquacare`.

### Camadas

| Camada | Pasta | Responsabilidade | Padrão de nome |
|---|---|---|---|
| Controller | `controller/` | Recebe as requisições HTTP, confere se o recurso é do usuário logado e devolve a resposta. Os DTOs ficam dentro do próprio controller, como `record`: `DadosRequest` (entrada) e `EntidadeResponse` (saída). | Entidade + `Controller` |
| Service | `service/` | Regras de negócio: análise de parâmetros, toxicidade, compatibilidade, diagnóstico, recomendação, dimensionamento e notificações. | Entidade ou assunto + `Service` |
| Repository | `repository/` | Acesso ao banco com Spring Data JPA (`findByAquarioId` etc.). | Entidade + `Repository` |
| Entity | `entity/` | Classes mapeadas para as tabelas do banco (JPA + Lombok). | Nome da entidade, sem sufixo |

Pastas de apoio: `enums/` (TipoAgua, Severidade, EstadoAquario, Role etc.), `config/` (`SecurityConfig`), `security/` (`JwtAuthFilter`, `TokenService`) e `exception/` (`GlobalExceptionHandler`, que transforma erros em 400, 404 e 409, sem mostrar o stack trace).

### Padrão Entidade + sufixo

Cada entidade tem uma classe com o mesmo nome em cada camada:

| Entity | Repository | Service | Controller |
|---|---|---|---|
| `Aquario` | `AquarioRepository` | `AquarioService` | `AquarioController` |
| `RegistroParametro` | `RegistroParametroRepository` | `RegistroParametroService` | `RegistroParametroController` |
| `Lembrete` | `LembreteRepository` | `LembreteService` | `LembreteController` |

Os services de regra de negócio que não são de uma entidade levam o nome do assunto: `AnaliseParametroService`, `ToxicidadeService`, `CompatibilidadeService`, `DiagnosticoService`, `RecomendacaoService`, `DimensionamentoService`, `LembreteSchedulerService` e `NotificacaoPushService`.

### Segurança

- Login gera um **JWT válido por 7 dias**. O app envia o token no header `Authorization: Bearer <token>`.
- O `JwtAuthFilter` lê o token em cada requisição e identifica o usuário.
- Senhas são salvas com **BCrypt**.
- Papéis **USER** e **ADMIN**. Só ADMIN pode criar, editar e excluir animais e plantas do catálogo.
- Cada endpoint confere se o recurso pertence ao usuário logado. Se não pertencer, responde **403**. A exceção é `GET /equipamento/listar-todos`, que ainda não tem essa checagem nem é restrito ao ADMIN.

### Notificações

- O `LembreteSchedulerService` roda a cada **60 segundos** e procura lembretes vencidos.
- O `NotificacaoPushService` envia o push pela **API do Expo** (`https://exp.host/--/api/v2/push/send`), usando o token do celular salvo em `DispositivoNotificacao`. O backend não usa o Firebase diretamente.
- Hoje o app não cadastra o celular em `/dispositivo`, então esse push não chega a ninguém. Os avisos que o usuário recebe são as notificações locais do app (ver acima).
