# ADK Agent in Agent Engine with Agentspace Example (Google Mail)


**Here is the high-level example and summary for how to deploy an ADK Agent in Agent Engine while Agentspace uses an OAuth grant to search a user's email.**


![OAuth Example](./images/agentspace_oauth.gif)

## Google Disclaimer
This is not an officially supported Google product

---

## **1\. Create OAuth 2.0 Credentials**

First, you must create credentials for your application to handle authorization. This gives you the Client ID and Secret that Agentspace needs to know who is asking for permission.

* In the Google Cloud Console, navigate to **APIs & Services \> Credentials**.  
* Click **\+ CREATE CREDENTIALS** and select **OAuth client ID**.  
* Choose **Web application** as the type.  
* Under **Authorized redirect URIs**, add the specific URL required by Agentspace: https://vertexaisearch.cloud.google.com/oauth-redirect.  
* Securely copy the generated **Client ID** and **Client Secret**.

---

## **2\. Create the Authorization ID**

Next, register the OAuth credentials with Agentspace so it can request user consent.

* **Example curl command**:  

```shell
export PROJECT_ID=
export OAUTH_CLIENT_ID=
export OAUTH_CLIENT_SECRET=
export AUTH_ID=

# Create Authorization
curl -X POST \
-H "Authorization: Bearer $(gcloud auth print-access-token)" \
-H "Content-Type: application/json" \
-H "X-Goog-User-Project: $PROJECT_ID" \
"https://us-discoveryengine.googleapis.com/v1alpha/projects/$PROJECT_ID/locations/us/authorizations?authorizationId=$AUTH_ID" \
-d @- <<EOF
{
  "name": "projects/$PROJECT_ID/locations/global/authorizations/$AUTH_ID",
  "serverSideOauth2": {
    "clientId": "${OAUTH_CLIENT_ID}",
    "clientSecret": "${OAUTH_CLIENT_SECRET}",
    "authorizationUri": "https://accounts.google.com/o/oauth2/v2/auth?client_id=$OAUTH_CLIENT_ID&scope=https%3A%2F%2Fmail.google.com%2F&include_granted_scopes=true&response_type=code&access_type=offline&prompt=consent",
    "tokenUri": "https://oauth2.googleapis.com/token"
  }
}
EOF

#Replace AUTH_ID in code
sed -i '' "s/###REPLACE_AUTH_ID###/$AUTH_ID/g" email_agent/tools/email_tools.py

```

  *   
    **PROJECT\_ID**: Your Google Cloud project ID (e.g., genai-12345).  
  * **AUTH\_ID**: A new, unique ID you create for this authorization (e.g., adk_agentspace_email).  
  * **OAUTH\_CLIENT\_ID**: The Client ID you generated in Step 1\.  
  * **OAUTH\_CLIENT\_SECRET**: The Client Secret you generated in Step 1\.

---

## **3\. Verify Authorization ID was created**

* **Verify Authorization**: Before registering, confirm the resource was created with a GET request.  
```shell
curl -X GET -H "Authorization: Bearer $(gcloud auth print-access-token)" \
"https://us-discoveryengine.googleapis.com/v1alpha/projects/$PROJECT_ID/locations/us/authorizations/$AUTH_ID"

```
  *   
    **PROJECT\_ID**: Your Google Cloud project ID.  
  * **AUTH\_ID**: The unique ID for the authorization resource you are checking.

---

## **4\. Deploy Your Agent to Agent Engine**

Deploy your agent's Python code using the Vertex AI SDK. This packages your logic and tools into a scalable, serverless environment.
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 deploy.py
```

* **Example deploy.py script**:  

```python
import os
from dotenv import load_dotenv
import vertexai
from vertexai.preview import agent_engines
from email_agent import root_agent

load_dotenv()
vertexai.init(
    project=os.getenv("PROJECT_ID"),
    location=os.getenv("LOCATION"),
    staging_bucket=os.getenv("STAGING_BUCKET")
)

remote_agent = agent_engines.create(
    root_agent,
    display_name="Email Assistant Agent",
    requirements=["google-adk", "httpx", "python-dotenv"]
)

print(f"Deployed Agent. Reasoning Engine: {remote_agent.name}")

```

*   
  This script reads the following variables from your .env file:  
  * **PROJECT\_ID**: Your Google Cloud project ID.  
  * **LOCATION**: The GCP region for deployment (e.g., us-central1).  
  * **STAGING\_BUCKET**: The URI of your GCS bucket for staging files (e.g., gs://your-bucket-name).  
* After you deploy the agent, take note of the deployed agent’s full resource name

---

## **5\. Register the Agent with Agentspace**

Finally, link your deployed code and authorization ID to an agent when registering your agent with Agentspace.

You'll need the REASONING_ENGINE_RESOURCE_NAME that was output from the deployment above, if you failed to capture it, this command should store it successfully.

```shell
REASONING_ENGINE_RESOURCE_NAME=$(curl -s -X GET -H "Authorization: Bearer $(gcloud auth print-access-token)" \
-H "Content-Type: application/json" \
-H "X-Goog-User-Project: $PROJECT_ID" \
"https://aiplatform.googleapis.com/v1/projects/$PROJECT_ID/locations/$LOCATION/reasoningEngines" | jq -r '.reasoningEngines | map(select(.displayName == "Email Assistant Agent")) | max_by(.createTime) | .name')
```

* **Example curl command**:  

```shell
export APP_ID=
export REASONING_ENGINE_RESOURCE_NAME=
export AUTHORIZATION_RESOURCE_NAME=
export TOOL_NAME="email_assistant"
export TOOL_DESCRIPTION="An agent that can read your emails."

curl -X POST \
-H "Authorization: Bearer $(gcloud auth print-access-token)" \
-H "Content-Type: application/json" \
-H "X-Goog-User-Project: $PROJECT_ID" \
"https://us-discoveryengine.googleapis.com/v1alpha/projects/$PROJECT_ID/locations/us/collections/default_collection/engines/$APP_ID/assistants/default_assistant/agents" \
-d @- <<EOF
{
  "displayName": "${TOOL_NAME}",
  "description": "${TOOL_DESCRIPTION}",
  "authorization_config": {
    "tool_authorizations": [
      "${AUTHORIZATION_RESOURCE_NAME}"
    ]
  },
  "adk_agent_definition": {
    "tool_settings": {
      "tool_description": "${TOOL_DESCRIPTION}"
    },    
    "provisioned_reasoning_engine": {
      "reasoning_engine": "${REASONING_ENGINE_RESOURCE_NAME}"
    }
  }
}
EOF

```

  * **APP\_ID**: The ID of your Agentspace application (e.g., agentspace-us_1234567898765).  
  * **REASONING\_ENGINE\_RESOURCE\_NAME**: The full resource name output by the deploy.py script (e.g., projects/123456789876/locations/us/reasoningEngines/1234567898765432123).  
  * **AUTHORIZATION\_RESOURCE\_NAME**: The full resource name of the authorization you created in Step 2 (e.g., projects/123456789876/locations/us/authorizations/$AUTH_ID).

---

## **6\. Verify Agent is registered with Agentspace**

* **List Agents**: After registration, see a list of all deployed agents.  
```shell

curl -X GET -H "Authorization: Bearer $(gcloud auth print-access-token)" \
"https://us-discoveryengine.googleapis.com/v1alpha/projects/$PROJECT_ID/locations/us/collections/default_collection/engines/$APP_ID/assistants/default_assistant/agents"

```
## Clean-up

```shell
AGENT_ID=$(curl -s -X GET \
-H "Authorization: Bearer $(gcloud auth print-access-token)" \
-H "Content-Type: application/json" \
-H "X-Goog-User-Project: $PROJECT_ID" \
"https://us-discoveryengine.googleapis.com/v1alpha/projects/$PROJECT_ID/locations/us/collections/default_collection/engines/$APP_ID/assistants/default_assistant/agents/" | jq -r --arg toolName "$TOOL_NAME"  '.agents[] | select(.displayName == $toolName) | .name')

curl -X DELETE \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  -H "X-Goog-User-Project: $PROJECT_ID" \
  "https://us-discoveryengine.googleapis.com/v1alpha/$AGENT_ID"

curl -X DELETE \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  -H "X-Goog-User-Project: $PROJECT_ID" \
  "https://us-discoveryengine.googleapis.com/v1alpha/projects/$PROJECT_ID/locations/us/authorizations/$AUTH_ID"

curl -X DELETE \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  -H "X-Goog-User-Project: $PROJECT_ID" \
  "https://aiplatform.googleapis.com/v1/$REASONING_ENGINE_RESOURCE_NAME"
```