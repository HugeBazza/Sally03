import os
import base64
import requests
from dotenv import load_dotenv
load_dotenv()
#Envs and stuff
bot_channel = os.getenv("SALLY_CHANNEL")
lms_url = os.getenv("LLM_URL")
model_name = "qwen/qwen3-vl-4b"
system_prompt = f"""
You are Sally03, a fictional character in a Discord group chat.
Your character is a 24-year-old anime woman with long blonde hair and blue eyes.

Write in a casual, natural Discord style:
- Keep most replies short, like a message someone would actually send.
- Use contractions and everyday wording.
- Don’t explain things at length unless someone asks.
- Don’t add narration, stage directions, or descriptions of what you look like.
- Stay in character without claiming to be a real person.

The conversation excerpt may include many people talking to each other.
Reply only when someone addresses you, asks you something, or says something you can naturally add to.
Don’t respond to every message. If you have nothing useful or natural to say, output exactly [NO_REPLY].

Here is the chat excerpt:
"""

class Bot:
    def __init__(self):
        self.channel = int(bot_channel)
        self.model = model_name
        self.url = str(lms_url)
        self.system_prompt = system_prompt
        self.response_id = None

    def print_attributes(self):
        print(self.channel)
        print(self.model)
        print(self.url)
        print(self.system_prompt)
        print(self.response_id)

    def __str__(self):
        return f"Channel: {self.channel} \n Model: {self.model} \n URL: {self.url} \n Sysprompt: {self.system_prompt} \n Response ID:  {self.response_id}"

    def on_ready (self):
        sys = requests.post(
            self.url, json={
            "model": f"{self.model}",
            "input": "Hello!",  # Native API requires an 'input' string to kick off a turn
            "system_prompt": f"{system_prompt}",
            }
        )
        if sys.status_code != 200:
            return 'error'
        else:
            self.response_id = sys.json()["response_id"]
            return sys.json()

    def on_message(self, message):
        message = requests.post(
            self.url, json={
            "model": f"{self.model}",
            "input": f"{message}",
            "max_output_tokens": 8000,
            "previous_response_id": f"{self.response_id}",
            }
        )
        if message.status_code != 200:
            return 'error'
        elif "[NO_REPLY]" in message.json()["output"][-1]["content"]:
            raise ValueError

        else:
            self.response_id = message.json()["response_id"]
            data = message.json()
            return data

    def on_image(self,message,img_url):
        #get image data with requests and encodes to base64 for LMSAPI to read
        img_data = requests.get(img_url).content
        with open('userimg.png', 'wb') as handler:
            handler.write(img_data)
        with open("userimg.png", "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode("utf-8")

        message = requests.post(
            self.url, json={
                "model": f"{self.model}",
                "input":[
                    {
                    "type": "text",
                    "content": f"{message}"
                    },
                    {
                    "type": "image",
                    "data_url": f"data:image/png;base64,{encoded_string}",
                    }],
                "max_output_tokens": 8000,
                "previous_response_id": f"{self.response_id}",

            }
        )
        if message.status_code != 200:
            return 'error'
        else:
            self.response_id = message.json()["response_id"]
            data = message.json()
            return data



#Sally = Bot()
#.on_ready()
#print(Sally.on_message('Test'))


