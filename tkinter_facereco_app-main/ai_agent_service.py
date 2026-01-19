"""
AI Agent Service
Generates safety reports using LangGraph and Ollama
Adapted from models_and_agent/agent_graph.py
"""

from typing import List, Dict, TypedDict
import ollama
from langgraph.graph import StateGraph, END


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

    # Build text list of violations with more details
    lines = []
    violation_counts = {}
    severity_counts = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
    
    for v in violations:
        v_type = v.get('type', 'UNKNOWN')
        severity = v.get('severity', 'UNKNOWN')
        
        line = (
            f"- Camera {v.get('camera_id', 'N/A')}, Frame {v.get('frame_id', 'N/A')}: "
            f"{v_type} ({severity}) - {v.get('description', '')}"
        )
        lines.append(line)
        
        violation_counts[v_type] = violation_counts.get(v_type, 0) + 1
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
    violations_text = "\n".join(lines)
    
    # Calculate safety score (0-100)
    total_violations = len(violations)
    high_count = severity_counts.get('HIGH', 0)
    medium_count = severity_counts.get('MEDIUM', 0)
    low_count = severity_counts.get('LOW', 0)
    
    # Simple scoring: penalize more for high severity
    penalty = (high_count * 10) + (medium_count * 5) + (low_count * 2)
    safety_score = max(0, min(100, 100 - penalty))

    prompt = f"""
You are an experienced AI factory safety officer analyzing workplace safety data.

VIOLATION DATA:
Total Violations: {total_violations}
- HIGH Severity: {high_count}
- MEDIUM Severity: {medium_count}
- LOW Severity: {low_count}

By Type:
{chr(10).join([f'- {vt}: {count}' for vt, count in violation_counts.items()])}

Full Details:
{violations_text}

Your task: Generate a comprehensive safety report with the following sections:

1. EXECUTIVE SUMMARY (2-3 sentences)
   - Overall safety status
   - Most critical issues

2. RISK ASSESSMENT
   - Identify top 3 most dangerous violations
   - Explain potential consequences

3. RECOMMENDATIONS (5-7 specific actions)
   - Prioritized by impact
   - Include responsible parties (e.g., "Safety Manager", "Floor Supervisors")
   - Be specific and actionable

4. NEXT STEPS
   - Immediate actions (within 24h)
   - Short-term improvements (1 week)
   - Long-term strategies (1 month+)

Keep the report professional, clear, and actionable. Use bullet points where appropriate.
"""

    print("[AI Agent] Calling Ollama model...")

    try:
        response = ollama.chat(
            model="llama3.2:3b",  # Make sure this model is installed
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert factory safety analyst with 15+ years of experience in workplace safety and compliance.",
                },
                {"role": "user", "content": prompt},
            ],
            stream=False,
        )
        summary = response["message"]["content"].strip()
        
        # Prepend safety score
        summary = f"🔒 **SAFETY SCORE: {safety_score}/100**\n\n" + summary
        
    except Exception as e:
        print(f"[AI Agent] Ollama error: {e}")
        summary = (
            "Could not generate AI summary. "
            "Please make sure Ollama is running and the model 'llama3.2:3b' is installed.\n"
            f"Error: {str(e)}"
        )

    state["summary"] = summary
    return state


# Build the graph
graph_builder = StateGraph(AgentState)
graph_builder.add_node("summarize", summarize_node)
graph_builder.set_entry_point("summarize")
graph_builder.add_edge("summarize", END)

graph = graph_builder.compile()


def generate_safety_report(violations: List[Dict]) -> str:
    """
    Generate AI safety report from violations
    
    Args:
        violations: List of violation dictionaries
        
    Returns:
        AI-generated safety report text
    """
    if not violations:
        return "No violations to report."
    
    initial_state: AgentState = {"violations": violations, "summary": ""}
    final_state = graph.invoke(initial_state)
    return final_state["summary"]


def check_ollama_availability() -> bool:
    """Check if Ollama is available"""
    try:
        ollama.list()
        return True
    except Exception as e:
        print(f"[AI Agent] Ollama not available: {e}")
        return False


def get_fallback_report(violations: List[Dict]) -> str:
    """Generate a simple rule-based report when Ollama is not available"""
    if not violations:
        return "No safety violations detected."
    
    violation_counts = {}
    severity_counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    
    for v in violations:
        v_type = v.get("type", "UNKNOWN")
        severity = v.get("severity", "MEDIUM")
        
        violation_counts[v_type] = violation_counts.get(v_type, 0) + 1
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    report = "# Factory Safety Report\n\n"
    report += "## Summary\n"
    report += f"Total violations detected: {len(violations)}\n\n"
    
    report += "## Violations by Type\n"
    for v_type, count in sorted(violation_counts.items(), key=lambda x: x[1], reverse=True):
        report += f"- {v_type}: {count}\n"
    
    report += "\n## Severity Breakdown\n"
    for severity in ["HIGH", "MEDIUM", "LOW"]:
        count = severity_counts.get(severity, 0)
        if count > 0:
            report += f"- {severity}: {count}\n"
    
    report += "\n## Recommendations\n"
    report += "1. Address all HIGH severity violations immediately\n"
    report += "2. Review and improve PPE distribution and usage policies\n"
    report += "3. Conduct safety training for all workers\n"
    report += "4. Implement regular safety audits\n"
    report += "5. Investigate root causes of recurring violations\n"
    
    return report
