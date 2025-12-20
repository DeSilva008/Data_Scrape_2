import os
import re
import pandas as pd

# CONFIGURATION
INPUT_FOLDER = 'input_files'  # Folder containing your files
OUTPUT_FILE = 'Extracted_Reviews.xlsx'
MAX_REVIEWS_PER_USER = 5

def parse_review_file(file_path):
    try:
        # Open as UTF-8. If that fails, try 'latin-1' (common for scraped web data)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='latin-1') as f:
                content = f.read()
    except Exception as e:
        print(f"Skipping file (could not read): {file_path} - {e}")
        return []

    # --- 1. Extract User Profile Data ---
    join_date_match = re.search(r'Joined in ([A-Za-z]{3} \d{4})', content)
    join_date = join_date_match.group(1) if join_date_match else "N/A"

    contrib_match = re.search(r'Contributions \[([\d,]+)\]', content)
    contributions = contrib_match.group(1) if contrib_match else "0"

    # Regex to find Username/Handle
    # Matches: # Display Name [newline] Handle
    handle_match = re.search(r'# (.*?)\n\n(.*?)\n', content)
    if handle_match:
        display_name = handle_match.group(1).strip()
        handle = handle_match.group(2).strip()
    else:
        display_name = "Unknown"
        handle = "Unknown"

    # --- 2. Extract Reviews ---
    reviews_data = []
    
    # Pattern: [5 of 5 bubbles \ Title \ Text \ Date of stay]
    review_pattern = re.compile(
        r'\[(\d+\.?\d*) of 5 bubbles\s*\\'    # Rating
        r'\s*(.*?)\s*\\'                       # Title
        r'\s*(.*?)\s*\\'                       # Body
        r'\s*Date of stay: (.*?)\]',           # Date
        re.DOTALL
    )

    matches = review_pattern.findall(content)

    for i, match in enumerate(matches):
        if i >= MAX_REVIEWS_PER_USER:
            break
            
        rating, title, text, date_stay = match
        
        # Cleanup text
        text = text.replace('\n', ' ').strip()
        
        # Attempt to find Hotel Name (Heuristic: looks for link pattern after review)
        hotel_name = "Unknown Hotel"
        try:
            start_idx = content.find(text[:30]) # Find review text position
            if start_idx != -1:
                # Scan the text immediately following this review for a Hotel Link
                post_review_chunk = content[start_idx+len(text):start_idx+len(text)+1000]
                # Look for ](http...Hotel_Review... - Name...)
                hotel_match = re.search(r'\]\(http.*?Hotel_Review.*?\)\n\n\[(.*?)\n', post_review_chunk)
                if hotel_match:
                    hotel_name = hotel_match.group(1).strip()
        except:
            pass

        reviews_data.append({
            'User Display Name': display_name,
            'Username/Handle': handle,
            'Join Date': join_date,
            'Total Contributions': contributions,
            'Review Title': title.strip(),
            'Review Date': date_stay.strip(),
            'Rating': rating,
            'Review Text': text,
            'Target Hotel': hotel_name,
            'Source File': os.path.basename(file_path) # Added filename for reference
        })

    return reviews_data

def main():
    all_reviews = []
    
    print(f"Scanning folder: {INPUT_FOLDER}...")
    
    if not os.path.exists(INPUT_FOLDER):
        print(f"Error: Folder '{INPUT_FOLDER}' not found. Please create it and put your files inside.")
        return

    # UPDATED: List ALL files, ignoring extensions (skips hidden system files starting with .)
    files = [f for f in os.listdir(INPUT_FOLDER) if os.path.isfile(os.path.join(INPUT_FOLDER, f)) and not f.startswith('.')]
    
    print(f"Found {len(files)} files to process.")

    for filename in files:
        file_path = os.path.join(INPUT_FOLDER, filename)
        # print(f"Processing {filename}...") # Uncomment to see progress
        file_data = parse_review_file(file_path)
        all_reviews.extend(file_data)

    # Save to Excel
    if all_reviews:
        df = pd.DataFrame(all_reviews)
        df.to_excel(OUTPUT_FILE, index=False)
        print(f"\nSuccess! Extracted {len(all_reviews)} reviews.")
        print(f"Data saved to: {OUTPUT_FILE}")
    else:
        print("No reviews found. Check if files are in the 'input_files' folder.")

if __name__ == "__main__":
    main()