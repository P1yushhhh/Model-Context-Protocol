import asyncio
from typing import final

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from mcp_use import MCPAgent, MCPClient
import os

async def run_memory_chat():
    """Run a  chat using MCPAgent's built-in conversation memory """
    #load environment variables
    load_dotenv()
    os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
    #confif file path
    config_file = 'mcp.json'

    print('Initializing Chat....')

    #Create MCP Client and agent with memory enabled
    client = MCPClient.from_config_file(config_file)
    llm = ChatOpenAI(model = 'gpt-4o-mini')

    #create agent with memory_enabled = true
    agent = MCPAgent(
        llm = llm,
        client = client,
        max_steps = 15,
        memory_enabled=True, #enabled built in memory
    )
    print("\n=== Interactive MCP Chat ===")
    print("Type 'exit' or 'quit' to end the chat")
    print("Type 'clear to clear the conversation history")
    print("============================================\n")

    try:
        #main chat loop
        while True:
            #get user input
            user_input = input("\nYou: ")

            #check for exit command
            if user_input.lower() in ['exit', 'quit']:
                print("Ending Conversation...")
                break

            #check for clear history command
            if user_input.lower() == "clear":
                print("Conversation history cleared")
                continue

            #get response from agent
            print("\nAssistant: ", end="", flush=True)

            try:
                #Run the agent with the user input (memory handling is automactic)
                response = await agent.run(user_input)
                print(response)

            except Exception as e:
                print(f"\nError: {e}")

    finally:
        #clean up
        if client and client.sessions:
            await client.close_all_sessions()

if __name__ == "__main__":
    asyncio.run(run_memory_chat())



