from pydantic import BaseModel
from typing import Optional, Annotated, Literal

class Tool(BaseModel):
    tool_id: str
    title: str
    description: str

class Agent(BaseModel):
    agent_id: str
    agent_name: str
    agent_slug: str
    agent_description: str
    tools: list[Tool]
    status: Literal["active", "inactive"]

class AgentRuntimeSchema(BaseModel):
    agent_id: Annotated[str, "The id of the agent to use"]
    agent_name: Annotated[str, "The name of the agent to use"]
    agent_slug: Optional[Annotated[str, "The slug of the agent to use"]] = None
    user_input: Annotated[str, "The input from the user to process"]
    context: Optional[Annotated[str, "Optional context to provide to the agent"]] = None