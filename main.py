import re
import json
import requests
import psycopg2
from sambanova import SambaNova
# --------------------------
# LLM + JSON sanitizer
# --------------------------

import pyttsx3

def speak(text):
    engine = pyttsx3.init()
    engine.setProperty('rate', 170)       # Speed
    engine.setProperty('volume', 1.0)     # Volume
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[1].id)  # 0 = male, 1 = female
    engine.say(text)
    engine.runAndWait()

    

client = SambaNova(
    api_key="f16fd6cf-a115-484d-aa12-93935e664f42",
    base_url="https://api.sambanova.ai/v1",
)


API_KEY = "f16fd6cf-a115-484d-aa12-93935e664f42"
MODEL_NAME = "Llama-4-Maverick-17B-128E-Instruct"

def ask_samba(user_inp):
    prompt = f"""
            You are a private AI that MUST return ONLY valid JSON.

RULES:
1. Output must be a pure JSON object (no surrounding text, headings, or code fences).
2. NO backticks. NO markdown. NO code fences.
3. JSON format:
{{ "query": "<SQL_QUERY>" }}
4. No explanations or extra text. If anything outside the JSON appears, correct yourself and return only the JSON object.
5. Use only the tables and column names from this schema. If the user's request cannot be satisfied by this schema, return an empty SQL string: {{ "query": "" }}


Database Schema:

students table:
- id (INT PRIMARY KEY)
- name (TEXT)
- department (TEXT)
- year (INT)
- phone_number (INT)

marks table:
- id (INT PRIMARY KEY)
- student_id (INT) → references students.id
- subject (TEXT)
- score (INT)

events table:
- event_id (INT PRIMARY KEY)
- event_name (TEXT)
- date (DATE)
- location (TEXT)

First, rewrite the schema in your own understanding (privately).
Then use that rewritten understanding to generate the SQL query.

remember sometimes you will need to consider two or multiple tables together they shall be so dynamic based on the given input

User Input:
{user_inp}

IMPORTANT: Do NOT wrap the JSON in any code fences. The output must start with {{ and end with }} only.
"""

    response = client.chat.completions.create(
        model="gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        top_p=0.1,
    )
    result = response.choices[0].message.content
    print(f"*******************************{result}")
    return result

def sanitize_and_extract_json(model_output: str) -> dict | None:
    """
    Try to extract a JSON object from model_output.
    Handles:
      - Triple backticks fences (``` or ```json)
      - Leading/trailing text
      - Returns parsed JSON dict or None on failure
    """
    if not model_output:
        return None
    out = model_output.strip()

    # If output is a fenced code block, remove fences (```json ... ``` or ```)
    # Remove leading fence like ```json or ```
    out = re.sub(r"^\s*```(?:json)?\s*", "", out, flags=re.IGNORECASE)
    # Remove trailing fence like ```
    out = re.sub(r"\s*```\s*$", "", out)

    # Find first '{' and last '}' and take substring (best-effort)
    first = out.find("{")
    last = out.rfind("}")
    if first == -1 or last == -1 or last < first:
        # nothing resembling JSON
        return None
    candidate = out[first:last+1]

    # Attempt to parse
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        # As a fallback: try to "fix" some common issues (trailing commas)
        fixed = re.sub(r",\s*([}\]])", r"\1", candidate)  # remove trailing commas before } or ]
        try:
            return json.loads(fixed)
        except json.JSONDecodeError:
            return None


# --------------------------
# Chat with local LLM
# --------------------------
def chat_with_ollama(prompt: str, model: str = "gemma3:1b", endpoint: str = "http://localhost:11434/api/generate") -> str:
    
    promptfin = f"""
            You are a private AI that MUST return ONLY valid JSON.

RULES:
1. Output must be a pure JSON object (no surrounding text, headings, or code fences).
2. NO backticks. NO markdown. NO code fences.
3. JSON format:
{{ "query": "<SQL_QUERY>" }}
4. No explanations or extra text. If anything outside the JSON appears, correct yourself and return only the JSON object.
5. Use only the tables and column names from this schema. If the user's request cannot be satisfied by this schema, return an empty SQL string: {{ "query": "" }}


Database Schema:

students table:
- id (INT PRIMARY KEY)
- name (TEXT)
- department (TEXT)
- year (INT)
- phone_number (INT)

marks table:
- id (INT PRIMARY KEY)
- student_id (INT) → references students.id
- subject (TEXT)
- score (INT)

events table:
- event_id (INT PRIMARY KEY)
- event_name (TEXT)
- date (DATE)
- location (TEXT)

First, rewrite the schema in your own understanding (privately).
Then use that rewritten understanding to generate the SQL query.

remember sometimes you will need to consider two or multiple tables together they shall be so dynamic based on the given input

User Input:
{prompt}

IMPORTANT: Do NOT wrap the JSON in any code fences. The output must start with {{ and end with }} only.
"""

    payload = {
        "model": model,
        "prompt": promptfin,
        "stream": False
    }
    resp = requests.post(endpoint, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    # Different local LLM servers sometimes return different JSON shapes.
    # Try common keys:
    for key in ("response", "text", "result", "output"):
        if key in data and isinstance(data[key], str):
            return data[key]
    # Fallback: convert whole response to string
    return json.dumps(data) if not isinstance(data, str) else data


# --------------------------
# Clean output and get SQL
# --------------------------
def clean_output(model_raw_output: str) -> str | None:
    """
    Extracts JSON from model output and returns the "query" string.
    Returns None if unable to extract a valid SQL query.
    """
    parsed = sanitize_and_extract_json(model_raw_output)
    if not parsed:
        print("❌ Could not extract JSON from model output.")
        print("Raw model output (first 800 chars):", model_raw_output[:800])
        return None

    if "query" not in parsed:
        print("❌ JSON extracted but no 'query' key found.")
        print("Extracted JSON:", parsed)
        return None

    q = parsed["query"]
    if not isinstance(q, str):
        print("❌ 'query' is not a string.")
        print("Extracted JSON:", parsed)
        return None

    return q.strip()





def samba_natural_output(inputq: str, query: str, relevantdata):
    prompt = f"""
        You are an answer-generation tool. Given the user's question, the SQL used, and the relevant DB rows,
        generate one concise English sentence that answers the user's question using the relevant data.

        Do NOT include JSON or code fences. Do not explain the SQL. Output must be one sentence only.

        User question: {inputq}
        SQL used: {query}
        Relevant data (first 20 rows shown): {relevantdata}
"""
    response = client.chat.completions.create(
        model="gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        top_p=0.1,
    )
    result = response.choices[0].message.content
    print(f"*******************************{result}")
    return result





# --------------------------
# PostgreSQL runner (safe)
# --------------------------
def run_query(query: str,
              host="localhost",
              database="postgres",
              user="postgres",
              password="2660",
              port=5432,
              readonly_only: bool = True):
    """
    Executes a query on PostgreSQL.
    By default only allows read-only queries (SELECT / WITH) to avoid accidental destructive operations.
    Returns fetched rows for SELECT queries or None otherwise.
    """

    # Basic safety check: allow only SELECT or WITH (common read-only patterns)
    qstart = query.lstrip().split(None, 1)
    if not qstart:
        print("Empty query.")
        return None

    first_token = qstart[0].lower()
    allowed_readonly = {"select", "with"}
    if readonly_only and first_token not in allowed_readonly:
        print(f"Safety block: query starts with '{first_token}' which is not allowed in readonly mode.")
        print("If you want to allow non-read queries, call run_query(..., readonly_only=False).")
        return None

    conn = None
    cursor = None
    try:
        conn = psycopg2.connect(host=host, database=database, user=user, password=password, port=port)
        cursor = conn.cursor()
        cursor.execute(query)

        if first_token == "select" or first_token == "with":
            rows = cursor.fetchall()
            print(f"Fetched {len(rows)} rows.")
            return rows
        else:
            # commit for other statements
            conn.commit()
            print("Query executed and committed.")
            return None

    except Exception as e:
        print("Error executing query:", e)
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# --------------------------
# Natural language answer generator (uses LLM)
# --------------------------
def make_natural_answer(inputq: str, query: str, relevantdata, model="gemma3:1b"):
    url = "http://localhost:11434/api/generate"
    # Make the prompt explicit that we want a single English sentence answer:
    dynamicprompt = f"""
        You are an answer-generation tool. Given the user's question, the SQL used, and the relevant DB rows,
        generate one concise English sentence that answers the user's question using the relevant data.

        Do NOT include JSON or code fences. Do not explain the SQL. Output must be one sentence only.

        User question: {inputq}
        SQL used: {query}
        Relevant data (first 20 rows shown): {relevantdata}
"""
    payload = {"model": model, "prompt": dynamicprompt, "stream": False}
    r = requests.post(url, json=payload, timeout=30)
    r.raise_for_status()
    data = r.json()
    return data.get("response", "") or data.get("text", "") or str(data)


# --------------------------
# Example interactive flow
# --------------------------
if __name__ == "__main__":
    user_inp = input("Enter the question: ")

    # Build schema-aware prompt (same as you had but kept compact)

    # ask model
    raw = chat_with_ollama(prompt=user_inp,model="llama3:8b")
    # raw = ask_samba(user_inp)
    print("Raw LLM output (for debugging):", raw)  # you can remove or comment out this line

    # sanitize & parse
    sql_query = clean_output(raw)
    if not sql_query:
        print("No valid SQL to run. Exiting.")
    else:
        print("SQL to execute:", sql_query)
        # run safe (readonly only). Set readonly_only=False if you want to allow write statements.
        rows = run_query(sql_query, readonly_only=True)
        # produce natural answer
        answer = make_natural_answer(inputq=user_inp,query=sql_query,relevantdata=rows,model="llama3:8b")
        # answer = samba_natural_output(user_inp, sql_query, rows)
        print("\nNatural answer from LLM:")
        print(answer)
        speak(answer)
