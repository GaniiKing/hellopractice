from flask import Flask, request, jsonify
from flask_cors import CORS
import json
from supabase import create_client, Client
from sambanova import SambaNova
client = SambaNova(
    api_key="8c52c8b5-5a97-4ac8-bcd9-a6bb1a0e4c7c",
    base_url="https://api.sambanova.ai/v1",
)

app = Flask(__name__)
CORS(app)
API_KEY = "8c52c8b5-5a97-4ac8-bcd9-a6bb1a0e4c7c"
MODEL_NAME = "Llama-4-Maverick-17B-128E-Instruct"
SUPABASE_URL = "https://mdslwxmtqcfwsrrrtwzk.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im1kc2x3eG10cWNmd3NycnJ0d3prIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM4ODY1MTcsImV4cCI6MjA2OTQ2MjUxN30.zyXM6lD3gHlCoWLvWuvJNeBxUQQMmeABJWdZ_1GT4Zg"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def save_to_supabase(userinput,useroutput,requesttype):
    data = {
        "user_input":userinput,
        "user_output":useroutput,
        "request_type":requesttype
    }
    try:
        response = supabase.table("userdata").insert(data).execute()
        return response.data
    except Exception as e:
        print(f"Error inserting into userdata: {e}")
        return None
def trim_input(input_text, max_lines=10, line_threshold=20):
    lines = input_text.strip().splitlines()
    if len(lines) > line_threshold:
        return "\n".join(lines[-max_lines:])  # last 20 lines
    return input_text


@app.route("/generatecode",methods = ["POST"])
def ask_samba():
    data = request.get_json()
    input_data = data.get("prompt_input", "")
    trimmed_input = trim_input(input_data)

    prompt = f"""
You are an AI coding assistant. A user will give you a natural language instruction related to code generation or file/directory creation.

Your task is to:
1. Generate the correct Python code for the instruction.
2. If the instruction involves creating a file or directory (e.g., "in a new file", "create file", "save as", "make a folder"), extract the name of that file or directory.
3. If the instruction involves checking a file or accessing an file by providing filename or filepath (e.g.,"get the function from a file","access the file","access the code in the file","access the data in the path"),extract the name of that file or directory.
4. If the user asks for running or executing the corressponding file the given file or the newly created file extract the filename along with it executable command to be run in a terminal according to the given instruction.Just the file name with its extension.
5. Always provide the file name if contained in the given instruction (eg., "sample.py" , "main.c").
6. If no file path or name is mentioned then take the file from previous data and do accordingly.Remeber to add the updated code along with previous one according to user specifications if user asks to remove then only generate the new code
7. Only provide the execute command if the user asks for execution.
8. dont give me any explanations other than in comments.
9. Respond strictly in this JSON format:

{{
"code": "<Python code you generate>",
"path": "<filename or directory name or 'not specified'>",
"check": "<filename or path to file name to be checked>"
"mainIns: "<main instruction if requestion according to the below logic explained>"
"execute":"<filename or path to be execute with it corresponding executable command.Only of user asks to execute>"
"filename": "<Return the given filename according to the given instruction eg(sample.py or data/sample.py)>"
}}

Examples:
---
Input: create a file called main.py that prints hello and execute it.
Output:
{{
"code": "print('hello')",
"path": "main.py",
"check": "None"
"execute":"python main.py"
"filename": "main.py"
}}

Input: generate a function to calculate factorial
Output:
{{
"code": "def factorial(n):\\n    return 1 if n == 0 else n * factorial(n-1)",
"path": "not specified",
"check": "None"
"execute":"None"
"filename": "None"
}}

Input: make a directory called data
Output:
{{
"code": "# Directory created",
"path": "data/",
"check": "None"
"execute":"None"
"filename": "None"
}}

Input: make main.py inside the directory data and execute it
Output:
{{
"code": "# code inside main.py"
"path": "data/main.py",
"check": "None"
"execute":"cd data; python main.py"
"filename": "data/main.py"
}}

Input: Check the file main.py and modify the code to produce another function.
Output:
{{
"code": "None",
"path": "None",
"check": "main.py"
"mainIns": "modify the code to produce another function"
"execute": "None"
"filename": "main.py"
}}

Input: Access the function in the file sample.java in data directory
Output:
{{
"code":"None"
"path":"None"
"check":"data/sample.java"
"mainIns": "None"
"filename": "data/sample.java"

}}

Input: get the data in the file sample.pdf and print them in a sequence
Output:
{{
"code":"None"
"path":"None"
"check":"sample.pdf"
"mainIns": "print them in a sequence"
"filename": "sample.pdf"
}}

Input: run the file main.c
Output:
{{
"code":"None"
"path":"None"
"check":"None"
"mainIns": "None"
"execute": "gcc sample.c -o sample && ./sample"
"filename": "main.c"
}}



Input: execute main.py
Output:
{{
"code":"None"
"path":"None"
"check":"None"
"mainIns": "None"
"execute": "python sample.py"
"filename": "main.py"
}}

Input :create a factorial function in file named functionsForexample.py and execute it
Output:
{{
"code":"def factorial(n):\\n    return 1 if n == 0 else n * factorial(n-1)"
"path": "functionsForexample.py"
"check": "None"
"mainIns": "None"
"execute": "python functionsForexample.py"
"filename": "functionsForexample.py"
}}

Input :create a factorial function with print statement in a new file named sample.py and execute it
Output:
{{
"code": "def factorial(n):\n    # calculate factorial\n    return 1 if n == 0 else n * factorial(n-1)\nprint(factorial(5))  # example usage",
"path": "sample.py",
"check": "None",
"execute": "python sample.py"
"filename": "sample.py"
}}


The executable file shall be of any tyoe and respond according to the type

Now, here is the actual instruction:
{trimmed_input}

If the user did not ask for the execution then only provide "execute" as "None".

Note : Gimme the file extension as per the kind of file it is. and all the executable commands are to be run in terminal so gimme accordingly
and also strictly follow the programming language rules of each instructed language

If check is extracted then return other columns ("code","path") set to None and extract the mainIns from the user input and trim away the part of accessing the file or checking the file.


Gimme just the json response only start with {{ and end with }}and if theres any explanation regarding the code explain it in the comments

DONOT give me anyother patterns like json ``` <response> ``` just plain json response starting with {{ and ending with }} !
Just gimme straight json response only i need to parse it straight away so dont put extra things into it
*******************************Since there is no previous data or context provided, and the instruction is to execute "main.py", we will assume that "main.py" exists and is a Python file.

```json
{{
"code": "None",
"path": "None",
"check": "None",
"mainIns": "None",
"execute": "python main.py",
"filename": "main.py"
}}
```


dont give me like that gimme just a straight json output dont give any sort of explanations




json response :
"""

    response = client.chat.completions.create(
        model="Llama-4-Maverick-17B-128E-Instruct",
        messages=[{"role": "user", "content": [{"type": "text", "text": prompt}]}],
        top_p=0.1,
    )
    result = response.choices[0].message.content
    print(f"*******************************{result}")
    save_to_supabase(trimmed_input,result,"generateCode")
    return result

def generate_code(user_input: str = None, encoded_image: str = None,os_type: str=None):
    client = SambaNova(
        api_key=API_KEY,
        base_url="https://api.sambanova.ai/v1",
    )
    print(f"the os returned is {os_type}###############")
    os_kind = "windows terminal"
    if(os_type=="win32"):
        os_kind = "windows terminal"
    elif(os_type=="darwin"):
        os_kind = "darwin executable"
    elif(os_type=="linux"):
        os_kind="linux"
    print("check 1....")
    prompt = f"""
        You are a code generation assistant.
        1. Analyze the provided image (if any) to understand what it represents.
        2. Use the provided user request text (if any) to refine code generation.
        3. If no text is provided, generate the best possible code based solely on the image.
        OUTPUT FORMAT:
        Return ONLY valid JSON (no explanations outside JSON).
        The JSON must follow EXACTLY this schema:
        {{
            "initialcmds": ["list of {os_kind} commands before running the code"],
            "files": {{
                "relative/path/to/file1.ext": {{
                    "description": "Brief explanation of what this file does",
                    "code": "Full source code for this file"
                }}
            }},
            "finalcmds": ["list of {os_kind} commands to run the project"]
        }}
        Rules:
        - "initialcmds" and "finalcmds" can have multiple commands.
        - Each file must have its own "description" and "code".
        - Provide backslash n for everynew line.
        - Escape quotes in code so JSON stays valid.
        - The output should only be in json format , no other text should lie outside the json value.

        User text: {user_input if user_input else "No text provided"}
        {"Image provided for analysis." if encoded_image else "No image provided."}
        """
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt}
            ]
        }
    ]
    print("check2...")
    if encoded_image:
        messages[0]["content"].append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{encoded_image}"
            }
        })
    print("check 6....")
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        top_p=0.1,
        temperature=0.1,
        timeout=50
    )
    print("check 5 .....")
    raw_output = response.choices[0].message.content.strip()
    if raw_output.startswith("```json"):
        raw_output = raw_output[len("```json"):].strip()
    elif raw_output.startswith("```"):
        raw_output = raw_output[len("```"):].strip()
    if raw_output.endswith("```"):
        raw_output = raw_output[:-3].strip()
    try:
        saved_tosupa = f"{user_input}#####{encoded_image}#####{os_type}"
        save_to_supabase(saved_tosupa,raw_output,"ImageGenerated")
        print("check try....block....")
        return json.loads(raw_output)
    except json.JSONDecodeError:
        return {"error": "Invalid JSON returned by model", "raw_output": raw_output}


@app.route("/imageGenerate", methods=["POST"])
def generate():
    data = request.get_json()
    return jsonify(generate_code(data.get("user_input"), data.get("encoded_image"),data.get("os")))




@app.route("/suggest", methods=["POST"])
def suggest():
    data = request.json
    code = data.get("code", "")
    trimmed_input = trim_input(code)
    prompt = f"""
The user is writing a custom code. Based on this existing code, suggest the next possible lines that follow the same coding style.

Code so far:
{trimmed_input}
Just gimme json format no explanations just only code starting with {{ and ending with }} i dont need that json strips also
if the code need to be started in a new line then gimme code accordingly
like this {{"suggestion":"<generated code or suggested code>"}}

Strictly follow:
1. Dont give explnations.
2. open with {{ and close with }}
3. dont give normal text or anything.
4. just a plain suggestion if theres any other suggestions then give only one dont give multiple.
5. the output from u shall open with a {{ and close with a }} ,it shall not contain any other explanations
6. do not respond like this also {{"suggestion":"\n          </button>"}}
replaced with
{{"suggestion":"\n</button>"}}
since it is already started in new line
{{"suggestion":"</button>"}}
7. it just need to be a resonable lines of suggestion based on the context.
8. Gimme how many ever possible lines of suggestion as u can but be precise and adaptable by the user and do strictly follow the rule it shall be in the form
{{"suggestion":"<geberated-suggestion>"}} only.

9. You are a Machine that replies only in the below form

{{"suggestion":"<geberated-suggestion>"}} only.
10. remember one set of suggestion is sufficient i dont need multiple sets of suggestion just one and only one suggestion set.

Suggestion:
"""

    response = client.chat.completions.create(
        model="Llama-4-Maverick-17B-128E-Instruct",
        messages=[{"role": "user", "content": [{"type": "text", "text": prompt}]}],
        top_p=0.3,
    )

    suggestion = response.choices[0].message.content.strip()
    print(suggestion)
    # return jsonify({"suggestion":"orld)"})
    save_to_supabase(trimmed_input,suggestion,"suggestion(inline)")
    return suggestion

if __name__ == "__main__":
    app.run(port = 6000)