import os
import dotenv
import json
from colorama import Fore as f,Back as b,Style as s,init
from datetime import datetime as date;
from halo import Halo
from time import sleep
from pickle import dump,load
import subprocess

init(); #initialize colorama
dotenv.load_dotenv();

#backup using tar command
def backup():
    try:
        subprocess.run(["tar","-cvzf","/loggers/backup.tar","."]);
        sleep(1)
        suc = Halo(text=f.YELLOW + "Backup has been created successfully")
        write_logs("Backup has been created succefully",date.now(),"INFO")
        suc.succeed()
    except Exception as e:
        write_logs(e,date.now(),"ERROR")
        hello = Halo(text=f.RED + f"Something went wrong while backing up project {e}");
        hello.fail();
        

def write_logs(message,date,lvl) -> None:
    with open(os.getenv("LOGGER_FILE"),"a") as file:
        file.write(f"[{lvl}:{date}] {message}\n")
    Halo(text=f.BLUE + "Logs has been written succefully",spinner='dots').succeed()

def read_logs() -> None:
    if(file_exits()):
        print(f.YELLOW+"Logs Content:")
        file = open(os.getenv("LOGGER_FILE"),'r')
        line = file.readline()
        while True:
            if not line:
                break
            if "ERROR" in line or "error" in line:
                print(f.RED + line)
            else:
                print(f.GREEN + line)
            line = file.readline()
        success = Halo(text=f.BLUE + "success Logs has been read succefully",spinner="success")
        success.succeed()

def file_exits() -> bool:
    if(not os.path.exists(os.getenv('LOGGER_FILE'))):
        file = open(os.getenv("LOGGER_FILE"),'w')
        print(f.RED + "Creating logger file");
        file.write(f"[INFO:{date.now()} Intisialzing Logs file")
        file.close()
        return True
    else:
        return True

def save_prompts_history(question,response) -> None: 
    try:
        li = []
        file_lines = open(os.getenv('HISTORY_FILE'),'r').readlines();
        if len(file_lines) == 0:
            li = []
            hist = {"Q":question,"A":response}
            li.append(hist);
            json_output = json.dumps(li);
            with open(os.getenv("HISTORY_FILE"),'w') as file:
                file.write(json_output)
        else:
            with open(os.getenv("HISTORY_FILE"),'r') as file:
                li = json.loads("".join(file.readlines()));
            li.append({"Q":question,"A":response})
            with open(os.getenv("HISTORY_FILE"),'w') as file:
                file.write(json.dumps(li))
    except Exception as e:
        file = open(os.getenv('HISTORY_FILE'),'w')
        file.close()
        save_prompts_history(question,response)
        
def read_history() -> None:
    if(not os.path.exists(os.getenv("HISTORY_FILE"))):
        save_prompts_history("X","X")
        read_history();
    else:
        lines = [] 
        with open(os.getenv("HISTORY_FILE"),'r') as file:
            lines = file.read();
        print(f.YELLOW + f"Results : \n=> {lines}")
            
def write_commands_history(command) -> None:
    with open(os.getenv("COMMANDS_HISTORY"),"a") as file:
        file.write(command);

def save_conversation(history):
    with open(os.getenv('CONVERSATION_FILE'),'wb') as file:
        dump(history,file);
    write_logs("Conversation has been saved !!!",date.now(),"INFO");
    su = Halo(text= f.YELLOW + "Success !!! Conversation has been saved ")
    su.succeed();

def load_conversation():
    hist = [];
    if not os.path.exists(os.getenv("CONVERSATION_FILE")):
        return False;
    elif os.path.getsize(os.getenv("CONVERSATION_FILE")) == 0:
        return False;
    else:
        with open(os.getenv("CONVERSATION_FILE"),'rb') as file:
           hist = load(file)
        return hist;


    pass
def read_command_history() -> None:
    if os.path.exists(os.getenv("COMMANDS_HISTORY")):
        with open(os.getenv("COMMANDS_HISTORY"),"r") as file:
            lis = file.readlines()
            if len(lis) == 0:
                print(f.YELLOW + "Used Commands:\n=> no commands found")
            else:
                print(f.YELLOW + f"Used Commands:\n=>{' '.join(lis)}")
    else:
        print(f.YELLOW + "No Commands has been used !!!")

def clear_cache():
    if os.path.exists(os.getenv("COMMANDS_HISTORY")):
        os.remove(os.getenv("COMMANDS_HISTORY"))
        halo = Halo(text= f.GREEN + f"File was deleted in {date.now()}")
        halo.succeed();
        sleep(1) 
    else:
        print(f.CYAN + "File is already deleted !!! :D")

    if os.path.exists(os.getenv("HISTORY_FILE")):
        os.remove(os.getenv("HISTORY_FILE"))
        halo = Halo(text = f.GREEN + f"File was deleted in {date.now()}")
        halo.succeed();
        sleep(1);
        pass
    else:
        print(f.CYAN + "=> File already Deleted !!!")

    if os.path.exists(os.getenv("LOGGER_FILE")):
        os.remove(os.getenv("LOGGER_FILE"))
        halo = Halo(text = f.GREEN + f"File was deleted in {date.now()}")
        halo.succeed();
        sleep(1)

    if os.path.exists(os.getenv("CONVERSATION_FILE")):
        os.remove(os.getenv("CONVERSATION_FILE"))
        halo = Halo(text=f.GREEN+ f"File was deleted in {date.now()}")
        halo.succeed();
        sleep(1)
    else:
        print(f.CYAN + "=> File already deleted !!!")
    
    print(f.YELLOW + "################[OFFLINE CACHE]#####################");
    if os.path.exists(os.getenv("OFFLINE_LOGS")):
        os.remove(os.getenv("OFFLINE_LOGS"))
        Halo(text=f.GREEN + f"File was deleted in {date.now()}").succeed();
        sleep(1)
    else:
        print(f.CYAN + "=> File already deleted !!!")

    if os.path.exists(os.getenv("OFFLINE_HISTORY")):
        os.remove(os.getenv("OFFLINE_HISTORY"))
        Halo(text=f.GREEN + f"File was deleted in {date.now()}").succeed();
        sleep(1)
    else:
        print(f.CYAN + "=> File already deleted !!!")
    halo = Halo(text = f.YELLOW + f"Success Cache Deletion finished in ${date.now()}")
    halo.succeed()





