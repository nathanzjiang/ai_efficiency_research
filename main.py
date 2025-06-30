# from vllm import LLM, SamplingParams
import random
import pandas as pd

from codecarbon import track_emissions, EmissionsTracker

class Model:
    def __init__(self, name):
        self.name = name

df = pd.DataFrame(columns=["model", "question name", "question", "generated_text"])

# @track_emissions(project_name="ai_efficiency_research", output_dir="./")
def problem_set(model):
    global df

    tracker = EmissionsTracker(
        project_name="my_project",
        experiment_id=f"{model.name}",
        output_dir="./emissions_logs"
    )
    tracker.start()

    prompts = [("question name", "question")]
    # for i in range(10000):
    #     print(random.random())

    sampling_params = SamplingParams(temperature=0.8, top_p=0.95)

    llm = LLM("facebook/opt-125m")
    outputs = llm.generate([a[1] for a in prompts], sampling_params)

    tracker.stop()

    for i, output in enumerate(outputs):
        prompt = output.prompt
        generated_text = output.outputs[0].text
        df = df.concat({"model": model.name, "question name": prompts[i][0], "question": prompt, "generated_text": generated_text}, ignore_index=True)


models = [Model("model1"), Model("model2"), Model("model3")]
for model in models:
    problem_set(model)

df.to_csv('answers.csv', index=False)
