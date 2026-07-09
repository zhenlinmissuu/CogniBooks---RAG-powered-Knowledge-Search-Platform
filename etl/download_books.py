import os
import requests
import time

def download_gutenberg_books(topics=["business", "economics", "finance", "management", "commerce"], max_books=1000, output_dir="data/raw"):
    # Create the output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    books_downloaded = 0
    
    for topic in topics:
        if books_downloaded >= max_books:
            break
            
        next_url = f"https://gutendex.com/books/?topic={topic}"
        print(f"\n--- Starting download for topic: '{topic}' ---")
        
        while next_url and books_downloaded < max_books:
            print(f"Fetching metadata from: {next_url}")
            try:
                response = requests.get(next_url)
                response.raise_for_status()
                data = response.json()
            except Exception as e:
                print(f"Error fetching metadata: {e}")
                break
            
            results = data.get('results', [])
            
            for book in results:
                if books_downloaded >= max_books:
                    break
                    
                book_id = book['id']
                title = book.get('title', f"Book_{book_id}").replace('/', '_').replace('\\', '_')
                formats = book.get('formats', {})
                
                # Find the plain text URL
                txt_url = formats.get('text/plain; charset=us-ascii') or formats.get('text/plain; charset=utf-8') or formats.get('text/plain')
                
                if txt_url:
                    file_path = os.path.join(output_dir, f"{book_id}.txt")
                    
                    # Check if the book was already downloaded
                    if os.path.exists(file_path):
                        print(f"[{books_downloaded+1}/{max_books}] Skipping {book_id} (already downloaded)")
                        books_downloaded += 1
                        continue
                        
                    print(f"[{books_downloaded+1}/{max_books}] Downloading ID: {book_id} - {title[:50]}...")
                    try:
                        # Download the actual book content
                        book_response = requests.get(txt_url, timeout=15)
                        book_response.raise_for_status()
                        
                        with open(file_path, 'wb') as f:
                            f.write(book_response.content)
                            
                        books_downloaded += 1
                        time.sleep(0.5) # Be polite to the server
                    except Exception as e:
                        print(f"  Failed to download {book_id}: {e}")
                else:
                    print(f"  No plain text format found for ID: {book_id}")
                    
            next_url = data.get('next')
            
    print(f"\nFinished! Successfully downloaded {books_downloaded} books to {output_dir}/")

if __name__ == "__main__":
    download_gutenberg_books(topics=["business", "economics", "finance", "management", "commerce"], max_books=1000)
