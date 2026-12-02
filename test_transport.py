from graph import graph
from langgraph.types import Command

# Test the flow from detail review
config = {"configurable": {"thread_id": "test_transport"}}

# Step 1: Initial research
print("Step 1: Initial research")
result1 = graph.invoke({"dest_type": "Mountain", "user_location": "New Delhi"}, config)
state = graph.get_state(config)
print("State after research - selected_place:", state.values.get("selected_place"))

# Step 2: Resume with selected place
print("\nStep 2: Resume with selected place")
# Set continuation flag
state = graph.get_state(config)
state.values["continue_to_details"] = True
graph.update_state(config, state.values)
result2 = graph.invoke(Command(resume={"selected_place": "Shimla"}), config)
state = graph.get_state(config)
print("State after details - place_details exists:", bool(state.values.get("place_details")))
print("State after details - transport_options exists:", bool(state.values.get("transport_options")))

# Step 3: Resume from detail review (empty dict)
print("\nStep 3: Resume from detail review")
# Set continuation flag
state = graph.get_state(config)
state.values["continue_to_budget"] = True
graph.update_state(config, state.values)
result3 = graph.invoke(Command(resume={}), config)
state = graph.get_state(config)
print("State after budget - transport_options exists:", bool(state.values.get("transport_options")))
print("State after budget - itinerary exists:", bool(state.values.get("itinerary")))
print("Next nodes:", state.next)