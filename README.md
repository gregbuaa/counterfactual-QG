# The pipeline of CFQG:

![image](./assets/methods.png)

# Project Structure
- `requirements.txt`: Pip environment file.
- `data/`: Evaluation datasets.
- `cot_io/`: CoT methods and IO methods.
- `eval/`: Evaluation script.
- `cfqg/`: Source codes.
  - `main.py`: The main file of cfqg.
  - `prompt.py`: The prompts for model to pruning, reasoning and generating.
  - `cfqs_func.py`: Some functions used in `CFQG/`.
  - `func.py`: Some functions used in `CFQG/`.
  - `utils.py`: Utility functions used in `CFQG/`.
  - `entity_mapping.json`: Entity ID–to–name mapping in Freebase.
  - `entity_reverse_mapping.json`: Entity name–to–ID mapping in Freebase.
  - `EntityMappingManager.py`: Class for managing these two files.

- `cfqg_qa/`: Source codes for qa.
  - `main.py`: The main file of cfqg_qa (adapted from MFC).
  - `prompt.py`: The MFC prompts for model to pruning, reasoning and generating.
  - `promptcfq.py`: The CFQG prompts for model to pruning, reasoning and generating.
  - `funccfq.py`: Some functions for MFC.
  - `func.py`: Some functions for CFQG.
  - `utils.py`: Utility functions used.
  - `process.py`: Processing the generated data for evaluation.
  - `eval.py`: Evaluation script for cfqg_qa.
  - `eval_utils.py`: Evaluation utility .
  - `entity_mapping.json`: Entity ID–to–name mapping in Freebase.
  - `entity_reverse_mapping.json`: Entity name–to–ID mapping in Freebase.
  - `EntityMappingManager.py`: Class for managing these two files.

# dataset
We use four main datasets, including **CWQ**, **GraliQA**, **SimpleQA**, **CWQ-QQA**, and **WebQSP**.
Also, the **CWQ-CFQ** dataset, which is based on the CWQ dataset. And three key-value pairs  were added to the dataset: the incorrect answer **stu_ans**, the correct answer path **Sq**, and the divergence points between answers **Sl**. 

# Get started
Before running, please ensure that you have successfully installed **Freebase** on your local machine.
The required libraries for running CFQG can be found in `requirements.txt`.

## How to install **Freebase**
- OpenLink Virtuoso 7.2.5 (download from this public [link](https://sourceforge.net/projects/virtuoso/files/virtuoso/))
- Python 3
- Freebase dump from this public [link](https://developers.google.com/freebase?hl=en)
- Methods to setup Freebase from this public [link](http://www.zhuzongkui.top/virtuoso/)

## How to run CFQG
Upon successfully installing all the necessary configurations, you can proceed to execute MFC directly by employing the following command:
```sh
cd cfqg
Step 1: Set up your Freebase API, LLM API, and related parameters.
Step 2: Run main.py.
```

## How to eval
```sh
cd ../eval
Step 1: Set up your result path.
Step 2: Run eval_cfq.py.
```

After that, the result will be printed in the form below:

```sh
rt:  number of rt
kf:  number of kf
cd:  number of cd
good: number of good
```

## How to run CFQG_QA
```sh
cd cfqg_qa
Step 1: Set up your Freebase API, LLM API, and related parameters.
Step 2: Run main.py.
Step 3: Run process.py.
Step 4: Run eval.py.
```

# Experiment:
Table 1: Quality of CFQ by different methods.
![image](./assets//CFQ_quality.png)

Table 2: EM score on QA task.
![image](./assets/EM_score.png)



