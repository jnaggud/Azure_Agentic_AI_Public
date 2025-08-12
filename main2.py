# main.py

from autogen import AssistantAgent, UserProxyAgent
from db_tools import find_consultants_by_skill
import os
import redis
import json
import time

# --- LLM Configuration ---
config_list = [{
    "model": "gpt-4",
    "api_key": os.getenv("OPENAI_API_KEY")
}]

# --- Redis Configuration ---
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REQUEST_STREAM = "staffing_requests"
RESULT_STREAM = "staffing_results"

# Connect to Redis
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)
print(f"Connected to Redis at {REDIS_HOST}:{REDIS_PORT}")

# --- Tool Functions ---
def publish_staffing_result(request_id: str, result: str):
    """
    Publishes the result of a staffing request back to the Redis event bus.
    Args:
        request_id (str): The unique ID of the original request.
        result (str): The JSON string containing the findings.
    """
    payload = {
        "request_id": request_id,
        "result": result,
        "timestamp": time.time()
    }
    redis_client.xadd(RESULT_STREAM, payload)
    return f"Successfully published result for request {request_id} to the '{RESULT_STREAM}' stream."

# 1. Define the Agents
assistant = AssistantAgent(
    name="StaffingAssistant",
    llm_config={
        "config_list": config_list,
        "temperature": 0,
        "tools": [ # Modern way to register tools for the Assistant
            {
                "type": "function",
                "function": {
                    "name": "find_consultants_by_skill",
                    "description": "Search the company database for consultants who have a specific skill.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "skill": {
                                "type": "string",
                                "description": "The skill to search for (e.g., 'Python', 'Azure')."
                            }
                        },
                        "required": ["skill"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "publish_staffing_result",
                    "description": "Publish the final result of the staffing search back to the event bus.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "request_id": {
                                "type": "string",
                                "description": "The unique ID of the original request."
                            },
                            "result": {
                                "type": "string",
                                "description": "The JSON string containing the findings."
                            }
                        },
                        "required": ["request_id", "result"]
                    }
                }
            }
        ]
    },
    system_message="You are a helpful staffing assistant. Your job is to find consultants with specific skills by using the available tools. After finding the results, you MUST use the 'publish_staffing_result' tool to send the outcome back to the event bus. Finally, terminate the conversation."
)

user_proxy = UserProxyAgent(
    name="UserProxy",
    human_input_mode="NEVER",
    max_consecutive_auto_reply=8,
    is_termination_msg=lambda x: "TERMINATE" in x.get("content", "").rstrip(),
    code_execution_config={
        "work_dir": "coding",
        "use_docker": False,
    },
    # The UserProxyAgent needs to know which functions it can execute.
    function_map={
        "find_consultants_by_skill": find_consultants_by_skill,
        "publish_staffing_result": publish_staffing_result
    }
)

# 2. Main Application Loop
def main_loop():
    print(f"Listening for requests on Redis stream '{REQUEST_STREAM}'...")
    consumer_group = "staffing_agent_group"
    consumer_name = f"agent_instance_{os.getpid()}"

    try:
        redis_client.xgroup_create(REQUEST_STREAM, consumer_group, id='0', mkstream=True)
    except redis.exceptions.ResponseError as e:
        if "already exists" in str(e):
            print(f"Consumer group '{consumer_group}' already exists.")
        else:
            raise

    while True:
        try:
            messages = redis_client.xreadgroup(
                groupname=consumer_group,
                consumername=consumer_name,
                streams={REQUEST_STREAM: '>'},
                count=1,
                block=5000
            )

            if not messages:
                continue

            for stream, message_list in messages:
                for message_id, data in message_list:
                    print(f"\n--- Received new request | ID: {message_id} ---")
                    skill_to_find = data.get('skill')
                    if not skill_to_find:
                        print("Message missing 'skill' field. Skipping.")
                        redis_client.xack(REQUEST_STREAM, consumer_group, message_id)
                        continue
                    
                    initial_request = f"Find consultants with skill '{skill_to_find}' and publish the result using request ID '{message_id}'."

                    user_proxy.initiate_chat(
                        assistant,
                        message=initial_request
                    )

                    redis_client.xack(REQUEST_STREAM, consumer_group, message_id)
                    print(f"--- Finished processing request ID: {message_id} ---")

        except Exception as e:
            print(f"An error occurred in the main loop: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main_loop()
