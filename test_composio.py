
import os
import asyncio
import httpx
import json

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

load_dotenv(override=True)

MCP_URL = os.getenv("COMPOSIO_MCP_URL")
API_KEY = os.getenv("COMPOSIO_CONSUMER_KEY")

async def main():
    headers = {"x-consumer-api-key": API_KEY}

    async with httpx.AsyncClient(
        headers=headers,
        follow_redirects=True,
        timeout=60.0
    ) as http_client:

        async with streamable_http_client(
            MCP_URL,
            http_client=http_client
        ) as (read_stream, write_stream):

            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()

                print("Creating a test Gmail draft...")

                result = await session.call_tool(
                    "COMPOSIO_MULTI_EXECUTE_TOOL",
                    arguments={
                        "tools": [
                            {
                                "tool_slug": "GMAIL_CREATE_EMAIL_DRAFT",
                                "account": "gmail_spall-brooch",
                                "arguments": {
                                    "recipient_email": "tmeghana805@gmail.com",
                                    "subject": "Test - AI Cover Letter Generator",
                                    "body": (
                                        "Hello,\n\n"
                                        "This is a test draft created by my "
                                        "AI Cover Letter Generator project.\n\n"
                                        "This email has NOT been sent."
                                    ),
                                    "include_signature": False
                                }
                            }
                        ],
                        "thought": "Testing Gmail draft creation for the cover letter application.",
                        "sync_response_to_workbench": False,
                        "current_step": "CREATING_TEST_DRAFT",
                        "current_step_metric": "0/1 drafts",
                        "session_id": "knew"
                    }
                )

                for item in result.content:
                    if hasattr(item, "text"):
                        print(item.text)
                    else:
                        print(item)

if __name__ == "__main__":
    asyncio.run(main())
