from func import *
from tqdm import tqdm
from utils import *
import argparse

n = "cwq"
file = f"./{n}_wo_process.jsonl"
wo_datas = get_wo_path(file)
datalen = 200 #the number of the datas you use
original_datas, question_string = prepare_dataset_for_eval(n)

parser = argparse.ArgumentParser()
parser.add_argument("--dataset", type=str,
                    default=n, help="choose the dataset.")
parser.add_argument("--max_length", type=int,
                    default=256, help="the max length of LLMs output.")
parser.add_argument("--max_depth", type=int,
                    default=3, help="the max depth of iteration.")
parser.add_argument("--temperature", type=int,
                    default=0.1, help="the temperature")
parser.add_argument("--max_tokens", type=int,
                    default=1024, help="the max length of LLMs output.")
parser.add_argument("--LLM_type", type=str,
                    default="gpt-4-turbo", help="base LLM model.")
parser.add_argument("--api_keys", type=str,
                    default="sk-BrBCIu0QcoqCZy3oQ72YWnOyM7E45t1EFDyAEBVYUvqsuKIM", help="if the LLM_type is gpt-3.5-turbo, gpt-4 or GLM, you need add your own openai/GLM api keys.")
parser.add_argument("--api_base", type=str,
                    default="https://api.planetzero.live/v1/", help="if the LLM_type is Llama, you need give the api base.")
args = parser.parse_args()

def func(id):
    name = id2entity_name_or_type(id)
    if name == 'UnName_Entity':
        return id
    else:
        return name


def save_answer(question,path,answer,count,file_name):
        dict = {"question":question, "path": path, "answer": answer, "count": count}
        with open(file_name,"a") as outfile:
            json_str = json.dumps(dict)
            outfile.write(json_str + "\n")
            

for wo_data in tqdm(wo_datas):
    question = wo_data['question']
    #print(question)
    paths = wo_data['path']
    qcount = wo_data['count']
    triplets_texts = []
    entity = {}
    count = 1
    for path in paths:
        triplet_text = ""
        for ids in path['entity_set']:
            if ids not in entity:
                entity[ids] = f'[Entity{count}]'

        entity_text = path['entity_text'].replace('[query_entity]',entity[path['entity_set'][0]])
        try:
            entity_labels = ids2labels(path['entity_set'])
        except Exception as e:
            print(question)
            entity_labels = path['entity_set']
            
            
        count += 1
        triplet_text += path["facts-text"].replace('[query_entity]',entity[path['entity_set'][0]]) + '; ' + entity_text + ' '
        if len(entity_labels) == 0:
            continue
        else:
            triplet_text += entity[path['entity_set'][0]] + '\'s set: [' + ', '.join(entity_labels)+']'
        
        result = re.sub(r'\[(m\.[^\]]+)\]', lambda m: func(m.group(1)), triplet_text)
        triplets_texts.append(result)
    
    
    result = {"question":question, "path": triplets_texts, "count": count}    

    path = result['path']
    if  (len(path))==0:
        continue
    else:
        with open("temp.jsonl","a") as outfile:
            json_str = json.dumps(result)
            outfile.write(json_str + "\n")    

w_datas = get_wo_path('./temp.jsonl')

questions_in_a = set(item["question"] for item in w_datas )
datalist = original_datas[:datalen]
new_list = [item for item in datalist if item[question_string] not in questions_in_a]

for w_data in tqdm(w_datas):
    question = w_data['question']
    path = w_data['path']
    count = w_data['count']
    prompt = get_answer_prompt + 'Question: ' + question + '\nTriplets Texts: ' + '\n'.join(path) + '\nAnswer: '
    answers = run_llm(prompt,args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)
    save_answer(question,path,answers,count,"./answer.jsonl")
    
print(len(new_list))

for f_data in new_list:
    results = generate_without_explored_paths(f_data[question_string], args) 
    save_answer(f_data[question_string],[],results,0,"./answer.jsonl")
    