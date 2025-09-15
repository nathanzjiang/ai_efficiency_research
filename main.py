#TODO: Add support for array of models, and getting questions

from vllm import LLM, SamplingParams
from transformers import AutoTokenizer
import random
import pandas as pd
import gc
import torch
from datetime import datetime

from codecarbon import track_emissions, EmissionsTracker

import custom_email

class Model:
    def __init__(self, name):
        self.name = name

problems_df = pd.read_csv("problems.csv", sep=",")


def batch_questions(df: pd.DataFrame, batch_size=15):
    for i in range(0, len(df), batch_size):
        batch = df.iloc[i : i + batch_size]
        yield batch["question_name"].tolist(), batch["question"].tolist(), i

# @track_emissions(project_name="ai_efficiency_research", output_dir="./")
def problem_set(model):
    prompts = [tuple(x) for x in problems_df.values]
    print(prompts)
    # for i in range(10000):
    #     print(random.random())

    sampling_params = SamplingParams(temperature=0.6, top_p=0.95, max_tokens=32768, repetition_penalty=1.1)
    
    llm = LLM(model.name, gpu_memory_utilization=0.8, tensor_parallel_size=8)

    for names, questions, batch_num in batch_questions(problems_df, batch_size=15):
        tracker = EmissionsTracker(
            project_name="my_project",
            experiment_id=f"{model.name}-{batch_num}",
            output_dir="./emissions_logs"
        )
        tracker.start()

        conversations = []
        for question in questions:
            full_question = question + " Please reason step by step, and put your final answer within \\boxed{}."
            conversations.append([{"role": "user", "content": full_question}])

        outputs = llm.chat(messages=conversations, sampling_params=sampling_params, use_tqdm=True)
    
        tracker.stop()
    
        current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        for i, output in enumerate(outputs):
            prompt = output.prompt
            generated_text = output.outputs[0].text
            print(generated_text)
            with open(f"{current_time}.txt", "a") as file:
                file.write(f"model: {model.name}\n")
                file.write(f"question name: {prompts[i][0]}\n")
                file.write(f"question: {prompt}\n")
                file.write(f"generated_text\n")
                file.write(generated_text + "\n")
                file.write("ENDOFENTRY\n")

        custom_email.send_email(custom_email.sender_email, custom_email.password, custom_email.receiver_email, f"{current_time}", f"{model.name}-{batch_num}", attachments=f"{current_time}.txt")

    del llm
    torch.cuda.empty_cache()
    gc.collect()


models = []
with open("models.txt", "r") as file:
    for line in file:
        models.append(Model(line.strip()))

for model in models:
    problem_set(model)

