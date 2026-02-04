from langchain.messages import RemoveMessage, SystemMessage
from langgraph.graph.message import REMOVE_ALL_MESSAGES


def clear_memory():
    return {
        "messages": [
            RemoveMessage(id=REMOVE_ALL_MESSAGES),
        ]
    }


def delete_db():
    """Not implemented"""
    pass
