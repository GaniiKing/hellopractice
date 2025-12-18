import base64
from openai import OpenAI
import json
import os

API_KEY = os.getenv("SAMBA_API_KEY", "820a142f-8a02-4619-8034-b4c0ebc6f485")
MODEL_NAME = "Llama-4-Maverick-17B-128E-Instruct"

def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def generate_code(user_input: str = None, image_path: str = None):
    client = OpenAI(
        api_key=API_KEY,
        base_url="https://api.sambanova.ai/v1",
    )
    prompt = f"""
        You are a code generation assistant.
        1. Analyze the provided image (if any) to understand what it represents.
        2. Use the provided user request text (if any) to refine code generation.
        3. If no text is provided, generate the best possible code based solely on the image.

        OUTPUT FORMAT:
        Return ONLY valid JSON (no explanations outside JSON).
        The JSON must follow EXACTLY this schema:
        {{
            "initialcmds": ["list of shell commands before running the code"],
            "files": {{
                "// relative/path/to/file1.ext": {{
                    "description": "Brief explanation of what this file does",
                    "code": "Full source code for this file"
                }},
                "// relative/path/to/file2.ext": {{
                    "description": "Brief explanation of what this file does",
                    "code": "Full source code for this file"
                }},
                "// relative/path/to/file3.ext": {{
                    "description": "Brief explanation of what this file does",
                    "code": "Full source code for this file"
                }},...
            
            }},
            "finalcmds": ["list of shell commands to run the project"]
        }}

        Rules:
        - "initialcmds" and "finalcmds" can have multiple commands.
        - Each file must have its own "description" and "code".
        - Escape quotes in code so JSON stays valid.
        - Optimize code for clarity, performance, and best practices.
        - The output should only be in json format , no other text should lie outside the json value, not even the word json. 

        User text: {user_input if user_input else "No text provided"}
        {"Image provided for analysis." if bool(image_path) else "No image provided."}
        """
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt}
            ]
        }
    ]

    if image_path:
        image_base64 = encode_image(image_path)
        messages[0]["content"].append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{image_base64}"
            }
        })

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        top_p=0.3,
        temperature=0.2
    )

    raw_output = response.choices[0].message.content.strip()
    # Remove Markdown code fences if present
    if raw_output.startswith("```"):
        raw_output = raw_output.strip("`")
    # More precise:
    raw_output = raw_output.strip()
    if raw_output.startswith("```json"):
        raw_output = raw_output[len("```json"):].strip()
    elif raw_output.startswith("```"):
        raw_output = raw_output[len("```"):].strip()
    if raw_output.endswith("```"):
        raw_output = raw_output[:-3].strip()


    try:
        structured_output = json.loads(raw_output)
    except json.JSONDecodeError:
        print("⚠ Model did not return valid JSON. Raw output:")
        print(raw_output)
        return None

    return structured_output

if __name__ == "__main__":
    user_text = input("Enter your request (or press Enter to skip): ").strip() or None
    image_file = input("Enter image file path (or press Enter to skip): ").strip() or None
    if image_file and not os.path.exists(image_file):
        print("⚠ Image file not found, skipping image input.")
        image_file = None

    result = generate_code(user_text, image_file)

    if result:
        print(json.dumps(result, indent=4))