from langgraph.graph import StateGraph, START, END
from src.langgrapgagenticai.state.state import State
from src.langgrapgagenticai.nodes.basic_chatbot_node import BasicChatbotNode


class GraphBuilder:
    def __init__(self, model):
        self.llm = model
        self.graph_builder = StateGraph(State)

    def basic_chatbot_build_graph(self):
        """
        Docstring for basic_chatbot_build_graph
        Builds a basic chatbot graph using the provided LLM model. 
        The graph will consist of nodes representing different states of the chatbot, 
        and edges representing transitions between those states based on user interactions and LLM responses.
    
        """
        self.basic_chatbot_node = BasicChatbotNode(self.llm)


        self.graph_builder.add_node("chatbot", self.basic_chatbot_node.process)
        self.graph_builder.add_edge(START, "chatbot")
        self.graph_builder.add_edge("chatbot", END)

    def setup_graph(self, usecase: str):
        """
        Docstring for setup_graph
        Sets up the graph based on the selected use case. 
        This function will call the appropriate graph building function based on the use case selected by the user.
    
        Args:
            usecase (str): The selected use case for which to set up the graph.
    
        Returns:
            StateGraph: The constructed graph based on the selected use case.
        """ 
        if usecase == "Basic Chatbot":
            self.basic_chatbot_build_graph()
        
        return self.graph_builder.compile()
