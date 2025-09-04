from fastapi import FastAPI, Request, Body
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from langchain_core.messages import HumanMessage
from core.schemas import Agent, Tool
from typing import Literal
import uuid
from agent import agent_app, AGENTS

app = FastAPI()

# Set up Jinja2 templates directory
templates = Jinja2Templates(directory="templates")



@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/agents/{agent_slug}/chat", response_class=HTMLResponse)
async def chat(request: Request, agent_slug: str):
    for agent in AGENTS:
        if agent["agent_slug"].casefold() == agent_slug.casefold():
            return templates.TemplateResponse("chat.html", {"request": request, "agent": agent})
    return templates.TemplateResponse("chat.html", {"request": request, "agent": None})


@app.get("/agents", response_class=HTMLResponse)
async def agents_listview(request: Request):
    return templates.TemplateResponse("agents_listview.html", {"request": request, "agents": AGENTS})

@app.get("/agents/json")
async def get_all_agents():
    return AGENTS

@app.get("/agents/active")
async def get_all_active_agents():
    active_agents = []
    for agent in AGENTS:
        if agent["status"].casefold() == "active":
            active_agents.append(agent)
    return active_agents

@app.get("/agents/inactive")
async def get_all_inactive_agents():
    inactive_agents = []
    for agent in AGENTS:
        if agent["status"].casefold() == "inactive":
            inactive_agents.append(agent)
    return inactive_agents

@app.get("/agents/{agent_slug}")
async def get_agent(agent_slug: str):
    agents_to_return = []
    try:
        for agent in AGENTS:
            if agent["agent_slug"].casefold() == agent_slug.casefold():
                agents_to_return.append(agent)
        
        if len(agents_to_return) == 0:
            return {"error": "Agent not found"}
        else:
            return agents_to_return
    except Exception as e:
        return {"error": str(e)}

@app.get("/agents/{agent_slug}/tools")
async def get_agent_tools(agent_slug: str):
    tools_to_return = []
    try:
        for agent in AGENTS:
            if agent["agent_slug"].casefold() == agent_slug.casefold():
                tools_to_return.append(agent["tools"])
        
        if len(tools_to_return) == 0:
            return {"error": f"No tools not found for {agent_slug}"}
        else:
            return tools_to_return
    except Exception as e:
        return {"error": str(e)}

@app.get("/agents/{agent_slug}/tools/{tool_id}")
async def get_agent_tool(agent_slug: str, tool_id: str):
    tool_to_return = []
    try:
        for agent in AGENTS:
            if agent["agent_slug"].casefold() == agent_slug.casefold():
                for tool in agent["tools"]:
                    if tool["tool_id"].casefold() == tool_id.casefold():
                        tool_to_return.append(tool)
        
        if len(tool_to_return) == 0:
            return {"error": f"Tool not found for {agent_slug} with tool_id {tool_id}"}
        else:
            return tool_to_return
    except Exception as e:
        return {"error": str(e)}

@app.post("/agents")
async def create_agent(agent: Agent = Body(...)):
    AGENTS.append(agent)

@app.post("/agents/{agent_slug}/chat")
async def chat_with_agent(agent_slug: str, request: Request):
    try:
        data = await request.json()
        question = data.get("question", "")

        if not question:
            return {"error": "No question provided"}

        # Find the agent by slug
        selected_agent = None
        for agent in AGENTS:
            if agent["agent_slug"].casefold() == agent_slug.casefold():
                selected_agent = agent
                break

        if not selected_agent:
            return {"error": "Agent not found"}

        # Create a HumanMessage with the question
        human_message = HumanMessage(content=question)

        # Process the message through the agent
        result = agent_app.invoke(input=
            {"messages": [human_message]}, 
            context={
            "agent_name": selected_agent["agent_name"],
            "agent_id": selected_agent["agent_id"],
            "user_input": question,
            "context": "My grandma's birthday is September 26th"
        })

        # Extract the response from the result
        if result and "messages" in result and len(result["messages"]) > 0:
            response = result["messages"][0]
            # If response is a string, use it directly; if it's a message object, get content
            if isinstance(response, str):
                response_text = response
            else:
                response_text = getattr(response, 'content', str(response))
        else:
            response_text = "I apologize, but I couldn't process your request at this time."

        return {"response": response_text}

    except Exception as e:
        print(f"Error processing chat message: {str(e)}")
        return {"response": "An error occurred while processing your message. Please try again."}

@app.put("/agents/{agent_slug}")
async def update_agent(agent_slug: str, agent: Agent = Body(...)):
    for agent in AGENTS:
        if agent["agent_slug"].casefold() == agent_slug.casefold():
            agent["agent_name"] = agent.agent_name
            agent["agent_slug"] = agent.agent_slug
            agent["agent_description"] = agent.agent_description
            agent["tools"] = agent.tools
            agent["status"] = agent.status
    return agent