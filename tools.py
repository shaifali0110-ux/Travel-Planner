import os
from dotenv import load_dotenv
from langchain_community.utilities import OpenWeatherMapAPIWrapper
from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_tavily import TavilySearch

load_dotenv()

def get_weather_tool():
    return OpenWeatherMapAPIWrapper(openweathermap_api_key=os.getenv("OPENWEATHERMAP_API_KEY"))

def get_wiki_tool():
    api_wrapper = WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=1500)
    return WikipediaQueryRun(api_wrapper=api_wrapper)

def get_search_tool():
    return TavilySearch(max_results=3, search_engine="google", api_key=os.getenv("TAVILY_API_KEY"))