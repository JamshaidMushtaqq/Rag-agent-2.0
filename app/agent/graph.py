
from typing import TypedDict
from langgraph.graph import StateGraph, START, END


# 1. Define State
class AgentState(TypedDict):
    question: str
    answer: str


# 2. Create Node
def process_question(state: AgentState):

    question = state["question"]

    answer = f"You asked: {question}"

    return {
        "answer": answer
    }


# 3. Create Graph
graph_builder = StateGraph(AgentState)


# 4. Add Node
graph_builder.add_node(
    "process_question",
    process_question
)


# 5. Add Edges
graph_builder.add_edge(START, "process_question")
graph_builder.add_edge("process_question", END)


# 6. Compile Graph
agent = graph_builder.compile()


# 7. Test Workflow
if __name__ == "__main__":

    result = agent.invoke({
        "question": "What is Machine Learning?",
        "answer": ""
    })

    print("\nLangGraph Result:")
    print(result)
