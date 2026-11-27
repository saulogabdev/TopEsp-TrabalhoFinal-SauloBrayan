# Interface - AquaCare

> **De onde vêm estes dados:** do arquivo de tema do app, `frontend/src/theme.ts`, e dos `StyleSheet` dos componentes em `frontend/src/` (branch `frontend`, versão de 26/11). Quase todas as telas importam as cores do `theme.ts`. As cores de estado (verde, amarelo e vermelho) e as cores do gráfico ainda estão escritas direto nos componentes.

## Paleta de cores

### Cores do tema (`cores` em `theme.ts`)

| Nome no código | Hex | Uso |
|---|---|---|
| `primaria` | `#0891b2` | Cor principal: aba ativa, ícones, links, indicador de carregamento, linha do pH no gráfico |
| `primariaEscura` | `#0e7490` | Textos e ícones de destaque sobre fundo claro |
| `primariaClara` | `#ecfeff` | Fundo claro atrás de ícones e destaques (lista de peixes, perfil) |
| `azul` | `#2563eb` | Ícones de apoio (botão editar, estatística de espécies) |
| `texto` | `#111827` | Títulos e textos principais |
| `textoSecundario` | `#6b7280` | Subtítulos e textos de apoio |
| `textoFraco` | `#9ca3af` | Aba inativa, texto de exemplo dos campos, ícones discretos |
| `borda` | `#e5e7eb` | Bordas dos campos e linhas da grade do gráfico |
| `bordaClara` | `#f3f4f6` | Bordas suaves e fundo dos botões não selecionados |
| `branco` | `#ffffff` | Fundo dos cards e texto sobre gradiente |
| `perigo` | `#dc2626` | Mensagens de erro, botão Sair, lixeiras |
| `perigoClaro` | `#fef2f2` | Fundo da janela de exclusão e dos botões de remover |

### Gradientes (`gradientes` em `theme.ts`)

| Nome | Cores | Uso |
|---|---|---|
| `fundo` | `#ecfeff` → `#dbeafe` | Fundo de todas as telas |
| `marca` | `#06b6d4` → `#2563eb` | Logo, avatar, botões principais e atalho "Registrar Parâmetros" |
| `acaoSecundaria` | `#3b82f6` → `#4f46e5` | Atalho "Ver Catálogo de Espécies" |

### Cores de estado (nos componentes)

Usadas no diagnóstico (`DiagnosticoCard`), nos alertas (`AlertaItem`) e no histórico (`RegistroCard`):

| Estado | Texto | Fundo | Onde aparece |
|---|---|---|---|
| Saudável / OK | `#15803d` | `#dcfce7` | Diagnóstico saudável, valor dentro do ideal, plantas |
| Atenção | `#b45309` | `#fef3c7` | Diagnóstico e alertas de atenção, aviso de ciclagem |
| Crítico | `#b91c1c` | `#fee2e2` | Diagnóstico e alertas críticos |
| Não medido | `#9ca3af` | `#f9fafb` | Valor que não foi informado no registro |

### Cores do gráfico (`GraficoParametros`)

pH `#0891b2`, temperatura `#ea580c`, amônia `#dc2626`, nitrito `#db2777` e nitrato `#7c3aed`.

## Tipografia

**Fonte: pendente.** O app não carrega nenhuma fonte personalizada. O pacote `expo-font` está instalado, mas não é usado, então os textos aparecem com a **fonte padrão do sistema** (a do Android ou do iOS). Os ícones são da biblioteca **Ionicons** (`@expo/vector-icons`).

Tamanhos e pesos que aparecem no código:

| Uso | Tamanho | Peso |
|---|---|---|
| Título da tela (`TituloTela`) | 26 | 800 (extranegrito) |
| Nome do app no cabeçalho ("AquaCare") | 20 | 800 |
| Título de card (`CabecalhoCard`) | 18 | negrito |
| Subtítulo da tela | 15 | normal |
| Texto dos botões principais | 15 | 600 (seminegrito) |
| Rótulo das abas | 11 | 600 |

## Diretrizes gerais de UI

Estas regras são as que o código segue:

- **Navegação por abas** na parte de baixo da tela, com ícone e nome: Dashboard, Parâmetros, Espécies, Lembretes e Perfil. O ícone fica cheio quando a aba está ativa e em contorno quando está inativa.
- **Cabeçalho fixo** em todas as abas, com o logo, o nome "AquaCare", o avatar com as iniciais do usuário e o botão de sair.
- **Fundo em gradiente** claro (ciano → azul) em todas as telas, com o conteúdo em **cards brancos** com sombra leve.
- **Cantos arredondados** (`raio` em `theme.ts`): 12 nos campos e botões, 16 nos cards e formato de pílula (999) nas etiquetas.
- **Espaçamento:** 20 de margem nas telas, 16 entre os cards e 12 dentro dos cards.
- **Botão principal** com o gradiente da marca e texto branco. Botão secundário com contorno.
- **Cores com significado:** verde para saudável, amarelo para atenção e vermelho para crítico. O mesmo padrão vale no diagnóstico, nos alertas e no histórico de registros.
- **Estados vazios** com ícone, título e uma dica do que fazer (por exemplo, "Nenhum registro ainda. Toque em + Novo para registrar a primeira medição.").
- **Confirmação** antes de ações que apagam dados (excluir aquário, registro ou lembrete). Como o `Alert` com botões não funciona na web, o app usa janelas próprias ou a confirmação dentro do cartão.
- **Feedback:** indicador de carregamento enquanto busca dados, mensagem de erro em vermelho e textos de botão que mudam durante a ação ("Salvando...", "Excluindo...").
- **Formulários:** teclado numérico nos campos de número, aceitam vírgula como separador decimal e marcam os campos obrigatórios com `*`. O teclado some ao salvar.
- **Textos em português** e em linguagem simples, com explicações curtas quando o assunto é técnico (por exemplo, a janela que explica a ciclagem).

## Pendências

- Definir a fonte do app ou registrar que a decisão é usar a fonte do sistema.
- Levar para o `theme.ts` as cores de estado (verde, amarelo e vermelho) e as cores do gráfico, que hoje estão escritas direto nos componentes.
