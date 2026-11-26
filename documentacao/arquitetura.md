# Arquitetura - AquaCare

O AquaCare tem duas partes que conversam por HTTP (API REST com JSON):

```
App (React Native + Expo)  --->  Backend (Spring Boot)  --->  MySQL
        celular                      API REST                 banco
```

- O **app** mostra as telas e guarda o token do usuário.
- O **backend** guarda os dados, aplica as regras de negócio (análise, compatibilidade, diagnóstico) e envia as notificações push.

---

## App (React Native + TypeScript + Expo)

O código do app fica na branch `frontend`, na pasta `frontend/`. Todo o código-fonte está em `frontend/src/`. Os imports usam o atalho `@/`, que aponta para `src/` (exemplo: `@/contexts/AuthContext`).

### Estrutura de pastas

```
frontend/
├── assets/images/        imagens e ícones do app
├── docs/                 anotações de progresso e especificação da API
└── src/
    ├── app/              telas (rotas do Expo Router)
    │   ├── _layout.tsx   layout raiz: providers e proteção de rotas
    │   ├── login.tsx
    │   └── (tabs)/       grupo das abas
    │       ├── _layout.tsx
    │       ├── index.tsx       (Dashboard)
    │       ├── parametros.tsx
    │       ├── especies.tsx
    │       ├── lembretes.tsx
    │       └── perfil.tsx
    ├── components/       peças visuais reutilizáveis
    ├── contexts/         estado global (React Context)
    ├── services/         comunicação com a API e com o armazenamento
    └── types/            tipos TypeScript dos dados
```

### Camadas e responsabilidades

| Camada | Pasta | Responsabilidade | Padrão de nome | Exemplos |
|---|---|---|---|---|
| Telas (rotas) | `src/app/` | Cada arquivo é uma tela. O Expo Router cria a rota a partir do nome do arquivo. A tela junta componentes e usa os contexts. | Nome da tela em minúsculas, sem acento: `nome.tsx`. `index.tsx` é a tela inicial do grupo. `_layout.tsx` define a navegação da pasta. Pastas entre parênteses, como `(tabs)`, agrupam telas sem mudar a URL. | `login.tsx`, `(tabs)/parametros.tsx`, `(tabs)/_layout.tsx` |
| Componentes | `src/components/` | Peças de interface reutilizáveis, como cards e formulários. Recebem dados e funções por props e não chamam a API. | PascalCase: Entidade + tipo do componente, `.tsx`. | `AquarioCard.tsx`, `AquarioForm.tsx`, `RegistroForm.tsx` |
| Contexts | `src/contexts/` | Guardam o estado compartilhado entre telas (token, aquários, aquário selecionado, registros). `AuthContext` e `AquarioContext` chamam os services. `RegistroContext` ainda guarda tudo só na memória. | PascalCase: Entidade + `Context.tsx`. Cada arquivo exporta um `EntidadeProvider` e um hook `useEntidadeContext`. | `AuthContext.tsx` (`AuthProvider`, `useAuthContext`), `AquarioContext.tsx`, `RegistroContext.tsx` |
| Services | `src/services/` | Fazem as chamadas HTTP para o backend com `fetch` (enviando o header `Authorization: Bearer <token>`) e guardam o token no aparelho. | camelCase: entidade + `Service.ts` para chamadas à API. Arquivos de apoio têm nome descritivo em camelCase. | `aquarioService.ts`, `usuarioService.ts`, `api.ts` (URL da API, lida de `EXPO_PUBLIC_API_URL`), `tokenStorage.ts` |
| Tipos | `src/types/` | Definem o formato dos dados que vêm da API e que vão para ela, espelhando as entidades do backend. | Entidade em minúsculas e no singular: `entidade.ts`. Os tipos são PascalCase (`Aquario`, `NovoAquario`). `index.ts` reexporta tudo. | `aquario.ts`, `registro.ts`, `especie.ts`, `index.ts` |

### Fluxo de uma ação no app

```
Tela (app/)  ->  Context (contexts/)  ->  Service (services/)  ->  API do backend
     ^                                                                  |
     +---------------------- estado atualizado <------------------------+
```

Exemplo: a aba Dashboard (`(tabs)/index.tsx`) lê os aquários do `AquarioContext`. O context chama `listarMeusAquarios` em `aquarioService.ts`, que faz `GET /aquarios/meus` com o token.

### Navegação e login

- O `_layout.tsx` raiz envolve o app com `AuthProvider`, `AquarioProvider` e `RegistroProvider`.
- Ele usa `Stack.Protected`: sem token, só a tela `login` fica acessível. Com token, só as abas `(tabs)`.
- O token é salvo com `expo-secure-store` no celular (no navegador, `localStorage`).

### Situação atual do app

- Chamam a API de verdade: login (`POST /usuarios/login`) e lista de aquários (`GET /aquarios/meus`).
- Ainda ficam só na memória: cadastrar aquário e salvar registro de parâmetros. A função `cadastrarAquario` já existe em `aquarioService.ts`, mas ainda não é chamada.
- As abas Espécies e Lembretes ainda não têm conteúdo. A aba Perfil só tem o botão Sair.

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
