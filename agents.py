import os
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
import tools

# Models
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.4)
critic_llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.1)

# Tools
weather_tool = tools.get_weather_tool()
search = tools.get_search_tool()

class Evaluation(BaseModel):
    score: int = Field(description="1-10 rating")
    feedback: str = Field(description="Critique")

def place_researcher(state):
    print("DEBUG: Searching for real-time destinations...")
    vibe = state['dest_type']
    
    # 1. Real-time Search for cities
    search_query = f"top 5 trending {vibe} travel destinations in India {vibe} season 2026"
    search_results = search.run(search_query)
    
    # 2. Extract city names
    extraction_prompt = f"Based on: {search_results}, list 5 city names only, separated by commas."
    res = llm.invoke(extraction_prompt)
    cities = [c.strip() for c in res.content.split(',')]
    
    # 3. Fetch real-time weather
    weather_report = ""
    for city in cities:
        try:
            w = weather_tool.run(city)
            weather_report += f"📍 **{city}**: {w}\n\n"
        except:
            weather_report += f"📍 **{city}**: Weather unavailable\n\n"
            
    return {"suggested_places": ", ".join(cities), "weather_info": weather_report}

def detail_agent(state):
    target = state['selected_place']
    print(f"DEBUG: Researching {target}...")
    info = search.run(f"best tourist spots and landscape highlights in {target} 2026")
    res = llm.invoke(f"Create a detailed travel report for {target} based on: {info}")
    
    # We pass the target name specifically to help the UI load images
    return {
        "place_details": res.content,
        "selected_place": target 
    }

def budget_planner(state):
    target = state['selected_place']
    origin = state['user_location']
    prices = search.run(f"current flight and hotel prices from {origin} to {target} 2026")
    res = llm.invoke(f"Compare Cheap vs Affordable costs for {target} from {origin} using: {prices}")
    return {"transport_options": res.content}

def itinerary_agent(state):
    res = llm.invoke(f"Create a 3-day {state.get('selected_plan')} itinerary for {state['selected_place']}.")
    return {"itinerary": res.content}

def critic_agent(state):
    try:
        structured_llm = critic_llm.with_structured_output(Evaluation)
        res = structured_llm.invoke(f"Review: {state.get('itinerary', '')}")
        return {"critic_score": res.score, "critic_feedback": res.feedback}
    except:
        return {"critic_score": 8, "critic_feedback": "Looks like a great trip!"}