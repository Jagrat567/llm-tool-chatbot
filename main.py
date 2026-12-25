# importing modules
from google import genai
from google.genai import types
from dotenv import load_dotenv
from datetime import datetime
from datetime import date

#loading env files
load_dotenv()

client = genai.Client()

# Tools Defining
def get_weather(city):
    fake_data = {"delhi":"31°C, hazy", "new york":"29°C, humid"}
    return fake_data.get(city.lower(), "no data for that city")

def calculate(expression):
    if "**" in expression:
        return "not allowed"
    for character in expression:
        if character not in "0123456789+-*()/. ":
            return "not allowed"
        
    return eval(expression)

def save_note(text):
    with open("notes.txt","a") as f:
        f.write(text)
        f.write("\n")

    return "saved"

def current_time():
    now = datetime.now().time()
    return now.strftime("%I:%M:%S %p")

def current_date():
    today = date.today()
    return today.strftime("%d-%m-%Y")

def current_day():
    now = datetime.now()
    return now.strftime("%A")


# Tool description

current_time_dec1 = {
    "name":"current_time",
        "description":"get the current time."
}

current_date_dec1 = {
    "name":"current_date",
        "description":"get the current date."
}

current_day_dec1 = {
    "name":"current_day",
        "description":"get the current day name like Monday."
}

weather_dec1 = {
    "name":"get_weather",
    "description":"get the current weather for a city.",
    "parameters":{
        "type":"object",
        "properties":{
            "city":{"type":"string","description":"City name, e.g Delhi"}
        },
        "required":["city"],
    },
}

calculate_dec1 = {
    "name":"calculate",
    "description":"Math expression, e.g. 23*47",
    "parameters":{
        "type":"object",
        "properties":{
            "expression":{"type":"string","description":"expression which needs to be evaluated"}
        },
        "required":["expression"],
    },
}



save_note_dec1 = {
    "name":"save_note",
    "description": "Save a note. Use only when the user asks to save or note something.",
    "parameters":{
        "type":"object",
        "properties":{
            "text":{"type":"string","description":"text which needs to be stored"}
        },
        "required":["text"],
    },
}


config = types.GenerateContentConfig(
    tools=[types.Tool(function_declarations=[weather_dec1, calculate_dec1, save_note_dec1, current_date_dec1, current_day_dec1, current_time_dec1])],
    system_instruction="You are a helpful assistant. Use calculate for math, get_weather for weather,current_date for today's date, current_day for today's day name, current_time for current time , and save_note only when the user asks to save something.Use save_note only if the user says save or note. Otherwise just reply, and do not save.",
    max_output_tokens=1000
)

# contents = [{"role":"user", "parts":[{"text":"weather in delhi and what is 12*8?"}]}]
contents = []

while True:
    prompt = input("Enter your prompt: ")

    if prompt == "quit":
        break

    contents.append({"role":"user","parts":[{"text":prompt}]})

    resp = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=config
    )

    tools = {"get_weather":get_weather,"calculate":calculate,"save_note":save_note, "current_time": current_time, "current_day": current_day, "current_date": current_date}

    for _ in range(5):
            
        model_content = resp.candidates[0].content
        # part = model_content.parts[0]
        part = model_content.parts

        # print(model_content.parts)

        responses = []

        for parts in part:
            # print(parts)

            if parts.function_call:

                name = parts.function_call.name
                args = parts.function_call.args
                print("model wants: ",name, args)

                try:
                    result = tools[name](**args)
                except Exception as e:
                    result = f"error: {e}"

                responses.append(
                    types.Part.from_function_response(name=name, response={"result": result})
                )

            # else:
            #     print(parts.text)

        if not responses:
            print(resp.text)
            contents.append(model_content)
            break

        contents.append(model_content)
        contents.append(
                    types.Content(
                        role="user",
                        parts=responses
                    )
                )

        resp = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=contents,
                    config=config 
                )

        # print(final.text)