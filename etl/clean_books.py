import os
import re

def clean_book():
    input_dir = "data/raw"
    output_dir = "data/cleaned"

    start_pattern = r"\*\*\*\s*START OF (?:THIS|THE) PROJECT GUTENBERG EBOOK .*?\*\*\*"      
    end_pattern = r"\*\*\*\s*END OF (?:THIS|THE) PROJECT GUTENBERG EBOOK .*?\*\*\*"

    books = os.listdir(input_dir)
    for book in books:
        path_in = os.path.join(input_dir, book)
        path_out = os.path.join(output_dir, book)

        try:
            with open(path_in, "r", encoding="utf-8") as file:
                text = file.read()
        except UnicodeDecodeError:
            with open(path_in, "r", encoding="iso-8859-1") as file:
                text = file.read()
        start_match = re.search(start_pattern, text, re.IGNORECASE)
        end_match = re.search(end_pattern, text, re.IGNORECASE)

        if start_match and end_match:
            start_pos = start_match.end()
            end_pos = end_match.start()

            cleaned_text = text[start_pos:end_pos].strip()

            with open(path_out, "w", encoding="utf-8") as file:
                file.write(cleaned_text)
        
        else: print(f"Frame error in file: {book}")
            
if __name__ == "__main__":
    clean_book()