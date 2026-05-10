# file: /Users/mukeshsardiwal/Desktop/Learning-AI-Agents/Multi-Agent-Research-Pipeline/pipeline.py

from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain
from rich import print


def run_research_pipeline(topic: str) -> dict:
    state = {}

    # Step 1: Search Agent Working
    print("\n" + "=" * 20 + " Search Agent " + "=" * 20)
    print("Step 1: Search Agent is gathering information...")
    print("=" * 50)

    search_agent = build_search_agent()
    search_response = search_agent.invoke(
        {"input": f"Search the web for recent and reliable information on: {topic}. Return titles, URLs, and short snippets."}
    )
    state["search_results"] = search_response["output"]
    print(f"Search Agent Result:\n{state['search_results'][:1000]}...\n")

    # Step 2: Reader Agent Working
    print("\n" + "=" * 20 + " Reader Agent " + "=" * 20)
    print("Step 2: Reader Agent is extracting information from URLs...")
    print("=" * 50)

    reader_agent = build_reader_agent()
    reader_response = reader_agent.invoke(
        {
            "input": (
                "From the search results below:\n"
                "1) Extract all URLs\n"
                "2) Scrape each URL\n"
                "3) Return a concise bullet summary grouped by source, and include the source URL for each section\n\n"
                f"{state['search_results']}"
            )
        }
    )
    state["scraped_content"] = reader_response["output"]
    print(f"Reader Agent Result:\n{state['scraped_content'][:1000]}...\n")

    # Step 3: Writer Chain Working
    print("\n" + "=" * 20 + " Writer Chain " + "=" * 20)
    print("Step 3: Writer Chain is writing the research report...")
    print("=" * 50)

    research_combined = (
        f"Search Results:\n{state['search_results']}\n\n"
        f"Detailed Scraped Content:\n{state['scraped_content']}\n\n"
    )

    state["report"] = writer_chain.invoke({"topic": topic, "research": research_combined})
    print(f"Writer Chain Result:\n{state['report'][:1000]}...\n")

    # Step 4: Critic Chain Working
    print("\n" + "=" * 20 + " Critic Chain " + "=" * 20)
    print("Step 4: Critic Chain is reviewing the report...")
    print("=" * 50)

    state["feedback"] = critic_chain.invoke({"report": state["report"]})
    print(f"Critic Chain Result:\n{state['feedback'][:1000]}...\n")

    return state


if __name__ == "__main__":
    topic = input("Enter a research topic: ")
    final_state = run_research_pipeline(topic)
    print("\n" + "=" * 20 + " Final State " + "=" * 20)
    print(f"Final State:\n{final_state}")