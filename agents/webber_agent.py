from langchain.tools import tool
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
from utils.web_utils import fetch_web_content
from utils.llm import llm_picker
from models.agent_schemas import WebberAgent_Schema
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph import StateGraph, START, END

@tool
def search_tool(query: str) -> str:
    """"
    what is does:
    performs a web search based on the query and returns the results as a string.

    parameters:
    query (str): The search query.

    returns:
    str: The search results as a string.
    
    """
    try:
        results = fetch_web_content(query)
        return results
    except Exception as e:
        return f"An error occurred while fetching web content: {str(e)}"

tool_list = [search_tool]



# llm

llm_picker_obj = llm_picker()

llm_instance = llm_picker_obj.agentic_llm()

llm_bind = llm_instance.bind_tools(tool_list)


# agents

def agent_node(state: WebberAgent_Schema) -> WebberAgent_Schema:
    """
    what is does:
    Updates the agent's state based on the provided schema.

    parameters:
    state (WebberAgent_Schema): The current state of the agent.

    returns:
    WebberAgent_Schema: The updated state of the agent.
    
    """
    # Here you can implement logic to update the agent's state based on the input schema.
    # For now, we will just return the same state for demonstration purposes.
    messages = state.messages  # this is pydantic schema object so we use .messages to access the list of messages
    llm_response = llm_bind.invoke(f"Give the answer for the following questions based on the converstion: {str(messages)}")

    state.messages = messages + [llm_response]
    return state


def tool_node(state: WebberAgent_Schema) -> WebberAgent_Schema:
    """
    what is does:
    Updates the agent's state based on the provided schema.

    parameters:
    state (WebberAgent_Schema): The current state of the agent.

    returns:
    WebberAgent_Schema: The updated state of the agent.
    
    """
    messages_input = state.messages

    tool_results = []
    tool_by_name  = {tool.name: tool for tool in tool_list }

    tool_calls = messages_input[-1].tool_calls

    for tool_call in tool_calls:

        tool = tool_by_name[tool_call["name"]]

        observation =  tool.invoke(tool_call["args"])

        tool_results =  tool_results + [ToolMessage(content=observation, tool_call_id= tool_call["id"])]

    state.messages = messages_input + tool_results
    return state

webber_agent_graph = StateGraph(WebberAgent_Schema)
webber_agent_graph.add_node("llm_node", agent_node)
webber_agent_graph.add_node("tool_node", tool_node)

webber_agent_graph.add_edge(START, "llm_node")

def is_tool_call(state: WebberAgent_Schema) -> str:
    """
    what is does:
    Checks if the last message in the agent's state contains a tool call.

    parameters:
    state (WebberAgent_Schema): The current state of the agent.

    returns:
    str: The name of the next node to visit, or "end" if no tool call is found.
    
    """
    messages_input = state.messages
    tool_calls = messages_input[-1].tool_calls
    if tool_calls:
        return "tool_node"
    else:
        return "end"

webber_agent_graph.add_conditional_edges("llm_node", is_tool_call, {"tool_node": "tool_node", "end": END})

webber_agent_graph.add_edge("tool_node", "llm_node")

webber_agent = webber_agent_graph.compile()




if __name__ == "__main__":
    from IPython.display import display, Image
    img = Image(webber_agent.get_graph().draw_mermaid_png())

    with open("webber_agent_graph.png", "wb") as f:
        f.write(img.data)

    query = "What is the latest news on AI? from search_tool"

    response =  webber_agent.invoke({
        "messages": [HumanMessage(content=query)]
    })
    
    print(response)