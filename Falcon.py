import sys
from datetime import datetime as date
from IAHandler import IAHandler
from loggers import read_logs,read_history,read_command_history,write_commands_history,clear_cache,backup
from halo import Halo
from colorama import Fore as f , Back as b, init
from time import sleep
from OllamaHandler import OllamaHandler
import pickle
import subprocess

init()
if __name__ == '__main__':
    halo = None
    handler = IAHandler();
    RAG_handler = OllamaHandler();
    if len(sys.argv) == 1:
        halo = Halo(text=f.RED + "Error Please specify a command to execute")
        halo.fail();
        print(f.GREEN + "here is a hint : ")
        handler.help_menu()

    elif "-i" in sys.argv or "--info" in sys.argv:
        print(f.CYAN + "Printing Information Panel")
        handler.info()
        write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}\n")

    elif "-h" in sys.argv or "--help" in sys.argv:
        print(f.CYAN + "Printing Help Panel")
        handler.help_menu()
        write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}\n")

    elif "-v" in sys.argv or "--version" in sys.argv:
        print(f.CYAN + "Printing version")
        handler.show_version()
        write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}\n")

    elif "prompt" in sys.argv:
        if not "run" in sys.argv:
            halo = Halo(text=f.RED + "Wrong usage of command prompt")
            halo.fail();
            handler.help_menu()
        else:
            if "-q" in sys.argv or "--query" in sys.argv:
                try:
                    prompt = sys.argv[len(sys.argv) - 1];
                    if handler.Test_Connection():
                        if "-r" in sys.argv or "--rag" in sys.argv:
                            string = RAG_handler.HANDLE_RAG(True,False,True,prompt)
                            if string:
                                print("test")
                                #handler.handle_prompt_template(temp);
                        else:
                            handler.run_prompt(f"{prompt}",False);
                        write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}\n")
                    else:
                        if "-r" in sys.argv or "--rag" in sys.argv:
                            context = RAG_handler.HANDLE_RAG(False,False,True,prompt);
                            halo = Halo(f.YELLOW + "passing prompt to Offline Falcon RAG handler",spinner="dots");
                            halo.start();
                            sleep(2);
                            if context:
                                print(f"Passing prompt : {prompt}")
                                subprocess.run(["python","OfflineFalcon.py","prompt","run","-r",f"{context}",f"{prompt}"])
                        else:
                            halo = Halo(f.YELLOW + "Passing prompt to Offline Falcon",spinner="dots")
                            halo.start();
                            sleep(2);
                            subprocess.run(["python","OfflineFalcon.py","prompt","run",f"{prompt}"]);
                        write_commands_history(f"Offline Falcon Command : {' '.join(sys.argv)} {date.now()}\n")
                except Exception as e:
                    if type(e) == IndexError:
                        halo = Halo(text =f.RED + "No Command prompt has been specified")
                        halo.fail()
                    elif type(e) == Exception:
                        halo = Halo(text= f.RED + f"Something went wrong !!! {e}")
                        halo.fail()
                    print(e)
            else:
                string = input(f.YELLOW + "Give me the prompt you want to ask the modele \n=> ")
                if handler.Test_Connection():
                    handler.run_prompt(f"{string}",False)
                    write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}\n")
                else:
                    halo = Halo(f.YELLOW + "Passing prompt to Offline Falcon",spinner="dots")
                    halo.start();
                    sleep(2);
                    subprocess.run(["python","OfflineFalcon.py","prompt","run",f"{string}"]);
                

    elif "history" in sys.argv:
        if "-l"  in sys.argv or "--logs" in sys.argv:
            read_logs()
            print(f.YELLOW + "############################### [OFFLINE LOGS] #################################")
            subprocess.run(["python","OfflineFalcon.py","history","--logs"])
            write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}\n")
        elif "-ph" in sys.argv or "--prompt-history" in sys.argv:
            read_history()
            write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}\n")
        elif "-ch" in sys.argv or "--command-history" in sys.argv:
            read_command_history()
            write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}\n")
        else:
            Halo(text="Faulty Command line !!! ").fail();
            handler.help_menu();
            exit(0);
    elif "QA" in sys.argv or "qa" in sys.argv:
        if "-sc" in sys.argv or "--save-conversation" in sys.argv:
            if "-lo" in sys.argv or "--load" in sys.argv:
                if handler.Test_Connection():
                    handler.QA_chat(bool(1),bool(1));
                    write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}")
                else:
                    halo = Halo(text=f.YELLOW + "Redirecting to Offline Falcon...",spinner="dots").succeed();
                    subprocess.run(["python","OfflineFalcon.py","qa","-sc","-lo"]);
                    exit(0);
            else:
                if handler.Test_Connection():
                    handler.QA_chat(bool(1),bool(0))
                    write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}")
                else:
                    halo = Halo(text=f.YELLOW + "Redirecting to Offline Falcon...")
                    halo.succeed();
                    subprocess.run(["python","OfflineFalcon.py","qa","-sc"]);
                    exit(0);
        if "-lo" in sys.argv or "--load" in sys.argv:
            if handler.Test_Connection():
                handler.QA_chat(bool(0),bool(1))
                write_commands_history(f"Commands : {' '.join(sys.argv)} {date.now()}")
            else:
                Halo(text = f.YELLOW + "Redirecting to Falcon IA").succeed();
                subprocess.run(["python","OfflineFalcon.py","qa","--load"])
        if "-di" in sys.argv or "--discard" in sys.argv:
            if handler.Test_Connection():
                handler.QA_chat(bool(0),bool(0))
                write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}")
            else:
                    Halo(text =f.YELLOW + "Redirecting to Falcon IA").succeed();
                    subprocess.run(["python","OfflineFalcon.py","qa","--discard"]);
        else:
            Halo(text= f.RED + "Faulty Command line !!!").fail();
            handler.help_menu();
            exit(0);
    elif "generate" in sys.argv or "-gc" in sys.argv:
        if handler.Test_Connection():
            handler.code_generator();
        else:
            try:
                Extension = ""
                print("Passing to OfflineFalcon")
                print("Enter Your Language : ")
                print("[1] C");
                print("[2] Python")
                print("[3] Java")
                print("[4] Bash (LINUX OS)")
                choice = int(input(f.CYAN + "Your Choice : "))
                if choice > 5:
                    raise ValueError()
                if choice == 1:
                    Extension = "c"
                elif choice == 2:
                    Extension = "py"
                elif choice == 3:
                    Extension = "java"
                else:
                    Extension = "sh"
                    ### Logique
                print(f.YELLOW + f"Your Choice : {Extension}")
                stream = input(f.CYAN + "Enter Your desire >> ") #prompt input
                Halo(text =  f.YELLOW + "Redirecting to Falcon Offline").succeed();
                subprocess.run(["python","OfflineFalcon.py","generate",f"{Extension}",f"{stream}"])
                write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}")
                exit(0);
            except Exception as e:
                if type(e) == ValueError:
                    print(f.RED + "Wrong choice enter a valid number")
                    exit(0)

    elif "-b" in sys.argv or "--backup" in sys.argv:
        backup()
        write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}")
    elif "-cc" in sys.argv or "--clear-cache" in sys.argv:
        clear_cache()
        write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}")
    elif "-gui" in sys.argv or "--graphical-interface" in sys.argv:
        handler.interface_version()
        write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}")
    elif "Feed" in sys.argv  or "feed" in sys.argv:
        try:
            file_path = sys.argv[len(sys.argv) -1];
            if handler.Test_Connection():
                RAG_handler.Feed_LLM(file_path,True);
            else:
                RAG_handler.Feed_LLM(file_path,False);
            write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}")
        except Exception as e:
            print(f.RED + f"Something wrong happened {e}")
    elif "-ur" in sys.argv or "--update-rag" in sys.argv:
        if handler.Test_Connection():
            RAG_handler.HANDLE_RAG(True,True,False,None)
        else:
            print(f.YELLOW  + "Passing to FalconOffline...")
            RAG_handler.HANDLE_RAG(False,True,False,None);
        write_commands_history(f"Command : {' '.join(sys.argv)} {date.now()}");
        ## for Future
    elif "--conversate-rag" in sys.argv or "-cr" in sys.argv:
        pass

    else:
        Halo(text=f.RED + "Faulty Command line !!!").fail();
        handler.help_menu()
        
        
