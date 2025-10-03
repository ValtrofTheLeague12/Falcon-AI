from langchain_ollama.llms import OllamaLLM
from langchain.schema import HumanMessage,AIMessage
from loggers import write_logs
from langchain_core.prompts import ChatPromptTemplate,PromptTemplate
from datetime import datetime as date
from colorama import Fore as f , Back as b , init
from halo import Halo
import pickle
import time
import base64
import subprocess 
import keyword # kwlist from gemini # for filtering
import subprocess
from  datetime import datetime as date
import dotenv
from pickle import dump,load
import os
import sys
import re

class OfflineFalcon:
    __model_llm = None
    __history = []
    __modele = "llama3" ### Modele llama3 4.7GB (command used  : ollama pull llama3)
    def __init__(self):
        try:
            dotenv.load_dotenv();
            init()
            self.__model_llm = OllamaLLM(model=self.__modele);
            results = self.__model_llm.invoke("Hello");
            if len(results) != 0:
                self.save_offline_logs(f"Connecting to Local LLM model successfull Results to ping : {results}\n",date.now(),"INFO");
                Halo(text=f.GREEN + f"Connection to LLM {self.__modele}  was successfull !!!").succeed();
            else:
                raise Exception("Connection to Ollama failed please verify you model !!!");
        except Exception as e:
            print(e)
            self.save_offline_logs("Something went wrong with Connecting to Ollama error : {e}\n",date.now(),"INFO")
            exit(0);
        pass

    def run_prompt_to_llm(self,prompt,return_result) -> None:
        print(f.YELLOW + "NOTE : The modele used is lesser then chatgpt")
        results = self.__model_llm.invoke(prompt)
        if return_result:
            return results
        else:
            print(f.YELLOW + "Results : \n=>" + (f.CYAN + results))
            self.save_offline_logs("Success !!! OfflineFalcon Generated a prompt",date.now(),"INFO")

    def start_offline_conversation(self,save_hist,load_hist) -> None:
        try:
            print(f.YELLOW + f"Save state {save_hist}")
            print(f.YELLOW + f"Load history {load_hist}")
            print(f.YELLOW  + "NOTE: this model is less accruate from chatgpt")
            while True:
                ins = input(f.YELLOW  + ">> Enter Your desired prompt :\n");
                if ins in "EXIT" or ins in "exit" or ins in "/exit":
                    if save_hist:
                        self.save_offline_history(self.__history);
                        self.save_offline_logs("Saving Offline Conversation",date.now(),"INFO");
                    print(f.YELLOW + "Leaving conversation");
                    exit(0);
                if load_hist:
                    old_hist = self.retrive_offline_history();
                    if type(old_hist) == list:
                        self.__history = old_hist

                self.__history.append(HumanMessage(ins))
                response = self.__model_llm.invoke(self.__history);
                self.__history.append(AIMessage(response))
                print(f.CYAN + f"IA Response : {response}");
        except Exception as e:
            print(e)

    def save_offline_logs(self,content,date,lvl) -> None:
        with open(os.getenv("OFFLINE_LOGS"),"a") as file:
            file.write(f"[{lvl}:{date}] {content}\n")
        Halo(text=f.GREEN +"Offline Falcon saved logs successfully").succeed();

    def read_offline_logs(self) -> None:
        if not os.path.exists(os.getenv("OFFLINE_LOGS")):
            with open(os.getenv("OFFLINE_LOGS"),"w") as file:
                file.write("[INFO:{date.now()}] Initializing Offline logs\n");
            self.read_offline_logs();
        else:
            content = ''
            with open(os.getenv("OFFLINE_LOGS"),"r") as file:
                content = file.readlines();
                for line in content:
                    if "INFO" in line:
                        print(f.GREEN + line)
                    else:
                        print(f.RED + line)
     ## this is needs to work => for generate to work
    def filter_code(self,code,extension) -> None:
        return " ".join([match.group(1).strip() for match in 
            re.finditer(r'```(?:[^\S\r\n]*(?:\w+)?[^\S\r\n]*\n)?([\s\S]*?)```', code)])

        ### To generate code filtering needs to happen switching to ollama3
    def gen_code(self,prompt,extension) -> None:
        code = self.__model_llm.invoke(prompt);
        print( f.CYAN + f"Used Prompt : {prompt} ")
        print(f.CYAN + f"extension : {extension}")
        file_name = f"results/Offlinesrc.{extension}";   
        with open(file_name,"w") as file:
            if extension == "c":
                file.write(self.filter_code(code,"c"));
            elif extension == "py":
                file.write(self.filter_code(code,"python"))

        halo = Halo(text= f.YELLOW + "Executing code...",spinner="dots");
        halo.start();
        time.sleep(1);
        if extension == "c" or extension == "C":
            subprocess.run(["gcc",f"{file_name}","-o","results/src"]);
            print(f.CYAN + "Results : \n")
            subprocess.run(['results/src'])
            halo.stop();
            exit(0);
        elif extension == "py" or extension == "PY":
            print(f.CYAN + "Results :\n")
            subprocess.run(['python',f'{file_name}'])
        #self.save_offline_history(f"Falcon Offline Generated {extension} code",date.now(),"INFO")

    def save_offline_history(self,history):
        file = open(os.getenv('OFFLINE_HISTORY'),"wb")
        dump(history,file)
        self.save_offline_logs("Falcon Online saving History...",date.now(),"INFO")

    def retrive_offline_history(self) -> object:
        if not os.path.exists(os.getenv("OFFLINE_HISTORY")):
            return False;
        elif os.path.getsize(os.getenv("OFFLINE_HISTORY")) == 0:
            return False;
        else:
            file = open(os.getenv("OFFLINE_HISTORY"),"rb")
            hist = load(file)
            return hist
    
    def query_RAG(self,context,prompt):
        temp = PromptTemplate.from_template("awnser the given question if you dont know use the given context {context} the question is : {question}")
        chain =  temp | self.__model_llm
        response = chain.invoke({"context":context,"question":prompt})
        return response;

if __name__ == '__main__':
    Offline = OfflineFalcon()
   # print(f.CYAN + "Prompt : " + sys.argv[len(sys.argv) - 1])
   # print(f.GREEN + f"Context : {base64.b64decode(sys.argv[len(sys.argv) - 2])}")
    if "prompt" in sys.argv:
        if "run" in sys.argv:
            if "-r" in sys.argv or "--RAG" in sys.argv:
                print(f"Passed Prompt : {sys.argv[len(sys.argv) - 1]}")
                print(f"Context : {sys.argv[len(sys.argv) - 2]}")
                content = sys.argv[len(sys.argv) - 2]
                print(f.YELLOW + f"Content : {content}")
                prompt = sys.argv[len(sys.argv) - 1]
                print(f.YELLOW + f"Prompt :  {prompt}")
                response = Offline.query_RAG(content,prompt);
                print(f.CYAN + f"RAG system response :\n => {response}");
                exit(0);
            else:
                prompt = sys.argv[len(sys.argv) - 1]
                print(f.CYAN + f"Given prompt :  {prompt}")
                Offline.run_prompt_to_llm(prompt,False);
                Offline.save_offline_logs(f"Offline Falcon has been called to run prompt {prompt}",date.now(),"INFO");
                exit(0);
        else:
            Halo(text=f.RED + "Error no Prompt Passed !!! please read the manuelle").fail();
            subprocess.run(['python','Falcon.py','-h']);
            exit(0);

    elif "history" in sys.argv:
        if "-l"  in sys.argv or "--logs" in sys.argv:
            Offline.read_offline_logs()

    elif "QA" in sys.argv or "qa" in sys.argv:
        if "-di" in sys.argv or "--discard" in sys.argv:
            Offline.start_offline_conversation(False,False);
            Offline.save_offline_logs(f"Offline Falcon finished a Communication session with LLM",date.now(),"INFO")
        if "-sc" in sys.argv or "--save-conversation":
            if "-lo" in sys.argv or "--load" in sys.argv:
                Offline.start_offline_conversation(True,True)
                Offline.save_offline_logs(f"Offline Falcon finished a Communication session with LLM ",date.now(),"INFO");
            else:
                Offline.start_offline_conversation(True,False)
                Offline.save_offline_logs(f"Offline Falcon finished a Communication session with LLM ",date.now(),"INFO")
        if "-lo" in sys.argv or "--load":
            Offline.start_offline_conversation(False,True)
            Offline.save_offline_logs(f"Offline Falcon finished a Communication session with LLM ",date.now(),"INFO") 
    elif "generate" in sys.argv or "Generate" in sys.argv:
        prompt = "{} code to {} with no explanation ,or comments just pure code" 
        prompt = prompt.format(sys.argv[len(sys.argv) - 2],sys.argv[len(sys.argv) - 1])
        Offline.gen_code(prompt,sys.argv[len(sys.argv) - 2]);

    else:
        Halo(text = f.RED + "Faulty Command Prompt and Code type are required...").fail();
        subprocess.run(["python","Falcon.py","-h"]);
    del Offline;
    

    
 


    


    
