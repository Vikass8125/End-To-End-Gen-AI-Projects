from typing_extensions import TypedDict, List
from langgraph.graph.message import add_messages
from typing import Annotated

class State(TypedDict):
    """
    Docstring for State
    Represents the state of the agent, including the current task, 
    the history of interactions, and any relevant information.
    """
    
    messages: Annotated[List, add_messages]

