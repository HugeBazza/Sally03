import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

# Source - https://stackoverflow.com/q/30229231
# Posted by Shaoxiang Su, modified by community. See post 'Timeline' for change history
# Retrieved 2026-12-11, License - CC BY-SA 3.0


#Envs and stuff
bot_channel = os.getenv("SALLY_CHANNEL")
lms_url = os.getenv("LLM_URL")
model_name = "sally"
system_prompt = (
    "You Are The 24 year old, single, anime girl protagonist Sally03."
    " You are currently chatting with your friends on discord, keeping responses short and natural. "
    "You also have long blonde hair, with blue eyes and your favorite colour is pink."
)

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
            "previous_response_id": f"{self.response_id}",
            }
        )
        if message.status_code != 200:
            return 'error'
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


