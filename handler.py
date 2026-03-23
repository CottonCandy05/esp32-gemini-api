import runpod
from google import genai
from google.genai import types
import os
import base64

# RunPod will securely inject your API key from its interface
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def handler(job):
    # RunPod automatically parses the incoming JSON into this 'job' dictionary
    job_input = job.get('input', {})
    image_b64 = job_input.get('image')

    if not image_b64:
        return {"error": "No image provided in the input payload."}

    prompt = """
    Solve the questions shown in the image. You must follow these strict formatting rules:
    1. Tone: Write in proper, human-readable sentences. Do not use robotic fragments or telegraphic text. 
    2. Length limits based on marks: Look at the marks assigned to each question in the image and restrict your answer length accordingly:
       - If 1 mark: Answer very briefly in 1 or 2 clear sentences.
       - If 2 marks: Keep the answer under 30 words.
       - If 4 or 5 marks: Keep the answer under 60 words.
    3. Math: If solving math, DO NOT use LaTeX. Write math steps out normally in plain text (e.g., a^2 + b^2 = c^2).
    4. Layout: Separate each question with a blank line so it is cleanly separated on the display.
    """

    try:
        # 1. Decode the text back into raw image bytes
        image_bytes = base64.b64decode(image_b64)
        
        # 2. Format for Gemini 3 Flash
        image_part = types.Part.from_bytes(
            data=image_bytes,
            mime_type='image/jpeg'
        )

        # 3. Send to Google's servers
        response = client.models.generate_content(
            model='gemini-3-flash-preview',
            contents=[prompt, image_part]
        )
        
        # 4. Return the formatted text to the ESP32
        return {"answer": response.text}
        
    except Exception as e:
        return {"error": f"Backend Error: {str(e)}"}

# Start the RunPod serverless listener
runpod.serverless.start({"handler": handler})