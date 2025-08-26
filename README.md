# Ajovarma Bot

This project is a serverless application that automatically checks for available driving test appointments at Ajovarma and sends notifications to a Telegram chat.

## How It Works

The core of the project is an AWS Lambda function written in Python. This function is triggered on a schedule by an Amazon EventBridge rule (running every hour by default). When triggered, the Lambda function uses the Ajovarma API for available appointments and sends a formatted message to a specified Telegram chat.

The infrastructure for this application is managed using the AWS Cloud Development Kit (CDK).

## Prerequisites

- A Telegram bot and its token
- A Telegram chat ID
- Update SUPPORTED_STATIONS in handler.py to include the driving station you're interested in. By default it's Tammisaari, which, according to official statistics, is the nearest town to Helsinki with the highest success rate on the first try (71% against 41% in Helsinki).

## Setup and Deployment

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/ajovarma/ajovarma-bot.git
    cd ajovarma-bot
    ```

2.  **Install dependencies:**
    This project has two sets of dependencies: one for the CDK and one for the Lambda function.

    - **CDK dependencies:**
      ```bash
      npm install
      ```
    - **Lambda dependencies:**
      The Python dependencies are listed in `lambda/requirements.txt` and will be automatically bundled and installed during the CDK deployment.

3.  **Configure environment variables:**
    Create a `.env` file in the root of the project by copying the example file:
    ```bash
    cp .env.example .env
    ```
    Then, edit the `.env` file and add your specific credentials:
    ```
    TELEGRAM_BOT_TOKEN="your_telegram_bot_token"
    TELEGRAM_CHAT_ID="your_telegram_chat_id"
    # Extract from requests sent by browser when logged in to Ajovarma
    UNIVERSAL_TOKEN="your_ajovarma_universal_token"
    ```

4.  **Deploy the stack:**
    Use the AWS CDK to deploy the application:
    ```bash
    npx cdk deploy
    ```
    The CDK will provision the necessary AWS resources, including the Lambda function and the EventBridge rule. After a successful deployment, the bot will start checking for appointments automatically.

## Local Development with SAM

This project includes scripts for local development and testing using the AWS Serverless Application Model (SAM):

- **`npm run sam:env:ajovarma`**
  Converts the `.env` file into a JSON file (`lambda/sam-env.json`) for SAM local testing. Run this whenever you update the `.env` file.

- **`npm run sam:local:build:ajovarma`**
  Builds the Lambda function locally in a Docker container, creating a `.aws-sam` directory with the build artifacts.

- **`npm run sam:local:invoke:ajovarma`**
  Invokes the Lambda function locally, using environment vars from `lambda/sam-env.json` and the built artifacts. Useful for end-to-end local tests.

## Making Changes

- To change the AWS infrastructure, edit `cdk/lib/cdk-stack.ts`.
- To adjust the Lambda business logic, edit `lambda/handler.py`.
- After making changes, redeploy using:
  ```bash
  npx cdk deploy
  ```
