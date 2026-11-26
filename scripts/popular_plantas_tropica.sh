#!/usr/bin/env bash
# Cadastra 9 plantas no catalogo do AquaCare.
# Dados de Type/Growth rate/Height/Light/CO2 vieram de fichas reais do Tropica
# (tropica.com), capturadas manualmente no navegador (o site bloqueia scraping
# automatizado). Temperatura e pH nao estao disponiveis no Tropica para essas
# fichas, entao usamos faixas padrao da literatura de aquarismo -- revise se
# quiser mais precisao antes da entrega final.
#
# Uso:
#   export ADMIN_EMAIL="seu_email_admin"
#   export ADMIN_SENHA="sua_senha"
#   bash popular_plantas_tropica.sh

set -e

BASE_URL="http://localhost:8080"
ADMIN_EMAIL="${ADMIN_EMAIL:?defina a variavel ADMIN_EMAIL}"
ADMIN_SENHA="${ADMIN_SENHA:?defina a variavel ADMIN_SENHA}"

TOKEN=$(curl -s -X POST "$BASE_URL/usuarios/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$ADMIN_EMAIL\",\"senha\":\"$ADMIN_SENHA\"}" | tr -d '"')

if [ -z "$TOKEN" ]; then
  echo "Falha no login -- confira ADMIN_EMAIL/ADMIN_SENHA e se a aplicacao esta rodando."
  exit 1
fi

cadastrar() {
  local nome="$1"
  local json="$2"
  local status
  status=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE_URL/planta/cadastrar" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $TOKEN" \
    -d "$json")
  echo "$status - $nome"
}

cadastrar "Anubia-nana" '{"nomePopular":"Anubia-nana","nomeCientifico":"Anubias barteri var. nana","descricao":"Crescimento lento, fixada em rocha ou raiz, tolera pouca luz.","dificuldade":"FACIL","iluminacao":"BAIXA","co2Necessario":false,"crescimento":"Lento","alturaCm":10,"tempMin":22,"tempMax":28,"phMin":6.0,"phMax":7.5}'

cadastrar "Samambaia-de-java" '{"nomePopular":"Samambaia-de-java","nomeCientifico":"Microsorum pteropus","descricao":"Fixada em rocha ou raiz, nao deve ser plantada no substrato.","dificuldade":"FACIL","iluminacao":"BAIXA","co2Necessario":false,"crescimento":"Lento","alturaCm":22,"tempMin":20,"tempMax":28,"phMin":6.0,"phMax":7.5}'

cadastrar "Musgo-de-java" '{"nomePopular":"Musgo-de-java","nomeCientifico":"Taxiphyllum barbieri","descricao":"Musgo rustico, cresce sobre qualquer superficie, esconderijo para alevinos.","dificuldade":"FACIL","iluminacao":"BAIXA","co2Necessario":false,"crescimento":"Medio","alturaCm":6,"tempMin":18,"tempMax":28,"phMin":6.0,"phMax":7.5}'

cadastrar "Cripto-verde" '{"nomePopular":"Cripto verde","nomeCientifico":"Cryptocoryne wendtii","descricao":"Cresce bem mesmo em agua dura, tolera sombra de plantas maiores.","dificuldade":"FACIL","iluminacao":"BAIXA","co2Necessario":false,"crescimento":"Medio","alturaCm":20,"tempMin":22,"tempMax":28,"phMin":6.0,"phMax":8.0}'

cadastrar "Valisneria-tigre" '{"nomePopular":"Valisneria tigre","nomeCientifico":"Vallisneria spiralis","descricao":"Folhas estreitas e listradas, forma mudas por estolhos facilmente.","dificuldade":"FACIL","iluminacao":"BAIXA","co2Necessario":false,"crescimento":"Rapido","alturaCm":25,"tempMin":18,"tempMax":28,"phMin":6.5,"phMax":8.0}'

cadastrar "Higrofila-difformis" '{"nomePopular":"Higrofila difformis","nomeCientifico":"Hygrophila difformis","descricao":"Crescimento rapido, boa para preencher meio e fundo do aquario.","dificuldade":"MEDIO","iluminacao":"MEDIA","co2Necessario":true,"crescimento":"Medio","alturaCm":15,"tempMin":22,"tempMax":28,"phMin":6.0,"phMax":7.5}'

cadastrar "Chapeu-de-couro-Reni" '{"nomePopular":"Chapeu-de-couro Reni","nomeCientifico":"Echinodorus sp. Reni","descricao":"Cultivar pequeno de folhas avermelhadas, exige boa luz para colorir.","dificuldade":"MEDIO","iluminacao":"BAIXA","co2Necessario":false,"crescimento":"Medio","alturaCm":22,"tempMin":22,"tempMax":28,"phMin":6.5,"phMax":7.5}'

cadastrar "Rotala-verde" '{"nomePopular":"Rotala verde","nomeCientifico":"Rotala rotundifolia","descricao":"Planta de haste, cresce rapido, boa para grupos em aquascaping.","dificuldade":"MEDIO","iluminacao":"MEDIA","co2Necessario":true,"crescimento":"Rapido","alturaCm":25,"tempMin":20,"tempMax":28,"phMin":6.0,"phMax":7.5}'

cadastrar "Elodea" '{"nomePopular":"Elodea","nomeCientifico":"Egeria densa","descricao":"Boa para iniciantes, ajuda a controlar algas absorvendo nutrientes.","dificuldade":"FACIL","iluminacao":"BAIXA","co2Necessario":false,"crescimento":"Rapido","alturaCm":25,"tempMin":15,"tempMax":25,"phMin":6.5,"phMax":7.5}'

echo "Concluido."
