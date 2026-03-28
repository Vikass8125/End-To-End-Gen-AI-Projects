import streamlit as st
from src.langgrapgagenticai.ui.streamlit.loadui import LoadStreamlitUI
from src.langgrapgagenticai.LLMS.groqllm import GroqLLM
from src.langgrapgagenticai.graph.graph_builder import GraphBuilder
from src.langgrapgagenticai.ui.streamlit.display_result import DisplayResultStreamlit

def load_langgraph_agenticai_app():
    """
    Load the Streamlit UI for the LangGraph Agentic AI application.
    Returns:
        dict: A dictionary containing user-selected options from the UI.
    
    This function initializes the Streamlit UI by creating an instance of 
    the LoadStreamlitUI class and calling its load_streamlit_ui method. 
    The user-selected options are returned as a dictionary for further 
    processing in the application.
    
    """
    ui= LoadStreamlitUI()
    user_input=ui.load_streamlit_ui()

    if not user_input:
        st.error("Error: Failed to load user input from the UI.")
        return
    

    user_message = st.chat_input("Enter your message: ")

    if user_message:
        try:
            obj_llm_config = GroqLLM(user_controls_input=user_input)
            model = obj_llm_config.get_llm_model()

            if not model:
                st.error("Error: Failed to initialize the LLM model.")
                return
            
            usecase = user_input['selected_usecase']

            if not usecase:
                st.error("Error: No use case selected.")
                return
            
            graph_builder = GraphBuilder(model)
            try:
                graph= graph_builder.setup_graph(usecase)
                DisplayResultStreamlit(usecase, graph, user_message).display_result_on_ui()

            except Exception as e:
                st.error(f"Error setting up the graph: {str(e)}")
                return

        
        except Exception as e:
            st.error(f"Error processing user message: {str(e)}")   
            return 