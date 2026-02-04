import os
import asyncio

from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient

from agent.memory import get_db_pool, setup_checkpointer
from agent.tools import TOOLS
from agent.commands import clear_memory
from agent.prompts import SYSTEM_PROMPT


async def main():
    # Model/Agent config
    model = ChatOllama(
        model="hf.co/bartowski/Qwen2.5-14B-Instruct-1M-GGUF:Q5_K_S",
        validate_model_on_init=True,
        temperature=0.0,
        num_predict=4096,
    )

    db_pool = get_db_pool()

    async with db_pool:
        checkpointer = await setup_checkpointer(db_pool)

        client = MultiServerMCPClient(
            {
                "filesystem": {
                    "transport": "stdio",  # Local subprocess communication
                    "command": "docker",
                    "args": [
                        "run",
                        "-i",
                        "--rm",
                        "--mount",
                        "type=bind,src=/home/wolfingten/projects/local_agent,dst=/projects",
                        "mcp/files",
                        # MCP arguments
                        "--workdir",
                        "/projects",
                        # Debug level
                        "-v",
                    ],
                    "env": {
                        # Add locally defined hosts to subprocess env
                        "DOCKER_HOST": os.environ.get("DOCKER_HOST", ""),
                    },
                },
            }
        )

        tools = await client.get_tools()

        agent = create_agent(
            model,
            tools=tools,
            system_prompt=SYSTEM_PROMPT,
            checkpointer=checkpointer,
            # debug=True,
        )

        print(agent.get_graph().nodes.keys())

        # Chat loop
        verbose = False
        while True:
            user_prompt = input("User:\t")

            config = {"configurable": {"thread_id": "1"}}

            state = {
                "messages": [
                    {
                        "role": "user",
                        "content": user_prompt,
                    }
                ]
            }

            # Process !commands
            if user_prompt.startswith("!"):
                cmd_name = user_prompt[1:].lower()
                if cmd_name in ["exit", "quit", "q"]:
                    break
                elif cmd_name == "verbose":
                    verbose = not verbose
                    print(f"System: Verbose set to {verbose}")
                elif cmd_name == "clear":
                    state = clear_memory()
                    await agent.aupdate_state(config, state, as_node="__start__")
                    print("System: Memory cleared")
            else:
                print("Agent:\t", end="", flush=True)
                async for namespace, (token, metadata) in agent.astream(
                    state,
                    config,
                    stream_mode="messages",
                    subgraphs=True,
                ):
                    # Testing
                    if verbose:
                        print(namespace)
                        print(metadata)
                        print(token)
                    else:
                        print(token.content, end="", flush=True)
                print("\n")


if __name__ == "__main__":
    asyncio.run(main())
