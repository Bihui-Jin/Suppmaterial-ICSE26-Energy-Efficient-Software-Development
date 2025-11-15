import os
# os.environ["CUDA_VISIBLE_DEVICES"] = "1,2,3,4"
import requests
from bs4 import BeautifulSoup
from tqdm import tqdm
import pandas as pd
from enum import Enum
import json
from pydantic import BaseModel
with open("/config.json", mode="r") as f:
    config_dict = json.load(f)

from openai import OpenAI

client = OpenAI(
    # base_url = 'http://127.0.0.1:11436/v1',
    base_url = 'https://api.deepseek.com/v1',
    api_key= config_dict['deepseek'],
)

class IntentCategory(str, Enum):
    API_USAGE = "API USAGE"
    DISCREPANCY = "DISCREPANCY"
    REVIEW = "REVIEW"
    CONCEPTUAL = "CONCEPTUAL"
    ERRORS = "ERRORS"
    LEARNING = "LEARNING"
    NOT_APPLICABLE = 'NOT APPLICABLE'

class RequestModel(BaseModel):
    intent: list[IntentCategory]

## Deepseek-r1-llama-70b
# def categorize_with_gpt4(sys, model, prompt):
#     response = client.beta.chat.completions.parse(
#         model=model,
#         messages=[
#             {
#                 "role": "system",
#                 "content": sys
#             },
#             {
#                 "role": "user",
#                 "content": prompt
#             }
#         ],
#         temperature=0,
#         response_format=RequestModel
#     )
#     return response.choices[0].message.content.strip()

## Deepseek-r1
def categorize_with_gpt4(sys, model, prompt):
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": sys
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=1.0,
        stream=False
    )
    return response.choices[0].message.content.strip()

org = pd.read_excel('/so-energy/data_process/matched_org.xlsx')
oldP = pd.read_excel('/so-energy/data_labelled/post-integrated.xlsx')
def examples(i):
    try:
        Title = org[org.Id==i].Title.tolist()[0]
        text = org[org.Id==i].Body.tolist()[0]
        soup = BeautifulSoup(text, 'html.parser')

        # Unwrap (remove) all tags except <code>
        for tag in soup.find_all():
            if tag.name != 'code':
                tag.unwrap()
        prompt = Title + '\n'+soup.decode_contents().strip()
    # req = requests.get(f'https://stackoverflow.com/questions/{i}')
    # if req.status_code == 200:
    #     soup = BeautifulSoup(req.text, 'html.parser')
    #     for aside in soup.find_all('aside', class_='s-notice s-notice__info post-notice js-post-notice mb16'):
    #         aside.decompose()
    #     post_content = soup.find('div', class_='postcell post-layout--right').find('div', {'class': 's-prose js-post-body', 'itemprop': 'text'})

    #     # Unwrap (remove) all tags except <code>
    #     for tag in post_content.find_all():
    #         if tag.name != 'code':
    #             tag.unwrap()
    #     prompt = post_content.decode_contents().strip()
    # print(prompt)
    except: 
        Title = oldP[oldP.Id==i].Title.tolist()[0]
        Body = oldP[oldP.Id==i].Body.tolist()[0]
        prompt = Title + '\n'+ Body
    
    return prompt

sys_prompt = f"""Act as an NLP expert analyzing developer forum (Stack Overflow) questions. Your task is to identify the intent(s) behind a given question based on the predefined intent categories and do not provide any justification.

Definition of intents:

- API USAGE:
Questions asking how to implement certain functionality or how to use an API, seeking for concrete instructions. This category subsumes questions of the types How to implement something and Way of using something, as well as the category How-to, and Interaction of API Classes. The posts falling into this category contain questions asking for suggestions on how to implement some functionality or how to use an API and API changes due to compatibility issues between different versions of an API. The questioner is asking for concrete instructions. 
Example question of API USAGE: 
```
{examples(3412026)}
```

- DISCREPANCY:
Questions describing unexpected behavior or discrepancies, accompanied by a code snippet demonstrating an observed outcome differing from expectation. This question category contains the categories Do not work, Discrepancy, What is the Problem...?, as well as Why (non-working code, errors, or unexpected behaviour). The posts in this category contain questions about problems and unexpected behaviour of code snippets, and the questioner has no clue how to solve them.
-- Example question of DISCREPANCY:  
```
{examples(22339063)}
```

- REVIEW:
Questions requesting reviews, better solutions, best practices, or help making decisions. Must include code snippets or proposed ideas. This category merges the categories Decision Help and Review, the category Better Solution, and What (concepts, as well as asking for help to make a decision into the question category What), as well as How/Why something works (understanding, reading, explaining, and checking into the category How/Why something works). Questioners of these posts ask for better solutions or reviews of their code snippets. Often, they also ask for best practice approaches or ask for help making decisions, for instance, about which API to select. 
-- Example question of REVIEW: 
```
{examples(6866236)}
```

- CONCEPTUAL:
Questions seeking understanding of API behavior, limitations, underlying concepts, design patterns, or architectural details, without including specific code implementation. This category is equivalent to the category conceptual and subsumes the categories Why...? and Is it possible...? Furthermore, it merges the categories What (concepts, as well as asking for help to make a decision into the question category What) and How/Why something works (understanding, reading, explaining, and checking into the category How/Why something works). The posts in this category consist of questions about the limitations of an API and API behaviour, as well as about understanding concepts, such as design patterns or architectural styles, and background information about some API functionality. 
-- Example question of CONCEPTUAL: 
```
{examples(30027148)}
```

- ERRORS:
Questions about problems of exceptions with or without code snippets (error messages do not count), as well as requiring help in fixing the error or understanding the meaning of the exception. This question category is equivalent to the category Error and Exception Handling. Furthermore, it overlaps with the category Why (non-working code, errors, or unexpected behaviour) Similar to the previous category, posts in this category deal with the problems of exceptions and errors. Often, the questioner posts an exception and the stack trace and asks for help in fixing an error or understanding what the exception means. An error type must present an exception.
-- Example question of ERRORS: 
```
{examples(39014791)}
```

- LEARNING:
Questions asking for documentation or tutorials aimed at self-learning, not asking immediate solutions or instructions. Questions that ask for documentation or tutorials to learn a tool or language by their own without asking for a specific instruction or solution. This category merges the categories of Learning a Language/Technology and Tutorials/Documentation.
-- Example question of LEARNING: 
```
{examples(63105570)}
```

Based on these categories, return all applicable intents without additional justification.
If no intent matches, return [NOT APPLICABLE].
For example, if you identify 'LEARNING' in the given question, the output will be : ["LEARNING"]

Examples of output format:
"""+"""
    Single intent: {"intent": ["API USAGE"]}
    Multiple intents: {"intent": ["ERRORS", "DISCREPANCY"]}
    No intent matched: {"intent": ["NOT APPLICABLE"]}"""

sys_prompt_0s = f"""Act as an NLP expert analyzing developer forum (Stack Overflow) questions. Your task is to identify the intent(s) behind a given question based on the predefined intent categories and do not provide any justification.

Definition of intents:

- API USAGE:
Questions asking how to implement certain functionality or how to use an API, seeking for concrete instructions. This category subsumes questions of the types How to implement something and Way of using something, as well as the category How-to, and Interaction of API Classes. The posts falling into this category contain questions asking for suggestions on how to implement some functionality or how to use an API. The questioner is asking for concrete instructions. 

- DISCREPANCY:
Questions describing unexpected behavior or discrepancies, accompanied by a code snippet demonstrating an observed outcome differing from expectation. This question category contains the categories Do not work, Discrepancy, What is the Problem...?, as well as Why (non-working code, errors, or unexpected behaviour). The posts in this category contain questions about problems and unexpected behaviour of code snippets, and the questioner has no clue how to solve them.

- REVIEW:
Questions requesting reviews, better solutions, best practices, or help making decisions. Must include code snippets or proposed ideas. This category merges the categories Decision Help and Review, the category Better Solution, and What (concepts, as well as asking for help to make a decision into the question category What), as well as How/Why something works (understanding, reading, explaining, and checking into the category How/Why something works). Questioners of these posts ask for better solutions or reviews of their code snippets. Often, they also ask for best practice approaches or ask for help making decisions, for instance, about which API to select. 

- CONCEPTUAL:
Questions seeking understanding of API behavior, limitations, underlying concepts, design patterns, or architectural details, without including specific code implementation. This category is equivalent to the category conceptual and subsumes the categories Why...? and Is it possible...? Furthermore, it merges the categories What (concepts, as well as asking for help to make a decision into the question category What) and How/Why something works (understanding, reading, explaining, and checking into the category How/Why something works). The posts in this category consist of questions about the limitations of an API and API behaviour, as well as about understanding concepts, such as design patterns or architectural styles, and background information about some API functionality. 

- ERRORS:
Questions about problems of exceptions with or without code snippets (error messages do not count), as well as requiring help in fixing the error or understanding the meaning of the exception. This question category is equivalent to the category Error and Exception Handling. Furthermore, it overlaps with the category Why (non-working code, errors, or unexpected behaviour) Similar to the previous category, posts in this category deal with the problems of exceptions and errors. Often, the questioner posts an exception and the stack trace and asks for help in fixing an error or understanding what the exception means. An error type must present an exception.

- LEARNING:
Questions that ask for documentation or tutorials to learn a tool or language by their own aimed at self-learning without asking for a specific instruction or solution. This category merges the categories of Learning a Language/Technology and Tutorials/Documentation.
"""+"""

INSTRUCTIONS: 

Based on these categories, return all applicable intents without additional justification.
Your response should be ONLY a JSON object with the intent classification: {"intent": ["CATEGORY"]}
For example, if no intent matches, return {"intent": ["NOT APPLICABLE"]}.
If you identify 'LEARNING' in the given question, the output will be : {"intent": ["LEARNING"]}
If you identify 'ERRORS' and 'DISCREPANCY in the given question, the output will be : {"intent": ["ERRORS", "DISCREPANCY"]}
"""

# model = "deepseek-r1:70b-128k"
model= 'deepseek-reasoner'

lst = [3412026,22339063,6866236,30027148,39014791,63105570]
df = pd.read_excel('/so-energy/LLM_labeler/277_random_samples.xlsx')
ids = df.Id.tolist()
df['deepseek'] = ''

subset = df[~df['Id'].isin(lst)]
for idx , r in tqdm(subset.iterrows(), total=len(subset)):
        prompt =  f"{examples(r.Id)}"

        response = categorize_with_gpt4(sys_prompt, model, prompt)
        df.loc[df.Id == r.Id, 'deepseek'] = response
        # writer = pd.ExcelWriter('/so-energy/LLM_labeler/277_LLM_r1.xlsx',engine='xlsxwriter',engine_kwargs={'options': {'strings_to_formulas': False, 'strings_to_urls': False}})
        writer = pd.ExcelWriter('/so-energy/LLM_labeler/277_LLM_deepseek.xlsx',engine='xlsxwriter',engine_kwargs={'options': {'strings_to_formulas': False, 'strings_to_urls': False}})
        df.to_excel(writer, index=False)
        writer.close()

        response = categorize_with_gpt4(sys_prompt_0s, model, prompt)
        df.loc[df.Id == r.Id, 'deepseek'] = response
        # writer = pd.ExcelWriter('/so-energy/LLM_labeler/277_LLM_r1_0s.xlsx',engine='xlsxwriter',engine_kwargs={'options': {'strings_to_formulas': False, 'strings_to_urls': False}})
        writer = pd.ExcelWriter('/so-energy/LLM_labeler/277_LLM_deepseek_0s.xlsx',engine='xlsxwriter',engine_kwargs={'options': {'strings_to_formulas': False, 'strings_to_urls': False}})
        df.to_excel(writer, index=False)
        writer.close()

ids =  [item for item in ids if item not in lst]

df = pd.read_excel('/so-energy/data_process/matched_2629.xlsx')
mask = ((df['l1'] != df['l2']) & ((df['l1'] + df['l2'] + df['l3']) >= 2)) | ((df['l1'] == 1) & (df['l2'] == 1))
documents = df[mask]
rest = documents[~documents["Id"].isin(ids)]
rest = rest.drop('PostTypeId', axis=1)

for idx , r in tqdm(rest.iterrows(), total=len(rest)):
        prompt =  f"{examples(r.Id)}"
        response = categorize_with_gpt4(sys_prompt, model, prompt)
        rest.loc[rest.Id == r.Id, 'deepseek'] = response
        writer = pd.ExcelWriter('/so-energy/LLM_labeler/LLM_deepseek.xlsx',engine='xlsxwriter',engine_kwargs={'options': {'strings_to_formulas': False, 'strings_to_urls': False}})
        rest.to_excel(writer, index=False)
        writer.close()