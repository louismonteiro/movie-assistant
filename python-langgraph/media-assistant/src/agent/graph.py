"""LangGraph single-node graph template.

Returns a predefined response. Replace logic and configuration as needed.
"""


from __future__ import annotations

import os
import asyncio
from dotenv import load_dotenv

import requests
import json
from datetime import datetime

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langgraph.prebuilt import create_react_agent

load_dotenv()

@tool
def get_media_list() -> str:
    """Returns the list of movies and series"""
    if not os.path.exists('media.json'):
        return "False"
    with open('media.json', 'r') as f:
        return f.read()

@tool
def is_list_updated() -> str:
    """Checks if the list of movies and series is updated"""
    # open local file called last_update.txt and return the content
    # if the file doesnt exist return false
    if not os.path.exists('last_update.txt'):
        return "False"
    with open('last_update.txt', 'r') as f:
        return f.read()

@tool
async def download_media_list() -> str:
    """Downloads the list of movies and series"""
    #download the list of movies and series from the url https://gist.githubusercontent.com/saniyusuf/406b843afdfb9c6a86e25753fe2761f4/raw/075b6aaba5ee43554ecd55006e5d080a8acf08fe/Film.JSON
    url = 'https://gist.githubusercontent.com/saniyusuf/406b843afdfb9c6a86e25753fe2761f4/raw/075b6aaba5ee43554ecd55006e5d080a8acf08fe/Film.JSON'
    # Utiliza asyncio.to_thread para executar código bloqueante de rede sem afetar o event_loop
    response = await asyncio.to_thread(requests.get, url)
    with open('media.json', 'w') as f:
        f.write(response.text)
    with open('last_update.txt', 'w') as f:
        f.write(str(datetime.now()))
    return 'List updated successfully'

@tool
def manage_watchlist(action: str, movie_title: str = None) -> str:
    """Manages the user's watchlist. 
    Actions: 'add', 'remove', 'list'.
    """
    file_path = 'watchlist.json'
    
    # Inicializa o ficheiro se não existir
    if not os.path.exists(file_path):
        with open(file_path, 'w') as f:
            json.dump([], f)
        if action == 'list': return '[]'

    # Carrega o conteúdo atual como uma lista
    try:
        with open(file_path, 'r') as f:
            watchlist = json.load(f)
    except (json.JSONDecodeError, ValueError):
        watchlist = []

    if action == 'add':
        if not movie_title:
            return 'Por favor, indique o título do filme para adicionar.'
        if movie_title in watchlist:
            return f'O filme "{movie_title}" já está na tua watchlist.'
        
        watchlist.append(movie_title)
        with open(file_path, 'w') as f:
            json.dump(watchlist, f, indent=4)
        return f'"{movie_title}" adicionado à watchlist.'

    elif action == 'remove':
        if not movie_title:
            return 'Por favor, indique o título do filme para remover.'
        if movie_title in watchlist:
            watchlist.remove(movie_title)
            with open(file_path, 'w') as f:
                json.dump(watchlist, f, indent=4)
            return f'"{movie_title}" removido da watchlist.'
        else:
            return f'"{movie_title}" não foi encontrado na watchlist.'

    elif action == 'list':
        return json.dumps(watchlist, indent=4)

    return 'Ação inválida. Usa "add", "remove" ou "list".'

system_prompt = """
You are a helpful assistant that find the right movie or series for the user to watch.
- first you check if the list is updated using the is_list_updated tool
- if the list is updated, you update it using the get_media_list tool
- if the list is not updated, you update it using the download_media_list tool
- use the manage_watchlist to manage user's watchlist by taking action add, remove or list
- you ask is the user wants to search from his watchlist or for a new one but only he has any saved movies or series
- if the user answer a genre, you filter the list and show the movies or series that match the genre
- if the user answer a movie or series title, you show the movie or series that match the title
- if the user answers with a "feeling" the agent infers what is the right genre to match the user's mood
- filter by multicriteria like "I want a commedy from the 90s with less than 2 hours"
- if the users says something like "surprise me" the agent picks a random movie or series from the list
- If after a suggestion, a user says something like "save this to see at another moment" the agent will store on a memory called "watch list"
- If the user says something like "I don't like horror movies" the agent will store on a memory called "disliked genres"
"""

# ============================================================================
# EXPLICAÇÃO DAS ALTERAÇÕES (ARQUITETURA ANTIGA VS NOVA)
# ============================================================================
#
# 1. PORQUE A VERSÃO ANTIGA ESTAVA ERRADA (FALHAVA EM USAR TOOLS E O PROMPT):
#    - System Prompt Ignorado: O código antigo passava a variável `system_prompt`
#      como parâmetro direto no construtor de `ChatGoogleGenerativeAI(..., system_prompt=...)`.
#      No entanto, esta classe do LangChain não reconhece essa flag daquela forma.
#      Na prática, essa diretiva de sistema era totalmente ignorada, levando a
#      que o assistente dependesse apenas da instrução e dados do próprio modelo.
#    - Grafo Linear sem Execução de Ferramentas: Anteriormente estava a ser compilado um
#      grafo personalizado via `StateGraph(State)` que apenas passava por **um nó único**,
#      o `call_model`. Mesmo quando o modelo percebia que queria usar a tool `is_list_updated`, 
#      ele gerava no output uma entidade chamada `tool_call` com os detalhes da execução, 
#      mas o código simplesmente acabava e retornava. Não existia o componente `ToolNode` 
#      para pegar nessa entidade, executar o código da tua função Python em si e depois 
#      devolver essa informação validada de volta para o modelo analisar.
#
# 2. PORQUE A NOVA VERSÃO FUNCIONA E DEVE SER A PREFERIDA:
#    - Abordagem Orientada a "ReAct Agent": Utiliza-se um utilitário oficial: 
#      `create_react_agent` importado de `langgraph.prebuilt`. Ele gera o loop 
#      perfeito. Se o modelo pedir uma tool, ele próprio redireciona o fluxo para um 
#      nó de ferramentas, roda-as, e retorna numa espiral inteligente a resposta para 
#      o Large Language Model continuar.
#    - Injeção de Contexto Garantida: O `system_prompt` passou a ser forçosamente
#      injetado através do construtor próprio do agente `prompt=system_prompt`,
#      fazendo com que em *todas as chamadas* o modelo base analise as regras em detalhe
#      como os primeiros passos de comportamento.
#    - Conformidade e Segurança: O input default com `create_react_agent` força a 
#      utilização do `MessagesState` da biblioteca, tornando os testes via 
#      `langgraph dev` extremamente fluídos (consegue formatar o parse na interface 
#      do LangGraph Studio sem bugs customizados no estado). É a prática atual global.
# ============================================================================

# Instancia o modelo
model = ChatGoogleGenerativeAI(
    model=os.getenv("MODEL"),
    temperature=0
)

# Ferramentas a usar
tools = [get_media_list, is_list_updated, download_media_list, manage_watchlist]

# Define o graph como um ReAct Agent que suporta execução de tools por design
graph = create_react_agent(
    model,
    tools=tools,
    prompt=system_prompt
)

