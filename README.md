# ShopAssist: Serverless AI Agent 🛒🤖

![AWS](https://img.shields.io/badge/AWS-Serverless-orange)
![AI](https://img.shields.io/badge/GenAI-Bedrock-green)
![Status](https://img.shields.io/badge/Status-Complete-blue)

## Project Overview
**ShopAssist** is a generative AI customer support agent capable of autonomous reasoning and tool use. Unlike standard chatbots, this agent can "break out" of the conversation to query a backend database for real-time order status, demonstrating the **Agentic Workflow** pattern.

It is built on a 100% serverless AWS architecture, ensuring high scalability and zero idle costs.

## Architecture

[Insert Architecture Diagram Here - See below for how to get this image]

**The Data Flow:**
1.  **User Interface:** A custom SPA (Single Page Application) sends HTTPS requests.
2.  **API Layer:** AWS Lambda Function URL receives the payload.
3.  **Orchestration (The Brain):** AWS Lambda (Python) manages the conversation state and invokes Amazon Bedrock (Claude 3).
4.  **Tool Execution:** The LLM detects when order data is needed and issues a "Tool Use" request.
5.  **Data Persistence:** Lambda queries Amazon DynamoDB to fetch the "Ground Truth" order details.

## Technical Stack
* **Compute:** AWS Lambda (Python 3.12)
* **AI Model:** Anthropic Claude 3 Sonnet (via Amazon Bedrock)
* **Database:** Amazon DynamoDB (NoSQL)
* **API:** Lambda Function URLs
* **Frontend:** HTML5/CSS3/Vanilla JS

## Key Features
* **Function Calling / Tool Use:** The AI determines *when* to call the database based on natural language context.
* **Serverless Infrastructure:** No EC2 management; scales to zero.
* **Secure Implementation:** Uses IAM Roles for least-privilege service-to-service authentication.

## How to Run Locally

1.  **Clone the Repo**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/shopassist-ai-agent.git](https://github.com/YOUR_USERNAME/shopassist-ai-agent.git)
    ```

2.  **Configure Frontend**
    * Open `frontend/index.html`.
    * Replace `YOUR_LAMBDA_FUNCTION_URL_HERE` with your deployed Lambda URL.
    * Open `index.html` in your browser.

## Sample Interaction
> **User:** "Where is order ORD-123?"
> **Agent:** (Queries DynamoDB internally) "Order ORD-123 is currently SHIPPED and contains Wireless Headphones."