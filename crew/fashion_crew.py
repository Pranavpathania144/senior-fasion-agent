import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from tools.ecommerce_tool import EcommerceSearchTool
from crew.models import ShoppingAnalysisReport

load_dotenv()


def run_fashion_shopping_crew(item: str, size: str, max_budget: int, preference: str) -> ShoppingAnalysisReport:
    # Configure Gemini LLM via CrewAI
    llm = LLM(
        model="gemini/gemini-3.5-flash-lite",
        api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0.2,
    )

    search_tool = EcommerceSearchTool()
    full_query = f"{item} size {size} {preference}".strip()

    # Agent 1: Marketplace Scout
    scout_agent = Agent(
        role="Fashion Marketplace Scout",
        goal=f"Find the best matching '{full_query}' options across Amazon, Flipkart, Myntra, and Ajio under Rs {max_budget}.",
        backstory="You are a patient personal shopper who finds comfortable, well-reviewed clothing for senior citizens across Indian websites.",
        tools=[search_tool],
        llm=llm,
        verbose=True,
    )

    # Agent 2: Comparative Analyst
    analyst_agent = Agent(
        role="Senior-Friendly Comparative Analyst",
        goal="Compare all 4 platforms on price, rating, delivery speed, return ease, and Cash on Delivery (COD) availability.",
        backstory=(
            "You specialize in helping people aged 60+ shop safely. You know that easy returns, "
            "high ratings, and Cash on Delivery matter just as much as the lowest price."
        ),
        llm=llm,
        verbose=True,
    )

    # Agent 3: Payment & Checkout Guide
    payment_agent = Agent(
        role="Safe Payment & Checkout Assistant",
        goal="Recommend the single best option and create a simple, stress-free payment guide.",
        backstory=(
            "You speak in warm, clear, simple English with zero technical jargon. "
            "You guide seniors through checkout safely, emphasizing Cash on Delivery (COD) or UPI, "
            "and remind them never to share OTPs with anyone."
        ),
        llm=llm,
        verbose=True,
    )

    # Task 1: Search
    search_task = Task(
        description=(
            f"Use the Indian Fashion Marketplace Search tool to find '{full_query}' under Rs {max_budget} "
            "across Amazon, Flipkart, Myntra, and Ajio. Return all 4 platform findings clearly."
        ),
        expected_output="A list of 4 product options (one per platform) with price, rating, delivery, return policy, and URL.",
        agent=scout_agent,
    )

    # Task 2: Compare
    compare_task = Task(
        description=(
            "Analyze the 4 options found by the Scout. Ensure every platform has realistic numeric values for "
            "price_inr, rating (out of 5), delivery_days, return_policy, and cod_available. "
            "Pick the single best overall option for a 60+ buyer."
        ),
        expected_output="A structured comparison of all 4 platforms and the winning recommendation.",
        agent=analyst_agent,
        context=[search_task],
    )

    # Task 3: Final Report + Payment Steps (Structured Pydantic Output)
    payment_task = Task(
        description=(
            "Using the comparative analysis, produce the final ShoppingAnalysisReport. "
            "Write 'why_best_simple_english' in warm, simple language. "
            "Write 5 clear, easy-to-follow 'payment_guide_steps' for completing the order on the winning platform."
        ),
        expected_output="A valid ShoppingAnalysisReport JSON object.",
        agent=payment_agent,
        context=[compare_task],
        output_pydantic=ShoppingAnalysisReport,
    )

    crew = Crew(
        agents=[scout_agent, analyst_agent, payment_agent],
        tasks=[search_task, compare_task, payment_task],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff()
    return result.pydantic