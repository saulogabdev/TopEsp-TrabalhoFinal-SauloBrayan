"""
Popula o catálogo de animais do AquaCare com dados raspados do FishBase.

O que este script faz:
  1. Para cada nome científico da lista SPECIES_LIST, baixa a página de resumo
     da espécie no FishBase (https://www.fishbase.se/summary/<Genero>-<especie>.html)
     e extrai, via BeautifulSoup + regex sobre o texto da página, os dados que
     o FishBase realmente fornece: nome popular, faixa de temperatura, faixa de
     pH, faixa de dH, tamanho máximo e nível trófico (usado para estimar o
     hábito alimentar).
  2. Como o FishBase é uma base científica de ictiologia, ele NÃO cobre
     comportamento de aquarismo. Por isso o script também busca cada espécie no
     Seriously Fish (site de referência da comunidade de aquarismo) para tentar
     extrair agressividade, padrão territorial e tamanho mínimo de grupo. Quando
     nem o FishBase nem o Seriously Fish têm o dado (ex: região de nado sem
     classificação clara, LC50 de amônia/nitrito — toxicologia raramente
     publicada por espécie), o script usa valores padrão neutros (constantes no
     topo do arquivo), e a espécie deve ser revisada manualmente depois
     (ex: PUT /animal/{id}).
  3. Autentica como ADMIN na própria API do AquaCare (POST /usuarios/login) e
     cadastra cada espécie raspada via POST /animal/cadastrar.

Como rodar:
  pip install requests beautifulsoup4
  python3 popular_catalogo_fishbase.py

Pré-requisitos:
  - A aplicação Spring Boot precisa estar rodando em http://localhost:8080
    (./mvnw spring-boot:run).
  - É preciso ter uma conta com role=ADMIN já cadastrada no banco (a criação
    de ADMIN não existe via API, só role=USER — promova manualmente no banco
    se precisar: UPDATE usuario SET role='ADMIN' WHERE email='...';).
  - Configure as variáveis de ambiente ADMIN_EMAIL e ADMIN_SENHA antes de
    rodar (não deixe credenciais reais escritas neste arquivo):
        export ADMIN_EMAIL="seu_email_admin@exemplo.com"
        export ADMIN_SENHA="sua_senha"
"""

import os
import re
import time

import requests
from bs4 import BeautifulSoup

BASE_URL = "http://localhost:8080"
FISHBASE_URL = "https://www.fishbase.se/summary/{slug}.html"
SERIOUSLYFISH_URL = "https://www.seriouslyfish.com/species/{slug}/"
PAUSA_ENTRE_REQUISICOES_SEGUNDOS = 1.5  # educado com o servidor do FishBase
USER_AGENT = "AquaCareTCC/1.0 (uso academico - script de populacao de catalogo)"

# Lista de espécies a buscar. Adicione/remova nomes científicos à vontade.
SPECIES_LIST = [
    "Paracheirodon innesi",
    "Betta splendens",
    "Poecilia reticulata",
    "Corydoras aeneus",
    "Pterophyllum scalare",
    "Carassius auratus",
    "Trichopodus trichopterus",
    "Xiphophorus hellerii",
]

# Valores padrão para campos que o FishBase não fornece (exigem revisão manual).
AGRESSIVIDADE_PADRAO = "PACIFICO"
PADRAO_TERRITORIAL_PADRAO = "NAO_TERRITORIAL"
REGIAO_NADO_PADRAO = "MEIO"
SENSIBILIDADE_PADRAO = "MEDIA"


def montar_slug(nome_cientifico: str) -> str:
    """'Paracheirodon innesi' -> 'Paracheirodon-innesi' (padrão de URL do FishBase)."""
    return nome_cientifico.strip().replace(" ", "-")


def extrair_nome_popular(soup: BeautifulSoup, nome_cientifico: str) -> str:
    """O <title> da página segue o padrão 'Nome científico, Nome popular : ...'."""
    if soup.title and soup.title.string:
        titulo = soup.title.get_text(strip=True)
        m = re.match(r"^(.*?),\s*(.*?)\s*:", titulo)
        if m:
            return m.group(2).strip()
    return nome_cientifico  # fallback: usa o próprio nome científico


def extrair_faixa(texto: str, rotulo: str) -> tuple[float, float] | None:
    """Procura padrões como 'pH range: 5.0 - 7.0' ou 'dH range: 1 - 2'."""
    padrao = rf"{re.escape(rotulo)}\s*:\s*([\d.]+)\s*-\s*([\d.]+)"
    m = re.search(padrao, texto)
    if m:
        return float(m.group(1)), float(m.group(2))
    return None


def extrair_temperatura(texto: str) -> tuple[float, float] | None:
    m = re.search(r"(\d+(?:\.\d+)?)\s*°?C\s*-\s*(\d+(?:\.\d+)?)\s*°?C", texto)
    if m:
        return float(m.group(1)), float(m.group(2))
    return None


def extrair_tamanho_maximo_cm(texto: str) -> float | None:
    m = re.search(r"Max length\s*:?\s*([\d.]+)\s*cm", texto, re.IGNORECASE)
    if m:
        return float(m.group(1))
    return None


def extrair_nivel_trofico(texto: str) -> float | None:
    m = re.search(r"Trophic level\D{0,20}?([\d.]+)\s*±", texto)
    if m:
        return float(m.group(1))
    return None


def extrair_linha_ambiente(texto: str) -> str:
    """Localiza a linha de ambiente do FishBase, ex: 'Freshwater; pelagic; pH range: 5'.
    Ela não fica no começo do texto (antes vêm os menus do site), por isso é
    procurada pelo padrão 'Freshwater;' / 'Marine;' / 'Brackish;' em qualquer posição."""
    m = re.search(r"\b(Freshwater|Marine|Brackish)\s*;[^.]*", texto)
    return m.group(0) if m else ""


def extrair_regiao_nado(texto: str) -> str:
    """O FishBase classifica a posição na coluna d'água logo após o tipo de água,
    ex: 'Freshwater; pelagic; ...' ou 'Freshwater; demersal; ...'. Pelo glossário do
    FishBase, só 'demersal' (e 'bathydemersal') significa viver no fundo;
    'benthopelagic' é misto (fundo, meio e superfície), 'pelagic' é coluna d'água e
    'reef-associated' não indica altura. Não há termo para 'topo', então tudo que
    não é demersal fica como MEIO.
    """
    linha = extrair_linha_ambiente(texto).lower()
    if "demersal" in linha:
        return "FUNDO"
    return REGIAO_NADO_PADRAO


def extrair_quantidade_minima_grupo(texto: str) -> int | None:
    m = re.search(r"groups? of (\d+)", texto, re.IGNORECASE)
    if m:
        return int(m.group(1))
    return None


def habito_alimentar_por_nivel_trofico(nivel: float | None) -> str:
    if nivel is None:
        return "Onivoro"
    if nivel < 2.5:
        return "Herbivoro"
    if nivel < 3.5:
        return "Onivoro"
    return "Carnivoro"


def eh_marinho_ou_salobro(texto: str) -> bool:
    """Considera de água salgada só quando o ambiente PRINCIPAL é marinho ou salobro.
    Espécies 'Freshwater; brackish; ...' (de água doce que toleram salobra) continuam
    sendo de água doce."""
    linha = extrair_linha_ambiente(texto)
    return linha.startswith("Marine") or linha.startswith("Brackish")


def buscar_especie(nome_cientifico: str) -> dict | None:
    """Baixa e faz o parsing da página do FishBase para uma espécie."""
    url = FISHBASE_URL.format(slug=montar_slug(nome_cientifico))
    try:
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=15)
    except requests.RequestException as e:
        print(f"  [ERRO] Falha de rede ao buscar {nome_cientifico}: {e}")
        return None

    if resp.status_code != 200:
        print(f"  [AVISO] {nome_cientifico}: HTTP {resp.status_code} em {url} — pulando.")
        return None

    soup = BeautifulSoup(resp.text, "html.parser")
    texto = soup.get_text(" ", strip=True)

    ph = extrair_faixa(texto, "pH range")
    gh = extrair_faixa(texto, "dH range")
    temp = extrair_temperatura(texto)
    tamanho = extrair_tamanho_maximo_cm(texto)
    nivel_trofico = extrair_nivel_trofico(texto)

    # Campos obrigatórios no cadastro (floats primitivos no backend) — sem eles,
    # não dá pra cadastrar essa espécie com segurança.
    if ph is None or temp is None or tamanho is None:
        print(f"  [AVISO] {nome_cientifico}: dados obrigatórios não encontrados na página "
              f"(pH={ph}, temp={temp}, tamanho={tamanho}) — pulando.")
        return None

    nome_popular = extrair_nome_popular(soup, nome_cientifico)
    quantidade_minima_grupo = extrair_quantidade_minima_grupo(texto)
    salino = eh_marinho_ou_salobro(texto)

    dados = {
        "nomePopular": nome_popular,
        "nomeCientifico": nome_cientifico,
        "descricao": f"Dados coletados automaticamente do FishBase ({url}). Revisar e completar manualmente.",
        "tempMin": temp[0],
        "tempMax": temp[1],
        "phMin": ph[0],
        "phMax": ph[1],
        "ghMin": gh[0] if gh else None,
        "ghMax": gh[1] if gh else None,
        "salinidadeMin": 0.0 if salino else None,
        "salinidadeMax": 35.0 if salino else None,
        "agressividade": AGRESSIVIDADE_PADRAO,
        "padraoTerritorial": PADRAO_TERRITORIAL_PADRAO,
        "tamanhoMedio": tamanho,
        "regiaoNado": extrair_regiao_nado(texto),
        "habitoAlimentar": habito_alimentar_por_nivel_trofico(nivel_trofico),
        "lc50Amonia": None,
        "lc50Nitrito": None,
        "sensibilidadeAmonia": SENSIBILIDADE_PADRAO,
        "sensibilidadeNitrito": SENSIBILIDADE_PADRAO,
        "sensibilidadeNitrato": SENSIBILIDADE_PADRAO,
        "quantidadeMinimaGrupo": quantidade_minima_grupo,
    }

    # Enriquece com dados de comportamento/aquarismo do Seriously Fish, que o
    # FishBase não cobre. Se a espécie não existir lá ou a busca falhar, os
    # valores padrão/do FishBase definidos acima continuam valendo.
    time.sleep(PAUSA_ENTRE_REQUISICOES_SEGUNDOS)
    dados_sf = buscar_seriouslyfish(nome_cientifico)
    if dados_sf:
        dados["padraoTerritorial"] = dados_sf.get("padraoTerritorial", dados["padraoTerritorial"])
        if "agressividade" in dados_sf:
            dados["agressividade"] = dados_sf["agressividade"]
        if dados_sf.get("quantidadeMinimaGrupo"):
            dados["quantidadeMinimaGrupo"] = dados_sf["quantidadeMinimaGrupo"]

    print(f"  [OK] {nome_cientifico} -> {nome_popular} "
          f"(pH {ph[0]}-{ph[1]}, {temp[0]}-{temp[1]} °C, {tamanho} cm, "
          f"agressividade={dados['agressividade']}, grupo={dados['quantidadeMinimaGrupo']})")
    return dados


def montar_slug_seriouslyfish(nome_cientifico: str) -> str:
    """'Paracheirodon innesi' -> 'paracheirodon-innesi' (minúsculo, padrão do Seriously Fish)."""
    return nome_cientifico.strip().lower().replace(" ", "-")


def extrair_agressividade(texto: str) -> str | None:
    """Lê o valor do campo 'Temperament' da ficha do Seriously Fish, que vem logo
    antes do campo 'Social' (ex: 'Temperament peaceful Social ...' ou, no Betta,
    'Temperament needs a tank of its own Social ...'). Valor não reconhecido gera
    aviso de revisão em vez de assumir silenciosamente que a espécie é pacífica."""
    m = re.search(r"Temperament\s+(.{1,60}?)\s+Social\b", texto)
    if not m:
        return None
    valor = m.group(1).lower()
    if "semi-aggressive" in valor or "semi aggressive" in valor:
        return "SEMI_AGRESSIVO"
    if any(t in valor for t in ("aggressive", "territorial", "predatory", "tank of its own")):
        return "AGRESSIVO"
    if "peaceful" in valor:
        return "PACIFICO"
    return None


def extrair_padrao_territorial(texto: str) -> str:
    if re.search(r"\bterritorial\b", texto, re.IGNORECASE):
        return "TERRITORIAL"
    return PADRAO_TERRITORIAL_PADRAO


def extrair_quantidade_minima_grupo_sf(texto: str) -> int | None:
    """Ex: 'group of at least 8-10 specimens' ou 'shoal of at least 6'."""
    m = re.search(r"(?:group|shoal) of (?:at least )?(\d+)", texto, re.IGNORECASE)
    if m:
        return int(m.group(1))
    return None


def buscar_seriouslyfish(nome_cientifico: str) -> dict:
    """Busca dados de comportamento/aquarismo no Seriously Fish, que o FishBase
    não cobre. Devolve um dict (possivelmente vazio) com as chaves que
    conseguiu extrair — quem chama decide como combinar com os padrões."""
    url = SERIOUSLYFISH_URL.format(slug=montar_slug_seriouslyfish(nome_cientifico))
    try:
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=15)
    except requests.RequestException as e:
        print(f"  [AVISO] Seriously Fish: falha de rede para {nome_cientifico}: {e}")
        return {}

    if resp.status_code != 200:
        print(f"  [AVISO] Seriously Fish: {nome_cientifico} não encontrado (HTTP {resp.status_code}).")
        return {}

    soup = BeautifulSoup(resp.text, "html.parser")
    texto = soup.get_text(" ", strip=True)

    resultado = {"padraoTerritorial": extrair_padrao_territorial(texto)}
    agressividade = extrair_agressividade(texto)
    if agressividade:
        resultado["agressividade"] = agressividade
    else:
        print(f"  [REVISAR] {nome_cientifico}: temperamento ausente ou não reconhecido no Seriously Fish, "
              f"usando o padrão {AGRESSIVIDADE_PADRAO}.")
    grupo = extrair_quantidade_minima_grupo_sf(texto)
    if grupo:
        resultado["quantidadeMinimaGrupo"] = grupo
    return resultado


def login(sessao: requests.Session, email: str, senha: str) -> str:
    resp = sessao.post(f"{BASE_URL}/usuarios/login", json={"email": email, "senha": senha}, timeout=15)
    resp.raise_for_status()
    token = resp.text.strip()
    if token.startswith('"') and token.endswith('"'):
        token = token[1:-1]
    return token


def especie_ja_cadastrada(sessao: requests.Session, token: str, nome_cientifico: str) -> bool:
    """Evita duplicar o catálogo quando o script é rodado mais de uma vez."""
    resp = sessao.get(
        f"{BASE_URL}/animal/nome-cientifico/{nome_cientifico}",
        headers={"Authorization": f"Bearer {token}"},
        timeout=15,
    )
    if resp.status_code != 200:
        return False
    return any(a.get("nomeCientifico", "").lower() == nome_cientifico.lower() for a in resp.json())


def cadastrar_animal(sessao: requests.Session, token: str, dados: dict) -> bool:
    resp = sessao.post(
        f"{BASE_URL}/animal/cadastrar",
        json=dados,
        headers={"Authorization": f"Bearer {token}"},
        timeout=15,
    )
    if resp.status_code == 201:
        return True
    print(f"  [ERRO] Falha ao cadastrar {dados['nomeCientifico']}: HTTP {resp.status_code} - {resp.text}")
    return False


def main():
    admin_email = os.environ.get("ADMIN_EMAIL")
    admin_senha = os.environ.get("ADMIN_SENHA")
    if not admin_email or not admin_senha:
        print("Defina as variáveis de ambiente ADMIN_EMAIL e ADMIN_SENHA antes de rodar.")
        return

    print("Autenticando na API...")
    sessao = requests.Session()
    try:
        token = login(sessao, admin_email, admin_senha)
    except requests.RequestException as e:
        print(f"Falha no login: {e}")
        return

    print("Buscando dados no FishBase e no Seriously Fish...")
    especies_coletadas = []
    for nome in SPECIES_LIST:
        if especie_ja_cadastrada(sessao, token, nome):
            print(f"  [PULADO] {nome} já existe no catálogo.")
            continue
        dados = buscar_especie(nome)
        if dados:
            especies_coletadas.append(dados)
        time.sleep(PAUSA_ENTRE_REQUISICOES_SEGUNDOS)

    if not especies_coletadas:
        print("Nenhuma espécie nova para cadastrar. Encerrando.")
        return

    print(f"\n{len(especies_coletadas)} espécie(s) coletada(s). Cadastrando no AquaCare...")
    sucesso = 0
    for dados in especies_coletadas:
        if cadastrar_animal(sessao, token, dados):
            sucesso += 1
            print(f"  [CADASTRADO] {dados['nomeCientifico']}")

    print(f"\nConcluído: {sucesso}/{len(especies_coletadas)} espécie(s) cadastrada(s) com sucesso.")
    print("Lembrete: agressividade/padrão territorial/grupo vieram do Seriously Fish quando "
          "disponível (senão, valor padrão); sensibilidade a amônia/nitrito/nitrato e LC50 "
          "continuam sendo estimativa padrão — revise manualmente cada espécie cadastrada.")


if __name__ == "__main__":
    main()
