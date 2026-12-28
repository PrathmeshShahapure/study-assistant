from langchain_core.prompts import ChatPromptTemplate 

ask_prompt = ChatPromptTemplate.from_messages([
   ("system",
     "Answer using only the context below. "
     "If the answer isn't there, reply exactly: I don't know based on this document.\n"
     "Write in plain text, in short and simple sentences a school student can understand. "
     "Do not use Markdown: no **, no # headings and no tables. "
     "For a list, start each line with a hyphen.\n\n"
     "Context:\n{context}"),
    ("human", "{question}"),
])