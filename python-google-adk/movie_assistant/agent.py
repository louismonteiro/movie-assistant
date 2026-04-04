import os
import requests
import json
from datetime import datetime
from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent

load_dotenv()

model = os.getenv('MODEL')

def get_media_list():
    """Returns the list of movies and series"""
    if not os.path.exists('media.json'):
        return False
    with open('media.json', 'r') as f:
        return f.read()

def is_list_updated():
    """Checks if the list of movies and series is updated"""
    # open local file called last_update.txt and return the content
    # if the file doesnt exist return false
    if not os.path.exists('last_update.txt'):
        return False
    with open('last_update.txt', 'r') as f:
        return f.read()

def download_media_list():
    """Downloads the list of movies and series"""
    #download the list of movies and series from the url https://gist.githubusercontent.com/saniyusuf/406b843afdfb9c6a86e25753fe2761f4/raw/075b6aaba5ee43554ecd55006e5d080a8acf08fe/Film.JSON
    url = 'https://gist.githubusercontent.com/saniyusuf/406b843afdfb9c6a86e25753fe2761f4/raw/075b6aaba5ee43554ecd55006e5d080a8acf08fe/Film.JSON'
    response = requests.get(url)
    with open('media.json', 'w') as f:
        f.write(response.text)
    with open('last_update.txt', 'w') as f:
        f.write(str(datetime.now()))
    return 'List updated successfully'

def manage_watchlist(action, movie_title=None):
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


root_agent = Agent(
    model=model,
    name='movie_assistant',
    description='A helpful assistant that help you to find the right movie or series to watch.',
    instruction='''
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
            - if the user says something like "surprise me" the agent picks a random movie or series from the list
            - If after a suggestion, a user says something like "save this to see at another moment" the agent will store on a memory called "watch list"
            - If the user says something like "I don't like horror movies" the agent will store on a memory called "disliked genres"
            ''',
    tools=[get_media_list, is_list_updated, download_media_list, manage_watchlist]
)
