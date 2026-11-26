# Interface - AquaCare

> **De onde vêm estes dados:** o app **ainda não tem um arquivo de tema ou de constantes** (como `theme.ts` ou `colors.ts`). As cores abaixo foram tiradas dos `StyleSheet` das telas e dos componentes em `frontend/src/`, onde estão escritas direto no código. Criar um arquivo de tema central é uma **pendência**.

## Paleta de cores

| Cor | Hex | Onde é usada no código |
|---|---|---|
| Ciano escuro (cor principal) | `#0891b2` | Fundo dos botões principais (Entrar, Adicionar, Salvar), aba ativa, ✓ do aquário selecionado, indicador de carregamento |
| Ciano | `#06b6d4` | Borda do card selecionado e da opção selecionada |
| Ciano bem claro | `#ecfeff` | Fundo do card selecionado e da opção selecionada |
| Ciano claro | `#cffafe` | Etiqueta "DOCE" e botão Sair |
| Ciano petróleo | `#0e7490` | Texto da etiqueta "DOCE" |
| Azul claro | `#dbeafe` | Etiqueta "MARINHO" |
| Azul | `#1d4ed8` | Texto da etiqueta "MARINHO" |
| Branco | `#ffffff` | Fundo dos campos, dos cards e das opções; texto dos botões principais |
| Quase preto | `#111827` | Títulos e nome do aquário |
| Cinza médio | `#6b7280` | Textos secundários (litragem, avisos, opção não selecionada) |
| Cinza claro | `#9ca3af` | Aba inativa |
| Cinza de borda | `#e5e7eb` | Borda dos campos e das opções |
| Cinza muito claro | `#f3f4f6` | Borda do card não selecionado |
| Vermelho | `#dc2626` | Mensagens de erro |

## Tipografia

**Pendente.** O app não carrega nenhuma fonte personalizada. O pacote `expo-font` está instalado, mas não é usado, então os textos aparecem com a **fonte padrão do sistema** (a do Android ou do iOS).

Tamanhos e pesos que aparecem no código:

| Uso | Tamanho | Peso |
|---|---|---|
| Título da tela de login ("Aquacare") | 24 | negrito |
| Nome do aquário no card | 16 | negrito |
| Texto dos botões principais | padrão | negrito |
| Texto das opções (Doce / Marinho) | padrão | 600 (seminegrito) |
| Etiqueta do tipo de água | 11 | normal |

## Diretrizes gerais de UI

Estas regras são as que o código já segue:

- **Navegação por abas** na parte de baixo da tela: Dashboard, Parâmetros, Espécies, Lembretes e Perfil. A aba ativa fica em `#0891b2` e a inativa em `#9ca3af`.
- **Cantos arredondados:** 12 nos campos, botões e opções; 16 nos cards; formato de pílula nas etiquetas.
- **Espaçamento:** 20 de margem interna nas telas e 12 entre os elementos.
- **Botão principal:** fundo ciano escuro, texto branco em negrito, largura total.
- **Seleção:** o item selecionado ganha borda ciano (`#06b6d4`), fundo ciano bem claro (`#ecfeff`) e, no card do aquário, um ✓.
- **Tipo de água com cor própria:** etiqueta ciano para DOCE e azul para MARINHO.
- **Feedback:** mensagem de erro em vermelho e centralizada; indicador de carregamento com texto ("Carregando aquários..."); mensagem amigável quando a lista está vazia ("Você ainda não tem aquários. Cadastre o primeiro!").
- **Campos numéricos:** abrem o teclado numérico, e o formulário de registro aceita vírgula como separador decimal. Os campos opcionais têm "— opcional" no texto de exemplo.
- **Teclado:** some ao salvar e ao rolar a tela, para não cobrir o conteúdo.
- **Textos em português** e em linguagem simples.

## Pendências

- Criar um arquivo de tema (cores, tamanhos de fonte e espaçamentos) e trocar os valores escritos direto nos `StyleSheet`.
- Definir a fonte do app ou registrar que a decisão é usar a fonte do sistema.
- Definir as cores para os estados do diagnóstico (SAUDAVEL, ATENCAO, CRITICO) e para a severidade dos alertas, que ainda não aparecem no app.
