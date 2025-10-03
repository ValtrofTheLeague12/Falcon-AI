## we will be using grok modele
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage, AIMessage
from halo import Halo 
import subprocess
import time
from dotenv import load_dotenv
from colorama import Fore as f , Back as b , init
from loggers import write_logs,save_prompts_history,save_conversation,load_conversation
from rich.table import Table
from rich import box
from rich.console import Console
from langchain_core.prompts import ChatPromptTemplate
from datetime import datetime as date
import json
import os
import socket
import sys
from requests import get
from random import randint

class IAHandler:
         
    def Test_Connection(self):
        try:
            test_connection = get("https://google.com")
            if test_connection.ok:
                return True;
        except Exception as e:
            write_logs(f"Connection test failed !!! please enable your internet to connect",date.now(),"ERROR")
            return False;
        
    def show_version(self):
        print(f.YELLOW + "=> Version 1.0.0 Under developpement made by Yassine Loussaief , Adam Akkari , Mouhammed Aziz Hafhouf")
    def help_menu(self):
        table = Table(title ="Available Commands",title_style="Red")
        table.add_column("Main Command",style="blue",justify="center")
        table.add_column("Sub Command",justify="center")
        table.add_column("args",style="red",justify="center")
        table.add_column("Explanation",style="cyan")
        table.add_row("Falcon","the main entry point for the cmd","-h | --help ,-i | --info,-v | --version ,-b | --backup , -cc | --clear-cache","-h : will summon the help menu \n-i : will show additional information about the command line like the modele etc..\n-v : will show the version of the application\n-b : will allow to create a backup of the source file of the project,\n-cc : allow user to clear cache files such as history and logs and extra ..  ")
        table.add_row("Falcon","prompt : allow you to run a query to IA modele and will return a response","-q | --query , -r | --rag","\n-q : will allow you to pass the query as a string not passing this will force you to input your command\n NOTE PROMT needs to be given within two quotations\n")
        table.add_row("Falcon","QA : allow you have a conversation with the IA modele","-sc | --save-convo , -lo | --load , -r | --rag","-sc : will allow you to save the conversation and load it in case you want it\n-l | --load : will allow the load the conversation so you can continue conversating basing upon it!")
        table.add_row("Falcon","history : allow you to manage files which contains information about past operations","-l | --logs, -ph | --prompt-history , -ch | --command-history","-l : allow you to print the system logs\n -ph : allow you to print History of prompts admited by you and the responses to them\n-ph : allow you to print all the conversations you had wwith the modele")
        table.add_row("Falcon","generate : allow to generate code for 4 languages Shell for linux os / Python Code / Java code and C code and will be executed automiaticaly","-se | --save-execute","the command generate will will lanch a interactive cli that will ask you about the desined language and and the desired task and will generate a script and will execute it")
        table.add_row("Falcon","Feed <pdf_path> allow to enrich Your RAG system will a new pdf where it will chunk it and store in chroma db database","Feed take a file path as an argument in case the path is not a pdf or does not exist it it will exit and inform you that the file is bad");
        table.add_row("Falcon","-ur | --update-rag","-ur | --update-rag","allow you to update your rag system where its going to rechunk all the files and will delete the original database and will replace it with a new one with newly updated chunks");
        output = Console()
        output.print(table)

    def interface_version(self):
        write_logs(f"Opening interface version of Falcom IA",date.now(),"INFO")
        subprocess.run(["python3","interface.py"])

    __history = None     
    __chatgpt_client = None

    def info(self) -> None:
        print("\n");
        table = Table(title="Falcon IA",title_style="Red")
        table.add_column("Main Characters",style="blue",justify="center");
        table.add_row("Yassine Loussaief");
        table.add_row("Adem Akkari");
        table.add_row("Aziz Hafouf");
        table2 = Table(title="CLI Related Information",title_style="Red");
        table2.add_column("Key",style="green");
        table2.add_column("Value",style="blue");
        table2.add_row("Version","1.0v")
        table2.add_row("Modele","gpt -4o");
        table2.add_row("Tutor","Madam Amal Tarifa Fourati")
        table3 = Table(title="Local LLM",title_style="Red")
        table3.add_column("Key",style="green")
        table3.add_column("Value",style="blue")
        table3.add_row("Local LLM","Ollama")
        table3.add_row("Model","llama3")
        table3.add_row("Vector storage","ChromaDB")
        output = Console();
        output.print(table);
        output.print(table2);
        output.print(table3);
        with open("information/logo","r") as logo:
            print(f.RED + logo.read())
        write_logs("Info about cli  has been fetched",date.now(),"INFO")

    def __init__(self):
        try:
            init()
            self.__history = []
            self.__chatgpt_client = ChatOpenAI(openai_api_key=os.getenv("API_KEY"),model="gpt-4o");
            halo = Halo(text=f.GREEN + f"Connection to chat gpt modele succeeded !!!")
            halo.succeed()
            write_logs(f"connection to CHATGPT gpt-4o modele [STATUS:SUCCESS]",date.now(),"INFO")
        except Exception as e:
            halo = Halo(text=f.RED + f"Something went wrong {e}");
            halo.fail();
            write_logs(e,date.now(),"ERROR");

    def run_prompt(self,prompt,return_results) -> None:
        try:
            print(f.YELLOW + f"Givin prompt : {prompt}")
            messages = [SystemMessage("You are a helpful assistant!"),
            HumanMessage(prompt)]
            results = self.__chatgpt_client.invoke(messages)
            ss = Halo(text= f.GREEN + "Your Qestion has been anwsered !!!")
            ss.succeed();
            print(f.YELLOW + "Your Response : ");
            print(f.CYAN +f"=> {results.content}")
            write_logs(f"Querying GPT 4o modele with with question [{prompt}]",date.now(),"INFO")
            save_prompts_history(prompt,results.content)
            if return_results:
                return results.content
        except Exception as e:
            err = Halo(text="Something went wrong !!!")
            err.fail();
            write_logs(e,date.now(),"ERROR");

    def QA_chat(self,save_convo,load_convo) -> None:
        print(f.YELLOW + f"Save conversation : {f.GREEN + str(save_convo)}")
        print(f.YELLOW + f"load conversation : {f.GREEN + str(load_convo)}")
        try:
            response = ''
            old_hist = []
            while True:
                print(f.YELLOW + "enter your prompt : type [EXIT] if you want to leave conversation mode")
                query = input(f.CYAN  + ">> ")
                if len(query) < 4:
                    halo = Halo(text=f.RED+"query couldn't be accepted either it too short or empty")
                    halo.fail()
                    self.QA_chat(save_convo)
                if query == "EXIT" or query == "exit":
                    halo = Halo(text=f.GREEN+"Exiting Conversation mode [SUCCESS]")
                    halo.succeed()
                    if save_convo:
                        Halo(text ="Saving conversation...",spinner="dots").start();
                        save_conversation(self.__history);
                    write_logs("Conversation mode Ended [EXIT_CODE]",date.now(),"INFO")
                    exit(0)
                else:
                    if load_convo:
                        old_hist = load_conversation();
                    if type(old_hist) == list:
                        self.__history = old_hist;
                        write_logs(f"Saving conversation {self.__history}",date.now(),"INFO");
                        self.__history.append(SystemMessage("Be honest and clear"));
                        self.__history.append(HumanMessage(query));
                        response = self.__chatgpt_client.invoke(self.__history).content;
                        self.__history.append(AIMessage(response))
                    else:
                        print(f.YELLOW + "No History found !!! executing a prompt and lanching a new history")
                        self.__history.append(HumanMessage(query)) ## we need seralisation to turn list into bin and read it
                        results = self.__chatgpt_client.invoke(self.__history);
                        response = results.content;
                        self.__history.append(AIMessage(response))
                    print(f.YELLOW + f"Response : >> {response}")

        except Exception as e:
            print(f.RED + str(e))
            write_logs(e,date.now(),"ERROR")

    def code_generator(self):
        language = ""
        extension = ""
        lstrip_value = ""
        command = ""
        temp = ChatPromptTemplate([
           ("system","You are a helpful assistant"),
           ("user","Generate code without any explanation using {language} that {prompt} no comments or explanation")
        ])
        print(f.YELLOW + "Welcome to Falcon generator Choose the language you want to generate the script");
        print(f.CYAN + "1 >> C")
        print(f.CYAN + "2 >> Python")
        print(f.CYAN + "3 >> Shell(Linux OS)")
        print(f.CYAN + "4 >> Java") 
        choice = int(input("Your choice >> "))

        if choice == 1:
            language = "C"
            extension = "c"
            lstrip_value = '```c'
        if choice == 2:
            language = "Python"
            extension = "py"
            lstrip_value = '```python'
        if choice == 3:
            language = "Shell"
            extension = "sh"
            lstrip_value ='```sh'
        if choice == 4:
            language = "Java"
            extension = "java"
            lstrip_value = '```java'

        inpu = input(f.YELLOW + "Enter Your needs >> ")
        temp = temp.invoke({"language":language,"prompt":inpu})
        results = self.__chatgpt_client.invoke(temp);
        with open(f"results/src.{extension}","w") as file:
            file.write(results.content.lstrip(lstrip_value).rstrip('```'));

        print(f.GREEN + "Response from IA : =>")
        Halo(text= f.YELLOW + "Executing code...",spinner="dots").start();
        time.sleep(2);
        if choice == 1:
            subprocess.run(["gcc","results/src.c","-o","results/res"])
            print(f.GREEN + "\nResults =>")
            subprocess.run(["results/res"])
        elif choice == 2:
            print(f.GREEN + "\nResults =>");
            subprocess.run(["python","results/src.py"])
        elif choice == 3:
            subprocess.run(["chmod","775","results/src.sh"]);
            subprocess.run(["sh","results/src.sh"]);
        else:
            subprocess.run(["javac","results/src.java"])
            print(f.GREEN +"\nResults =>")
            subprocess.run(["java","results/src"])
            write_logs(f"code generator successfully generated {extension} code",date.now(),"INFO")

 # Plans for future;
    def get_open_port(self,service):
        try:
            sock = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
            host = socket.gethostname();
            port = randint(49152,65535)
            print(f.YELLOW + f"Staring service {service} with port {port}")
            sock.bind((host,port))
            write_logs(f"binding service : {service} with port {port}",date.now(),"INFO")
            return sock.getsockname()[1];
        except Exception as e:
            get_open_port(service);
            #self.get_open_port(service)

if __name__ == '__main__':
   ia = IAHandler()
