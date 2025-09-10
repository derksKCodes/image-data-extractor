import os
import re
import json
import csv
import concurrent.futures
from pathlib import Path
from typing import List, Dict, Any, Tuple

import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import pandas as pd
import cv2
import numpy as np

class ImageDataExtractor:
    def __init__(self):
        # Phone number regex patterns for various international formats
        self.phone_patterns = [
            r'\+?254\s?[17]\d{1}\s?\d{3}\s?\d{3,4}',  # Kenya formats
            r'\+?61\s?[2-478]\d{1}\s?\d{3}\s?\d{3,4}',  # Australia formats
            r'\+?\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}',  # General international
            r'0[17]\d{1}[-.\s]?\d{3}[-.\s]?\d{3,4}',  # Local formats
            r'\(\d{3}\)\s?\d{3}[-.\s]?\d{4}',  # US-style (xxx) xxx-xxxx
        ]
        
        # Email regex pattern
        self.email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        
        # Compile regex patterns
        self.phone_regex = re.compile('|'.join(self.phone_patterns))
        self.email_regex = re.compile(self.email_pattern)

    def preprocess_image(self, image_path: str) -> Image.Image:
        """
        Preprocess image to improve OCR accuracy
        """
        try:
            # Open image
            img = Image.open(image_path)
            
            # Convert to grayscale
            img = img.convert('L')
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(2.0)
            
            # Enhance sharpness
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(2.0)
            
            # Apply slight blur to reduce noise
            img = img.filter(ImageFilter.MedianFilter(3))
            
            # Convert to numpy array for OpenCV processing
            img_array = np.array(img)
            
            # Apply thresholding
            _, img_thresh = cv2.threshold(img_array, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Convert back to PIL Image
            img_processed = Image.fromarray(img_thresh)
            
            return img_processed
            
        except Exception as e:
            print(f"Error preprocessing image {image_path}: {e}")
            return Image.open(image_path)  # Return original if preprocessing fails

    def extract_text_from_image(self, image_path: str) -> str:
        """
        Extract text from image using Tesseract OCR
        """
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image_path)
            
            # Configure Tesseract
            custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789+@.abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ- '
            
            # Extract text
            text = pytesseract.image_to_string(processed_img, config=custom_config)
            
            return text
            
        except Exception as e:
            print(f"Error extracting text from {image_path}: {e}")
            return ""

    def clean_phone_number(self, phone: str) -> str:
        """
        Clean and standardize phone number format
        """
        # Remove all non-digit characters except plus sign
        cleaned = re.sub(r'[^\d+]', '', phone)
        
        # Handle Kenya numbers specifically
        if cleaned.startswith('254') and len(cleaned) == 12:
            return '+' + cleaned
        elif cleaned.startswith('07') and len(cleaned) == 9:
            return '+254' + cleaned[1:]
        elif cleaned.startswith('7') and len(cleaned) == 9:
            return '+254' + cleaned
            
        return '+' + cleaned if not cleaned.startswith('+') else cleaned

    def extract_data_from_text(self, text: str) -> Tuple[List[str], List[str]]:
        """
        Extract phone numbers and emails from text using regex
        """
        # Extract phone numbers
        phone_matches = self.phone_regex.findall(text)
        phones = []
        for phone in phone_matches:
            cleaned_phone = self.clean_phone_number(phone)
            if cleaned_phone and cleaned_phone not in phones:
                phones.append(cleaned_phone)
        
        # Extract emails
        email_matches = self.email_regex.findall(text)
        emails = []
        for email in email_matches:
            if email.lower() not in [e.lower() for e in emails]:
                emails.append(email.lower())
        
        return phones, emails

    def process_single_image(self, image_path: str) -> Dict[str, Any]:
        """
        Process a single image and return extracted data
        """
        filename = os.path.basename(image_path)
        print(f"Processing: {filename}")
        
        try:
            # Extract text from image
            text = self.extract_text_from_image(image_path)
            
            if not text.strip():
                print(f"No text found in {filename}")
                return {
                    "filename": filename,
                    "phones": [],
                    "emails": []
                }
            
            # Extract phone numbers and emails
            phones, emails = self.extract_data_from_text(text)
            
            return {
                "filename": filename,
                "phones": phones,
                "emails": emails
            }
            
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            return {
                "filename": filename,
                "phones": [],
                "emails": []
            }

    def process_images_parallel(self, image_paths: List[str], max_workers: int = 4) -> List[Dict[str, Any]]:
        """
        Process images in parallel for better performance
        """
        results = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_path = {
                executor.submit(self.process_single_image, path): path 
                for path in image_paths
            }
            
            # Collect results as they complete
            for future in concurrent.futures.as_completed(future_to_path):
                try:
                    result = future.result()
                    results.append(result)
                    print(f"Completed: {result['filename']} - "
                          f"Phones: {len(result['phones'])}, Emails: {len(result['emails'])}")
                except Exception as e:
                    print(f"Error in parallel processing: {e}")
        
        return results

    def save_results(self, results: List[Dict[str, Any]]):
        """
        Save results to CSV, Excel, and JSON files
        """
        # Convert to DataFrame for easier manipulation
        df = pd.DataFrame(results)
        
        # Save to CSV
        df.to_csv('output/extracted_data.csv', index=False, quoting=csv.QUOTE_ALL)
        print("Saved results to extracted_data.csv")
        
        # Save to Excel
        df.to_excel('output/extracted_data.xlsx', index=False)
        print("Saved results to extracted_data.xlsx")
        
        # Save to JSON
        with open('output/extracted_data.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print("Saved results to extracted_data.json")

    def run(self, input_folder: str = "data_extract_image"):
        """
        Main method to run the extraction process
        """
        # Check if input folder exists
        if not os.path.exists(input_folder):
            print(f"Error: Input folder '{input_folder}' not found!")
            return
        
        # Get all image files
        image_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif', '.webp'}
        image_paths = []
        
        for root, _, files in os.walk(input_folder):
            for file in files:
                if Path(file).suffix.lower() in image_extensions:
                    image_paths.append(os.path.join(root, file))
        
        if not image_paths:
            print("No images found in the input folder!")
            return
        
        print(f"Found {len(image_paths)} images to process")
        
        # Process images
        results = self.process_images_parallel(image_paths)
        
        # Save results
        self.save_results(results)
        
        # Print summary
        total_phones = sum(len(result['phones']) for result in results)
        total_emails = sum(len(result['emails']) for result in results)
        
        print(f"\nProcessing complete!")
        print(f"Total images processed: {len(results)}")
        print(f"Total phone numbers found: {total_phones}")
        print(f"Total emails found: {total_emails}")

def main():
    """
    Main function to run the script
    """
    # Check if Tesseract is available
    try:
        pytesseract.get_tesseract_version()
    except:
        print("Error: Tesseract OCR is not installed or not in PATH")
        print("Please install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki")
        return
    
    # Create extractor and run
    extractor = ImageDataExtractor()
    extractor.run()

if __name__ == "__main__":
    main()