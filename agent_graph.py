import os
import requests 
import asyncio
from browser_use import Agent  
from turtle import clear
from dotenv import load_dotenv
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode
from ddgs import DDGS
from playwright.sync_api import sync_playwright
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI 
from e2b_code_interpreter import Sandbox 
from browser_use import ChatGoogle
from browser_use import Browser 
import asyncio 
from browser_use import ChatOpenAI as BrowserOpenAI

load_dotenv()

# --- THE MANAGER BRAIN ---
# This runs the LangGraph Router. It natively supports .bind_tools()
llm = ChatOpenAI(
    model="gpt-4o-mini",  # Using mini here to save those $15 credits!
    temperature=0
)

# 2. The Stealth Badge: Inject the ID badge so browser-use doesn't crash


## creating the class for the agent here so that we can define how the agent is going to be 

class AgentState(TypedDict):
    """This adds the messages for LangGraph, ensuring a continuous memory timeline."""
    messages: Annotated[list[BaseMessage], add_messages]

## here we are creating a tools for our agent so that it can access the tool as per users requirement 
@tool
def duckduckgo_search(query:str) -> str:
    """
    Use this tool FIRST to search the internet for current events, facts, or to find specific URLs.
    It returns a list of the top 5 search results containing titles, URLs, and short summaries.
    Read the summaries to decide if you have enough information, or if you need to use the scrape tool on one of the URLs.
    """
    print(f" Searching DuckDuckGo for: '{query}'...")
    try:
        with DDGS() as ddgs:
            results=list(ddgs.text(query, max_results=5))

        if not results:
            return "DuckDuckGo returned no results. STOP searching and tell the user the search engine is blocking the request."

        formatted_results=[]
        for i, res in enumerate(results):
            formatted_results.append(
                f"Results {i+1}:\n"
                f"URL: {res.get('herf', 'No URL')}\n"
                "-" * 20
            )

        return "\n".join(formatted_results)
    except Exception as e:
        return f"Error executing search: {str(e)}"

def scrape_website(url: str) -> str:
    """
    Use this tool SECOND. If the search tool gives you a URL that you need to read in full, 
    pass that single URL into this tool. It will physically open a browser, bypass firewalls, 
    and read the entire article/documentation for you.
    """
    print(f" Spinning up Brave to scrape: {url}...")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
## here we are specifying the website that we are not a robot we are a normal human on mac 
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
            )
            page = context.new_page()

            page.goto(url, wait_until="domcontentloaded", timeout=15000)

            page.wait_for_timeout(4000) 

            raw_text =page.inner_text("body")

            browser.close()
            
            clean_text = raw_text[:5000]

            return f"Successfully scraped a website. Here is the content: \n\n{clean_text}"
    except Exception as e:
        return f"Error scrapping the website. The firewall might have blocked it, or it si timed out:{str(e)}"

def download_paper(url: str) -> str:
    """ 
    Use this tool to physically download Open Access research papers (PDFs), specifically from ArXiv or other open directories.
    Pass the direct URL of the PDF to this tool. It will save the file to the local machine and return the file path.
    """
    print(f" Initiating the downlaod from {url}...")

    try:

        folder_name = "Nexus_Research_Papers"
        os.makedirs(folder_name, exist_ok=True)

        filename = url.split("/")[-1]
        if not filename.endswith(".pdf"):
            filename = "downloaded_research_paper.pdf"

        filepath = os.path.join(folder_name, filename)

        response = requests.get(url, stream=True, timeout=15)
        response.raise_for_status()

        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        return f"Success! The paper was safely downloaded and saved locally at: {filepath}"
    except Exception as e:
        return f"failed to download the paper. It might be paywalled ot the URL is invalid. Error: {str(e)}"

def run_python_code(code: str) ->str:
    """
    Use this tool to execute Python code in a secure cloud sandbox. 
    Pass the raw Python code as a string. Use this tool ONLY when you need to perform complex math, data analysis, or test an algorithm.
    """
    print("Spinning up my personal computer for performing this in a secure enviroment to execute this work")
    try:
        # Spin up the cloud container (it automatically reads your .env key)
        with Sandbox() as sandbox:
            # Execute the AI's code
            execution = sandbox.run_code(code)
            
        # Check if the AI wrote bad code that crashed
        if execution.error:
            return f"Error executing code: {execution.error.name}: {execution.error.value}"

        if not execution.text:
            return "Code Executed successfully, But there was no output.You MUST use a print() statement in your Python code so I can read the result. Try again."
            
        # Return the clean output back to the Brain
        return f"Code executed successfully. Output:\n{execution.text}"
        
    except Exception as e:
        return f"Sandbox network failure: {str(e)}" 

def cloud_computer_action(instruction: str) -> str:
    """
    Use this tool to physically control a cloud computer desktop. 
    You can use this to open web browsers, type, and navigate a visual OS.
    """
    print(f"🖥️ [CLOUD DESKTOP] Provisioning secure Linux GUI... executing: {instruction}")
    
    try:
        # 1. Spin up the visual desktop computer
        desktop = Sandbox.create()
        
        # 2. Start the live video feed (VNC) so humans can watch
        desktop.stream.start()
        stream_url = desktop.stream.get_url()
        print(f" LIVE STREAM ACTIVATED! Click here to watch the AI: {stream_url}")
        # 3. For the Hackathon Demo: Force the desktop to open Chrome and type
        # (In a fully autonomous loop, Claude would take screenshots and calculate X/Y clicks h
        desktop.launch('google-chrome')
        desktop.wait(3000) # Wait 3 seconds for Chrome to open
        
        # 4. Have the computer physically type out the AI's instruction
        desktop.write(instruction)
        desktop.press("enter")
        
        # Keep the stream alive for 10 seconds so the judges can watch it happen
        desktop.wait(10000) 
        
        desktop.kill() # Terminate the cloud computer
        return f"Successfully opened Chrome and executed: {instruction}. Stream URL was generated."
        
    except Exception as e:
        return f"Cloud Desktop failed: {str(e)}"


@tool
def visible_web_surfer(task_description: str) -> str:
    """Use this tool ONLY when you need to physically navigate websites..."""
    print(f"🌐 [GUI AGENT] Taking over local browser to execute: {task_description}")

    async def run_browser_task():
        # THE FIX: We are using the official browser-use wrapper now!
        browser_llm = BrowserOpenAI(
            model="gpt-4o-mini",
            temperature=0.0
        )
        
        # Configure the persistent browser
        persistent_browser = Browser(
            user_data_dir="C:\\Users\\shiva\\Desktop\\Project Nexus 1\\nexus_chrome_profile" 
        )
        
        # Pass them to the Agent
        browser_agent = Agent(
            task=task_description, 
            llm=browser_llm,
            browser=persistent_browser
        )
        
        result = await browser_agent.run()
        return result

    try:
        final_result = asyncio.run(run_browser_task())
        return f"Browser task completed. AI saw and extracted this: {final_result}"
    except Exception as e:
        print(f"[GUI ERROR]: {str(e)}")
        return f"Browser navigation failed: {str(e)}"

# --- 4. AGENT NODE (THE BRAIN) ---
def agent_node(state: AgentState):
    print("[BRAIN] Analyzing the state and thinking...")
    messages = state["messages"]
    
    # Bind the tool to the LLM so it knows it can do math
    
    llm_with_tools = llm.bind_tools([visible_web_surfer, cloud_computer_action, run_python_code, download_paper, scrape_website, duckduckgo_search]) 
    response = llm_with_tools.invoke(messages)
    
    return {"messages": [response]}

# --- 5. ROUTER (THE TRAFFIC COP) ---
def route_agent_action(state: AgentState):
    """Checks if the AI wants to use a tool or if it is finished."""
    messages = state["messages"] # Fixed: Added quotes
    last_message = messages[-1]
    
    # Fixed: tool_calls is singular
    if last_message.tool_calls:
        print(" [ROUTER] Tool call detected. Handing this to the tool...")
        return "tools_node"
        
    print("[ROUTER] Task completed. Ending the loop.")
    return END

# --- 6. GRAPH ARCHITECTURE (THE MAP) ---
# Equip the Hands with both web engines
# The physical hands
tools_node = ToolNode([visible_web_surfer, cloud_computer_action, run_python_code, download_paper, scrape_website, duckduckgo_search]) 

workflow = StateGraph(AgentState)

# Add the physical nodes
workflow.add_node("agent_node", agent_node)
workflow.add_node("tools_node", tools_node)

# Set the Entry Point
workflow.set_entry_point("agent_node")

# Add the Router (Conditional Edge)
workflow.add_conditional_edges(
    "agent_node",
    route_agent_action,
    {
        "tools_node": "tools_node",
        END: END
    }
)

# Add the Forced Loop (Re-Act Engine)
workflow.add_edge("tools_node", "agent_node")

# Compile the engine
app = workflow.compile()

# --- 7. EXECUTION ENGINE ---
import sys

print("\n" + "=" * 50)
print("Project Nexus is online")
print("Type 'exit' or 'quit' to shut down the system.") 
print("=" * 50 + "\n")

while True:
    user_prompt = input("\n[You]:")

    if user_prompt.lower() in ['exist', 'quit', 'stop']:
        print("Project Nexus is shutting down...")
        sys.exit()

    if not user_prompt.strip():
        continue

    test_state = {
        "messages": [HumanMessage(content=user_prompt)]
    }
    try:
        final_state = app.invoke(test_state)
        
        raw_content = final_state["messages"][-1].content
        if isinstance(raw_content, list) and len(raw_content) > 0 and 'text' in raw_content[0]:
            final_message = raw_content[0]['text']
        else:
            final_message = raw_content
            
        # MISSING LINE ADDED HERE:
        print(f"\n[Nexus]: {final_message}")
        
    except Exception as e:
        print(f"[ERROR]: Something went wrong in the execution of the code. Error: {str(e)}") 
