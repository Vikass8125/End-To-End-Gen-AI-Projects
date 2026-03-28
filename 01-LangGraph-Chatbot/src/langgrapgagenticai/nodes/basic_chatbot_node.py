from src.langgrapgagenticai.state.state import State


class BasicChatbotNode:
    """
    A basic chatbot node that can be used as a starting point for building more complex chatbots.
    This node will simply echo back the user's input.
    """
    
    def __init__(self, model):
        self.llm = model
    
    def process(self, state: State) -> dict:
        """
        Process the input state and return a response.
        """

        return {"messages": self.llm.invoke(state["messages"])}