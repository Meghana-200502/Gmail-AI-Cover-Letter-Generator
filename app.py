
import os
import json
import asyncio
import streamlit as st
import httpx

from dotenv import load_dotenv
from groq import Groq
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

# Load environment variables
load_dotenv(override=True)

st.set_page_config(
    page_title="AI Cover Letter Generator",
    page_icon="✉️",
    layout="wide"
)

st.title("✉️ Gmail AI Cover Letter Generator")
st.caption("Generate personalized cover letters and save them directly to Gmail.")

# API credentials
groq_api_key = st.secrets.get(
    "GROQ_API_KEY", os.getenv("GROQ_API_KEY")
)

mcp_url = st.secrets.get(
    "COMPOSIO_MCP_URL", os.getenv("COMPOSIO_MCP_URL")
)

composio_api_key = st.secrets.get(
    "COMPOSIO_CONSUMER_KEY", os.getenv("COMPOSIO_CONSUMER_KEY")
)

if not groq_api_key:
    st.error("Groq API key not found. Check your .env file.")
    st.stop()

# --------------------------------------------------
# GMAIL MCP FUNCTION
# --------------------------------------------------

async def create_gmail_draft(recipient, subject, body):

    headers = {
        "x-consumer-api-key": composio_api_key
    }

    async with httpx.AsyncClient(
        headers=headers,
        follow_redirects=True,
        timeout=60.0
    ) as http_client:

        async with streamable_http_client(
            mcp_url,
            http_client=http_client
        ) as (read_stream, write_stream):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                result = await session.call_tool(
                    "COMPOSIO_MULTI_EXECUTE_TOOL",
                    arguments={
                        "tools": [
                            {
                                "tool_slug": "GMAIL_CREATE_EMAIL_DRAFT",
                                "account": "gmail_spall-brooch",
                                "arguments": {
                                    "recipient_email": recipient,
                                    "subject": subject,
                                    "body": body,
                                    "include_signature": False
                                }
                            }
                        ],
                        "thought": "Save the generated cover letter as a Gmail draft.",
                        "sync_response_to_workbench": False,
                        "current_step": "CREATING_GMAIL_DRAFT",
                        "current_step_metric": "0/1 drafts",
                        "session_id": "knew"
                    }
                )

                for item in result.content:
                    if hasattr(item, "text"):
                        response_data = json.loads(item.text)

                        if not response_data.get("successful"):
                            raise Exception(
                                response_data.get("error", "Gmail draft creation failed.")
                            )

                        tool_results = response_data["data"]["results"]

                        if not tool_results:
                            raise Exception("No Gmail response received.")

                        tool_response = tool_results[0]["response"]

                        if not tool_response.get("successful"):
                            raise Exception(
                                tool_response.get("error", "Gmail draft creation failed.")
                            )

                        return tool_response["data"]

                raise Exception("No response received from Composio.")


# --------------------------------------------------
# CANDIDATE INFORMATION
# --------------------------------------------------

st.header("1. Your Profile")

name = st.text_input("Full Name")
email = st.text_input("Email Address")

profile = st.text_area(
    "About Yourself",
    placeholder="Describe your education, background and experience...",
    height=120
)

skills = st.text_area(
    "Your Skills",
    placeholder="Python, Java, Machine Learning, SQL..."
)

# --------------------------------------------------
# JOB INFORMATION
# --------------------------------------------------

st.header("2. Job Details")

company = st.text_input("Company Name")
job_title = st.text_input("Job Title")

job_description = st.text_area(
    "Paste the Job Description",
    height=200,
    placeholder="Paste the complete job description here..."
)

# --------------------------------------------------
# GENERATE COVER LETTER
# --------------------------------------------------

if st.button("✨ Generate Cover Letter", type="primary"):

    if not all([
        name,
        profile,
        skills,
        company,
        job_title,
        job_description
    ]):
        st.warning("Please fill in all required fields.")

    else:
        try:
            with st.spinner("Groq AI is writing your cover letter..."):

                client = Groq(api_key=groq_api_key)

                prompt = f"""
                Write a personalized, professional job application
                cover letter using the following information.

                CANDIDATE:
                Name: {name}
                Email: {email}
                Profile: {profile}
                Skills: {skills}

                JOB:
                Company: {company}
                Position: {job_title}

                JOB DESCRIPTION:
                {job_description}

                Instructions:
                1. Address the requirements of the job.
                2. Connect actual candidate skills to the role.
                3. Use a professional and natural tone.
                4. Do not invent qualifications or experience.
                5. Do not invent company facts.
                6. Keep the letter concise, approximately 300 words.
                7. Include an appropriate greeting and closing.
                8. Return only the cover letter.
                """

                response = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert professional cover letter writer."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    max_completion_tokens=1500
                )

                st.session_state["cover_letter"] = (
                    response.choices[0].message.content
                )

                st.session_state["draft_recipient"] = email
                st.session_state["draft_company"] = company
                st.session_state["draft_job"] = job_title

                st.success("Cover letter generated successfully!")

        except Exception as e:
            st.error(f"Generation failed: {e}")


# --------------------------------------------------
# REVIEW, DOWNLOAD AND GMAIL DRAFT
# --------------------------------------------------

if "cover_letter" in st.session_state:

    st.header("3. Review and Edit Your Cover Letter")

    edited_letter = st.text_area(
        "Your Cover Letter",
        value=st.session_state["cover_letter"],
        height=400,
        key="edited_letter"
    )

    st.download_button(
        "⬇️ Download Cover Letter",
        data=edited_letter,
        file_name="cover_letter.txt",
        mime="text/plain"
    )

    st.divider()

    st.header("4. Save to Gmail")

    st.write(
        "Save your reviewed cover letter as a Gmail draft. "
        "The email will not be sent automatically."
    )

    recipient = st.text_input(
        "Gmail Recipient",
        value=st.session_state.get("draft_recipient", ""),
        key="gmail_recipient"
    )

    subject = st.text_input(
        "Email Subject",
        value=(
            f"Application for {st.session_state.get('draft_job', '')} "
            f"at {st.session_state.get('draft_company', '')}"
        ),
        key="gmail_subject"
    )

    if st.button("📧 Create Gmail Draft", type="primary"):

        if not mcp_url or not composio_api_key:
            st.error("Composio credentials are missing from your .env file.")

        elif not recipient or "@" not in recipient:
            st.warning("Please enter a valid recipient email address.")

        elif not subject.strip() or not edited_letter.strip():
            st.warning("Subject and cover letter cannot be empty.")

        else:
            try:
                with st.spinner("Creating your Gmail draft..."):

                    draft = asyncio.run(
                        create_gmail_draft(
                            recipient,
                            subject,
                            edited_letter
                        )
                    )

                st.success("Gmail draft created successfully!")

                draft_url = draft.get("display_url")

                if draft_url:
                    st.link_button(
                        "Open Gmail Draft",
                        draft_url
                    )

                st.caption(
                    f"Draft ID: {draft.get('id', 'Created')}"
                )

            except Exception as e:
                st.error(f"Gmail draft creation failed: {e}")

st.divider()

st.caption("Powered by Groq AI | Composio MCP | Gmail")
