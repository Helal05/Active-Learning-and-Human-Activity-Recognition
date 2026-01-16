# agent_graph.py
from typing import List, Dict, TypedDict

import ollama
from langgraph.graph import StateGraph, END

from config import OLLAMA_MODEL
from logger import setup_logger

logger = setup_logger("AgentGraph")


class AgentState(TypedDict):
    violations: List[Dict]
    summary: str


def summarize_node(state: AgentState) -> AgentState:
    """
    LangGraph node: calls local LLM via Ollama to summarize violations.
    """
    violations = state.get("violations", [])

    if not violations:
        state["summary"] = "No safety violations were detected in the processed frames."
        return state

    # Build text list of violations
    lines = []
    for v in violations:
        line = (
            f"- Frame {v.get('frame_id')}: {v.get('type')} "
            f"({v.get('severity')}) - {v.get('description')}"
        )
        lines.append(line)
    violations_text = "\n".join(lines)

    prompt = f"""
You are an AI factory safety officer.
You receive a list of detected safety violations (with frame id and severity).
Write a clear, short safety report in simple English suitable for an engineering graduation project.
Explain the violations and give 3–5 practical recommendations to improve safety.

Violations:
{violations_text}
"""

    logger.info(f"Calling local model '{OLLAMA_MODEL}' via Ollama...")

    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful factory safety analysis assistant.",
                },
                {"role": "user", "content": prompt},
            ],
            stream=False,
        )
        summary = response["message"]["content"].strip()
    except Exception as e:
        logger.error(f"Ollama error: {e}")
        summary = (
            "Could not generate AI summary. "
            "Please make sure Ollama is running and the model is installed "
            f"({OLLAMA_MODEL})."
        )

    state["summary"] = summary
    return state


# Build the graph
graph_builder = StateGraph(AgentState)
graph_builder.add_node("summarize", summarize_node)
graph_builder.set_entry_point("summarize")
graph_builder.add_edge("summarize", END)

graph = graph_builder.compile()


def run_safety_agent(violations: List[Dict]) -> str:
    """
    Function used by app.py / main.py to generate a safety report.
    """
    initial_state: AgentState = {"violations": violations, "summary": ""}
    final_state = graph.invoke(initial_state)
    return final_state["summary"]
