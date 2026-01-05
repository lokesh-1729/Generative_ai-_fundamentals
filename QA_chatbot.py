import os
from dotenv import load_dotenv
load_dotenv()
from langchain_groq import ChatGroq
# Set User-Agent to avoid getting blocked
os.environ["USER_AGENT"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

#fetch groq api key
groq_api_key=os.getenv("groq_api")
os.environ['HF_TOKEN']=os.getenv("hf_token")

#set the llm 
llm=ChatGroq(groq_api_key=groq_api_key, model_name='Llama3-8b-8192')

#import bs4
import bs4
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import WebBaseLoader
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

#implementing bs4
loader=WebBaseLoader(
    web_paths=("https://lilianweng.github.io/posts/2023-06-23-agent/",),
    bs_kwargs=dict(
        parse_only=bs4.SoupStrainer(
            class_=('post-content','post-title','post-header')
        )
    ),
)


docs=loader.load()
#dividing the docs into LLM maneagble chunks
text_splitter=RecursiveCharacterTextSplitter(chunk_size=1000,chunk_overlap=200)
splits=text_splitter.split_documents(docs)

#setting up the embeddings
hf_embeddings=HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

#storing in vectorstore DB
vectorstore=FAISS.from_documents(documents=splits, embedding=hf_embeddings)

#converting to retriever
retriever=vectorstore.as_retriever()

## Prompt Template
system_prompt = (
    "You are an assistant for question-answering tasks. "
    "Use the following pieces of retrieved context to answer "
    "the question. If you don't know the answer, say that you "
    "don't know. Use three sentences maximum and keep the "
    "answer concise."
    "\n\n"
    "{context}"#the context is given by create stuff chain documents
)

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt),
        ("human", "{input}"),
    ]
)

QA_chain=create_stuff_documents_chain(llm,prompt)
# Create RAG Chain
rag_chain=create_retrieval_chain(retriever,QA_chain)

response=rag_chain.invoke({"input":"what is self-reflection"})

# if you just want to print the answer response['answer]
response=rag_chain.invoke({"input":"how do we achieve it"})


#adding chat history
from langchain.chains import create_history_aware_retriever
from langchain_core.prompts import MessagesPlaceholder

contextualize_q_system_prompt = (
    "Given a chat history and the latest user question "
    "which might reference context in the chat history, "
    "formulate a standalone question which can be understood "
    "without the chat history. Do NOT answer the question, "
    "just reformulate it if needed and otherwise return it as is."
)
contextualize_q_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", contextualize_q_system_prompt),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ]
)