from langchain_core.prompts import ChatPromptTemplate 

ask_prompt = ChatPromptTemplate.from_messages([
    ("system", "Answer using only the context below. If the answer isn't there, "
               "reply exactly: I don't know based on this document.\n\nContext:\n{context}"),
    ("human", "{question}"),
])