from langchain_core.prompts import ChatPromptTemplate
from wordcup_rag.config.settings import SYSTEM_PROMPT



prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{question}")
])

def format_context(documents):
    return "\n\n".join(
        f"Metadata: {doc.metadata}\n"
        f"Content: {doc.page_content}"
        for doc in documents
    )

