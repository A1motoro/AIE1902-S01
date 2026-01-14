import requests  # For sending HTTP requests to the LLM API
import json      # For handling JSON data serialization and deserialization

# -------------------------- Key Configuration (Replace with your information) --------------------------
API_KEY = "7afd5e4b2d034c7bb78f52bcae10a3c4.JQH7MaLmRaVnCLD5"  # Your Zhipu API Key, keep it confidential
MODEL_NAME = "glm-4"     # Model name: Zhipu commonly used models - glm-4 (latest version), glm-3-turbo (lightweight version)
PROMPT = "请介绍如何进行大模型的API调用"  # Your custom instruction to send to the LLM
# ------------------------------------------------------------------------------

# 1. Fixed Zhipu API request URL, no need to modify
url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

# 2. Construct request headers to carry API Key for authentication
headers = {
    "Content-Type": "application/json",  # Fixed data format: JSON
    "Authorization": f"Bearer {API_KEY}"  # Authentication format: "Bearer + space + API Key"
}

# 3. Construct request body to specify task and parameters for the model
data = {
    "model": MODEL_NAME,  # Select the target LLM model
    "messages": [         # Dialogue history: only one entry needed for single-round call
        {
            "role": "user",  # Role options: user, assistant, system
            "content": PROMPT  # Specific instruction content from the user
        }
    ],
    "temperature": 0.7,  # Randomness control (0~1): lower = more rigorous, higher = more creative (default: 0.7)
    "max_tokens": 512    # Maximum output length of the model (default: 512, adjustable, do not exceed model limit)
}

# 4. Send POST request to call the LLM API
response = requests.post(
    url=url,
    headers=headers,
    data=json.dumps(data),  # Convert Python dictionary to JSON string (required by API)
    timeout=30  # Timeout setting: 30 seconds to avoid infinite waiting due to network lag
)

# 5. Process response result and extract the model's answer
if response.status_code == 200:
    # Request succeeded: parse JSON response result
    result = response.json()
    # Extract model answer: key path - choices[0].message.content
    answer = result["choices"][0]["message"]["content"]
    print("Model Answer:")
    print(answer)
else:
    # Request failed: print error info for troubleshooting
    print(f"API Call Failed! Status Code: {response.status_code}")
    print(f"Error Info: {response.text}")