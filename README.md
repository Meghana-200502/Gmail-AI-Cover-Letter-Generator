# Gmail – AI Cover Letter Generator

An AI-powered application that generates personalized job application cover letters using Groq AI and saves them as Gmail drafts through Composio MCP.

## Project Overview

The Gmail AI Cover Letter Generator helps users create professional, personalized cover letters based on their profile, skills, and job descriptions.

Users can review and edit the generated cover letter, download it, and save it directly as a Gmail draft without automatically sending an email.

## Features

- Enter personal and educational information.
- Provide skills and professional background.
- Enter company name and job title.
- Paste the job description.
- Generate personalized cover letters using Groq AI.
- Edit generated cover letters.
- Download cover letters as text files.
- Automatically generate email subjects.
- Create Gmail drafts using Composio MCP.
- Open the created Gmail draft.

## Technology Stack

- Python 3.12
- Streamlit
- Groq API
- Groq model: `openai/gpt-oss-120b`
- Composio
- Model Context Protocol (MCP)
- Gmail API
- HTTPX
- python-dotenv

## Project Structure

```text
Gmail-AI-Cover-Letter-Generator/
│
├── app.py
├── test_composio.py
├── README.md
├── .env
├── .gitignore
└── venv/
```

**Note:** `.env` and `venv/` must not be uploaded to GitHub.

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Gmail-AI-Cover-Letter-Generator
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install streamlit groq mcp httpx python-dotenv
```

## Environment Configuration

Create a `.env` file in the project root directory.

Add the following variables:

```env
GROQ_API_KEY=your_groq_api_key
COMPOSIO_CONSUMER_KEY=your_composio_consumer_key
COMPOSIO_MCP_URL=https://connect.composio.dev/mcp
```

Replace the placeholder values with your own credentials.

**Security:** Never upload `.env` or expose API credentials publicly.

## Running the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## How to Use

1. Enter your personal information.
2. Provide your education, profile and skills.
3. Enter the company name and job title.
4. Paste the job description.
5. Click Generate Cover Letter.
6. Review and edit the generated cover letter.
7. Download the cover letter if required.
8. Enter the Gmail recipient.
9. Click Create Gmail Draft.
10. Open Gmail to review your saved draft.

**Note:** The application creates Gmail drafts only. It does not automatically send emails.

## AI and MCP Integration

Groq AI generates personalized cover letters based on the candidate's information and job requirements.

Composio provides the Gmail integration through the Model Context Protocol (MCP), allowing the application to create email drafts.

## Security Considerations

- API credentials are stored in environment variables.
- `.env` is excluded through `.gitignore`.
- The application does not automatically send emails.
- Users can review and edit generated content before creating a draft.

## Project Status

The core application has been implemented and tested, including AI cover letter generation and Gmail draft creation.

## Author

Developed as part of the NxtWave MCP Mega Workshop.
