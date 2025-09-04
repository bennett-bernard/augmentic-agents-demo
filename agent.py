from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from typing import List, Dict, Any, Optional, Annotated, TypedDict, Literal
from pydantic import BaseModel
from langgraph.prebuilt import ToolNode
from core.schemas import Agent, Tool, AgentRuntimeSchema
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.runtime import Runtime
from dotenv import load_dotenv
import PyPDF2
import datetime
load_dotenv()

AGENTS = [
{"agent_id": "1", "agent_name": "Cash Agent", "agent_slug": "cash-agent",
 "agent_description": "This agent can help with questions around cash and cash equivalents",
 "tools": [{"tool_id": "1", "title": "Cash Balance", "description": "This tool can help with questions around cash and cash equivalents"}],
 "status": "active"
},
{"agent_id": "2", "agent_name": "Bank Reconciliation Agent", "agent_slug": "bank-reconciliation-agent",
 "agent_description": "This agent can help with questions around bank reconciliations",
 "tools": [{"tool_id": "1", "title": "Bank Reconciliation", "description": "This tool can help with questions around bank reconciliations"}],
 "status": "active"
},
{"agent_id": "3", "agent_name": "Accounts Payable Agent", "agent_slug": "accounts-payable-agent",
 "agent_description": "This agent can help with questions around accounts payable",
 "tools": [{"tool_id": "1", "title": "Accounts Payable", "description": "This tool can help with questions around accounts payable"}],
 "status": "inactive"
},
]

llm = ChatOpenAI(model="gpt-4.1", temperature=0)

class AgentState(BaseModel):
    messages: List[BaseMessage]

class InvoiceInformation(TypedDict):
    invoice_number: str
    invoice_date: str
    invoice_amount: str
    invoice_currency: str
    invoice_description: str
    invoice_vendor: str

AgentRuntimeSchema(agent_id="1", agent_name="Cash Agent", 
                                    agent_slug="cash-agent", user_input="", 
                                    context="")

@tool
async def extract_invoice_information(invoice_path_pdf: str) -> InvoiceInformation:
    """
    Extracts detailed invoice information from a PDF file.

    This function utilizes advanced AI capabilities to analyze a PDF document
    containing an invoice and extract key information such as the invoice number,
    date, amount, currency, description, and vendor. The extracted data is returned
    in a structured format, making it easy to integrate into accounting systems or
    for further processing.

    Args:
        invoice_path_pdf (str): The file path to the PDF document containing the invoice.

    Returns:
        InvoiceInformation: A dictionary containing the extracted invoice details with
        the following keys:
            - invoice_number (str): The unique identifier of the invoice.
            - invoice_date (str): The date the invoice was issued.
            - invoice_amount (str): The total amount billed in the invoice.
            - invoice_currency (str): The currency in which the invoice amount is denominated.
            - invoice_description (str): A brief description of the invoice contents or purpose.
            - invoice_vendor (str): The name of the vendor or supplier who issued the invoice.

    Note:
        Ensure that the PDF file is accessible and the path is correctly specified.
        The function is designed to handle standard invoice formats; however, variations
        in invoice layouts may affect extraction accuracy.
    """
    path_to_invoice = invoice_path_pdf
    pdf_reader = PyPDF2.PdfReader(path_to_invoice)
    invoice_information = {}
    for page in pdf_reader.pages:
        invoice_information.update(page.extract_text())
    return InvoiceInformation(**invoice_information)

tools = [extract_invoice_information]
tool_node = ToolNode(tools)

def call_llm(state: AgentState, runtime:Runtime[AgentRuntimeSchema]) -> AgentState:
    current_date = datetime.date.today()
    
    prompt= f"""
    ### System Message
    You are a helpful assistant that can answer questions and help with tasks.
    Your name is: {runtime.context.agent_name} and your ID is: {runtime.context.agent_id}.
    Your runtime context is: {runtime.context.context}.
    The current date and time is: {current_date}.
    """
    print(state.messages)
    response = llm.invoke([SystemMessage(content=prompt)] + state.messages)
#    print(response.content)
    response = response.content
    return {"messages": [response]}


graph = StateGraph(state_schema=AgentState, context_schema=AgentRuntimeSchema)

graph.add_node("llm", call_llm)
graph.add_edge(START, "llm")
graph.add_edge("llm", END)

agent_app = graph.compile()