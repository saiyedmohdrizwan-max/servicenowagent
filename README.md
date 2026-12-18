# ServiceNow AI Description Generator

A Streamlit web app that uses your LangChain `RunnableParallel` workflow to generate:
- A one-line ServiceNow ticket summary
- A detailed ServiceNow ticket description

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create `.streamlit/secrets.toml` using `.streamlit/secrets.toml.example` as a template. Add your real OpenAI API key and a strong app password. Do not commit this file to GitHub.
4. Start the app:

   ```bash
   streamlit run app.py
   ```

## Publish it as a URL with Streamlit Community Cloud

1. Create a GitHub repository and upload `app.py`, `requirements.txt`, and this README.
2. Do **not** upload `.env`, `.streamlit/secrets.toml`, or your API key.
3. Sign in to Streamlit Community Cloud and choose **Create app**.
4. Select your GitHub repository, branch, and `app.py` as the main file.
5. In the app's **Settings / Secrets** area, add:

   ```toml
   OPENAI_API_KEY = "your-real-openai-api-key"
   APP_PASSWORD = "a-long-unique-password"
   ```

6. Deploy. Streamlit will provide a URL such as `https://your-app-name.streamlit.app`.
7. Share the URL and the access password with the intended users through a separate, secure channel.

## Important security notes

- The app password is a basic shared-password gate, not individual user accounts. Anyone who has the password can use the app.
- The URL itself is not private. Do not treat an obscure URL as access control.
- Keep the OpenAI API key in Streamlit Secrets. Never put it in frontend code, GitHub, or a message to users.
- Each generation uses your OpenAI account and may incur API charges. Set usage limits/budgets in your OpenAI account and share the password only with trusted people.
- Do not paste sensitive employee, customer, or production incident data unless your organization's policies permit sending it to the configured AI provider.
- For stronger access control, use an identity provider or a hosting platform with individual authentication rather than a shared password.
