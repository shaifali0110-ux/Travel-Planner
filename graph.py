from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
import agents

class TravelState(TypedDict):
    dest_type: str
    user_location: str
    suggested_places: str
    weather_info: str
    selected_place: str
    place_details: str
    transport_options: str
    selected_plan: str
    itinerary: str
    critic_score: int
    critic_feedback: str

def human_pause(state: TravelState):
    print("DEBUG: Graph Paused for User Input...")
    return interrupt({"data": state})

builder = StateGraph(TravelState)

# Nodes
builder.add_node("research", agents.place_researcher)
builder.add_node("details", agents.detail_agent)
builder.add_node("budget", agents.budget_planner)
builder.add_node("itinerary", agents.itinerary_agent)
builder.add_node("critic", agents.critic_agent)
builder.add_node("pause", human_pause)

# Flow Edges
builder.add_edge(START, "research")
builder.add_edge("research", "pause")
builder.add_edge("pause", "details") 
builder.add_edge("details", "pause")
builder.add_edge("pause", "budget") 
builder.add_edge("budget", "pause")
builder.add_edge("pause", "itinerary") 
builder.add_edge("itinerary", "critic")
builder.add_edge("critic", END)

memory = InMemorySaver()
graph = builder.compile(checkpointer=memory)