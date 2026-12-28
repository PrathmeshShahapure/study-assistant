from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_text(text: str, size: int = 800, overlap: int = 150) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap)
    return splitter.split_text(text)

def chunk_documents(pages, size: int = 800, overlap: int = 150):
    splitter = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap)
    return splitter.split_documents(pages)


if __name__ == "__main__":
    sample = ("Photosynthesis is how plants make food. It happens in the chloroplasts. "
              "Sunlight provides the energy. Oxygen is released as a by-product.")
    for i, chunk in enumerate(chunk_text(sample, 60, 15)):
        print(i, repr(chunk))