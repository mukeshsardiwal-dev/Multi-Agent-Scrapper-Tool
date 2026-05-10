# file: /Users/mukeshsardiwal/Desktop/Learning-AI-Agents/Multi-Agent-Research-Pipeline/agents.py

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url

from dotenv import load_dotenv
load_dotenv()

# Model Setup
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)


def _build_tool_agent(*, tools, system_message: str) -> AgentExecutor:
    """
    Build a tool-calling agent compatible with langchain==0.3.x.
    Returns an AgentExecutor where .invoke({"input": "..."}) -> {"output": "...", ...}
    """
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_message),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad"),
        ]
    )

    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=False)


def build_search_agent() -> AgentExecutor:
    return _build_tool_agent(
        tools=[web_search],
        system_message="You are a helpful assistant that searches the web using the provided tool.",
    )


def build_reader_agent() -> AgentExecutor:
    return _build_tool_agent(
        tools=[scrape_url],
        system_message=(
            "You are a helpful assistant that extracts URLs from text, scrapes them using the provided tool, "
            "and summarizes the key info with sources."
        ),
    )


# writer chain
writer_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant that writes research reports based on the following information: {research}"),
        (
            "human",
            """"Write a detailed research report on the topic below.
Topic: {topic}
     Research Gathered: {research}

     Structure the report as:
    - Introduction
    - Key Findings
    - Conclusion
    - Sources (list all the URLs found in the research)

     Be detailed, factual and professional.
    """,
        ),
    ]
)

writer_chain = writer_prompt | llm | StrOutputParser()

# Critic Chain
critic_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant that reviews research reports and gives feedback."),
        (
            "human",
            """Review the research report below and give it a score from 1-10 based on accuracy, depth and clarity. Then provide detailed feedback on how to improve it.
Report: {report}

     Respond in this format:
     Score: (1-10)
     Strengths: (list the strengths of the report)
     Areas for Improvement: (list specific areas where the report can be improved, such as missing information, lack of clarity, etc.)
    One line Verdict: ....
     """,
        ),
    ]
)

critic_chain = critic_prompt | llm | StrOutputParser()