from pypdf import PdfReader
from langchain_core.documents import Document

def load_pdf(file) -> list[Document]:
    reader = PdfReader(file)
    documents = []
    number = 1

    for page in reader.pages:
        text = page.extract_text() or ""
        document = Document(page_content=text, metadata={"page": number})
        documents.append(document)
        number = number + 1

    return documents


if __name__ == "__main__":
    pages = load_pdf("test.pdf")
    print(len(pages))
    print(pages[0])