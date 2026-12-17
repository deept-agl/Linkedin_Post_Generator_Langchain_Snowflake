# LangChain in Snowflake: an AI LinkedIn post generator with ChatSnowflake and Streamlit

**A small Streamlit in Snowflake app that writes on-brand LinkedIn posts for each new YouTube build video. It uses LangChain's `ChatSnowflake` (Cortex `mistral-large2`) with a fixed prompt template, so every post follows the same structure and hashtags.** A simple, real example of LangChain running inside Snowflake.

---

## What this project does

Every Friday DeeptiBuilds publishes a build video with a "TGIB: Thank God It's Build Day" LinkedIn post. Writing the same structure by hand each week is slow and drifts.

- A LangChain `PromptTemplate` holds the post rules: the fixed TGIB hook, the structure, and the fixed hashtags.
- `TGIB_TEMPLATE | ChatSnowflake(model="mistral-large2")` is the whole chain. The LLM runs in Snowflake Cortex using the app's session, so no API keys.
- The form takes a video title, topic, YouTube link, key technologies and a tone (energetic, professional, casual or technical). Click **Generate**, then **Regenerate** for another version.

Change the template text in `streamlit_app.py` to make it your own.

## Architecture

```mermaid
flowchart LR
    U["Form: title · topic · link<br/>technologies · tone"] --> PT["LangChain PromptTemplate<br/>TGIB rules + hashtags"]
    PT --> LLM{{"ChatSnowflake<br/>Cortex mistral-large2"}}
    LLM --> OUT["LinkedIn post<br/>copy · regenerate"]
    subgraph SiS["Streamlit in Snowflake (container runtime)"]
        U; PT; LLM; OUT
    end
    PYPI["PyPI via external access integration<br/>langchain-core · langchain-snowflake"] -.-> SiS
```

## Prerequisites

- A Snowflake account with Cortex `mistral-large2` (or cross-region inference on).
- Streamlit in Snowflake on a **container runtime** (`run_mode: SpcsOnly`, compute pool `SYSTEM_COMPUTE_POOL_CPU`).
- An external access integration to PyPI, because the app installs `langchain-core` and `langchain-snowflake` (see `dev/pypi_eai.sql`).

## Setup and run

```bash
git clone https://github.com/deept-agl/Linkedin_Post_Generator_Langchain_Snowflake.git
cd Linkedin_Post_Generator_Langchain_Snowflake
```

| # | Step | What happens |
|---|---|---|
| 1 | Run the first statement in `dev/pypi_eai.sql` as `ACCOUNTADMIN` | Creates `pypi_access_integration` using Snowflake's built-in `snowflake.external_access.pypi_rule`. |
| 2 | Edit `snowflake.yml` | Set `identifier.database` / `schema` (default `PERSONAL.DETAILS`) and `query_warehouse` (default `COMPUTE_WH`) to objects you own. |
| 3 | `snow streamlit deploy` (Snowflake CLI) | Deploys `streamlit_app.py`, `pyproject.toml` and `.streamlit/config.toml` with the integration attached. Or create the app in Snowsight Workspaces and attach the integration in app settings. |
| 4 | If you created the app in Snowsight | Run the `ALTER STREAMLIT ... SET EXTERNAL_ACCESS_INTEGRATIONS` line from `dev/pypi_eai.sql`, with your app's name instead of the one in the file. |

## Expected output

A ready-to-paste post that starts with "🚀 TGIB — Thank God It's Build Day!", explains the build in a few short lines, includes your video link, and ends with the fixed hashtags. Each **Regenerate** gives a different wording with the same structure.

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: langchain_snowflake` | The app can't reach PyPI. Attach `pypi_access_integration` to the app and restart it. |
| App falls back to the default Streamlit version | Same cause: no external access. |
| Model not available | Change `model=` in `streamlit_app.py` to a Cortex model in your region, or enable cross-region inference. |

## Cleanup

Drop the app (`DROP STREAMLIT <db>.<schema>.LINKEDIN_POST_LANGCHAIN;`) and, if nothing else uses it, `DROP INTEGRATION pypi_access_integration;`.

## What you'll learn

- Running LangChain inside Snowflake with `langchain-snowflake`
- Prompt templates that enforce a brand structure
- Streamlit in Snowflake on container runtime with PyPI packages
## More from DeeptiBuilds

I build real Snowflake, data engineering and Gen AI projects every week and share the code here.

[![YouTube](https://img.shields.io/badge/YouTube-@DeeptiBuilds-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@DeeptiBuilds)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Deepti%20Agrawal-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/deeptiagrawal29)
[![Medium](https://img.shields.io/badge/Medium-Articles-000000?style=for-the-badge&logo=medium&logoColor=white)](https://medium.com/@deepti.agl2912)

If this helped, a ⭐ on the repo helps other people find it.
