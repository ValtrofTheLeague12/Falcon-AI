import os
import sys
from langchain_community.document_loaders import PyPDFDirectoryLoader,PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter as spliter
from langchain_ollama import OllamaEmbeddings as emb
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import OpenAIEmbeddings as chat_emb
from langchain_core.documents import Document
from loggers import write_logs
from OfflineFalcon import OfflineFalcon
import shutil
from colorama import Fore as f , Back as b, init
from dotenv import load_dotenv
from datetime import datetime as date
from random import randint
import base64
import chromadb
from halo import Halo
import uuid
import time

class OllamaHandler:
    __chroma_client = None
    __chromadb = None
    def __init__(self):
        try:
            init();
            load_dotenv()
            self.__chroma_client = Chroma(collection_name="data",embedding_function=emb(model="nomic-embed-text:latest"));
            write_logs("Connecting to ChromaDB successfull !!!",date.now(),"INFO");
        except Exception as e:
            print(e)
            write_logs(f"Something went wrong !!! {e}",date.now(),"ERROR");
    def Feed_LLM(self,path,online) -> None:
        O = OfflineFalcon();
        try:
            if os.path.exists(path):
                if path.endswith('.pdf'):
                    print(f.YELLOW + "This could take a while...")
                    random_string = str(uuid.uuid4());
                    shutil.move(f"{path}",f"{os.getenv('PDF_PATH')}{random_string[0:6]}.pdf")
                    text_splitter = spliter(chunk_size=2500,chunk_overlap=500,length_function=len,separators=['\n','\n\n',''])
                    new_chunked_pdf = text_splitter.split_documents(PyPDFLoader(f"{os.getenv('PDF_PATH')}{random_string[0:6]}.pdf").load());
                    if not online:
                        vector = self.__chroma_client.from_documents(new_chunked_pdf,emb(model="nomic-embed-text:latest"),collection_name="data",persist_directory=os.getenv("CHROMA_DB_PATH"))
                    else:
                        vector = self.__chroma_client.from_documents(new_chunked_pdf,chat_emb(model="text-embedding-3-small",api_key=os.getenv('API_KEY')),collection_name="data",persist_directory=os.getenv("CHROMA_DB_PATH"))

                    Halo(text=f.GREEN + "Document has been ingested successfully !!!").succeed();
                    write_logs("new pdf file has been in ingested in chromaDB",date.now(),"INFO");
                    O.save_offline_logs("New pdf file has been ingested in Offline mode",date.now(),"INFO");
                    del O;
                    exit(0);
                else:
                    Halo(text=f.RED + "Document given is not a pdf Please try another pdf file to ingest").fail();
                    exit(0);
            else:
                Halo(text=f.RED + "Document given does not exist please ingest a existing file").fail();
                exit(0);
        except Exception as e:
            print(e)
            if online:
                write_logs(f"Something went wrong {e}",date.now(),"ERROR")
                print(f.RED + "Leaving...")
                exit(0);
            else:
                O.save_offline_logs(f"Something went wrong... {e}",date.now(),"ERROR")
                print(f.RED + "Leaving...")
                exit(0);

    ## Handle Update and similarity reasearch
    ## Falcon conversate -r | --RAG (in case online openia_model else ollama_model)

    def HANDLE_RAG(self,openia_model,Update,Query,input_prompt) -> ChatPromptTemplate:
        try:
            if not os.path.exists(os.getenv('PDF_PATH')):
                print(f.RED + "No Documents are loaded !!! please verify directory");
                exit(0)
            if len(os.listdir(os.getenv("PDF_PATH"))) == 0:
                print(f.RED + "Please Falcon RAG system a pdf file no files found")
                exit(0);
            if os.path.exists(os.getenv("CHROMA_DB_PATH")):
                print(f.YELLOW + 'Deleting RAG database...')
                shutil.rmtree(os.getenv("CHROMA_DB_PATH"))
                time.sleep(2)
            for i in os.listdir(os.getenv('PDF_PATH')):
                if not i.endswith('.pdf'):
                    print(f.RED + "Directory needs to contain only pdf files")
                    exit(0);
            print(f.YELLOW + "Reseting Database...")
            pdfdir = PyPDFDirectoryLoader(os.getenv('PDF_PATH'))
            data = pdfdir.load();
            data_split = spliter(chunk_size=7000,chunk_overlap=3500,length_function=len,separators=["\n","\n\n",""]);
            chunks = data_split.split_documents(data);
            document = []
            metadata = []
            ids = []
            i = 0
            for chunk in chunks:
                print(chunk.page_content)
                document.append(Document(page_content=chunk.page_content,metadata=chunk.metadata))
                ids.append(f"document_id-{i}")
                metadata.append(chunk.metadata)
                i += 1
            print(f.GREEN + "Document treated correctly !!! Storing it in db")
            if openia_model == False:
                vector = self.__chroma_client.from_documents(document,emb(model="nomic-embed-text:latest"),collection_name="data",persist_directory=os.getenv("CHROMA_DB_PATH"))
            elif openia_model == True:
                print("online")
                vector = self.__chroma_client.from_documents(document,chat_emb(model="text-embedding-3-large",api_key=os.getenv("API_KEY")),collection_name="data",persist_directory=os.getenv("CHROMA_DB_PATH"))
            if Update:
                    Halo(text = f.GREEN + "Database has been updated successfully").succeed();
                    exit(0);
            elif Query:
                #### Here is where we gonna insert template
                temp = ChatPromptTemplate([("system","awnser the questions given in case you dont know use the following context {context} and tell me if you used my context"),("user","question : {prompt}")]);    
                print(f.CYAN + f"Similarity Search prompt : {input_prompt}");
                res = vector.similarity_search(input_prompt,k=2);
                return " ".join(i.page_content for i in res);
    
        except Exception as e:
            print(e)
            if not openia_model:
                O = OfflineFalcon()
                O.save_offline_logs(f"Something went wrong !!!  {e}",date.now(),"ERROR");
                del O
                exit(0);
            else:
                write_logs("Something went wrong {e} !!!",date.now(),"ERROR")
                exit(0);

