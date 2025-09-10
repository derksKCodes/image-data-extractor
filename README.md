# image-data-extractor

A Python-based OCR pipeline that extracts phone numbers and emails from screenshots or scanned images. The tool processes images from a folder, detects contact information using Tesseract OCR and regex, and exports results into CSV, Excel, and JSON formats for easy analysis.

## Features

- **Parallel Processing:** Uses ThreadPoolExecutor to process multiple images simultaneously.
- **Image Preprocessing:** Applies grayscale conversion, contrast enhancement, sharpening, and thresholding for better OCR accuracy.
- **Flexible Regex:** Handles multiple international phone number formats and standard email addresses.
- **Error Handling:** Robust error handling for individual image processing failures.
- **Multiple Output Formats:** Saves results to CSV, Excel, and JSON.
- **Progress Tracking:** Shows progress and summary statistics.

## Installation

### 1. Install Tesseract OCR

- **Windows:** [Download from UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
- **macOS:**  
  ```sh
  brew install tesseract
  ```
- **Linux:**  
  ```sh
  sudo apt-get install tesseract-ocr
  ```

### 2. Install Python dependencies

```sh
pip install -r requirements.txt
```

## Usage

1. **Prepare your images:**  
   Place all screenshots or scanned images in the `data_extract_image/` folder.

2. **Run the script:**  
   ```sh
   python extract_data.py
   ```

3. **View results:**  
   Extracted data will be saved in the `output/` folder as:
   - `extracted_data.csv`
   - `extracted_data.xlsx`
   - `extracted_data.json`

## Output Format

Each output file contains:
- `filename`: Image file name.
- `phones`: List of extracted phone numbers.
- `emails`: List of extracted email addresses.

Example JSON output:
```json
[
  {
    "filename": "Screenshot 2025-09-10 130843.png",
    "phones": ["+61415950247", "+81414183806", "+61432831989"],
    "emails": []
  },
  ...
]
```

## Performance Optimization

- **Batch Processing:** Processes images in parallel (adjust `max_workers` in code for your system).
- **Image Optimization:** Preprocessing improves OCR accuracy and speed.
- **Memory Efficient:** Processes one image at a time to handle large datasets.

## Troubleshooting

- Ensure Tesseract is installed and available in your system PATH.
- If you encounter errors, check the console output for details.

## Project Structure

```
extract_data.py
README.md
requirements.txt
data_extract_image/
       images
output/
    extracted_data.csv
    extracted_data.json
    extracted_data.xlsx
```

## License

MIT License

---

## 📞 Contact

### Get in Touch

**Derrick Karanja** - Software Developer and Wed Scraper 

- 📧 **Email**: [derricks01.kk@outlook.com](mailto:derricks01.kk@outlook.com)
- 💼 **LinkedIn**: [linkedin.com/in/derks01](https://linkedin.com/in/derks01)
- 🐱 **GitHub**: [github.com/derksKCodes](https://github.com/derksKCodes)
- 🌐 **My Portfolio**: [My Portfolio](https://my-portfolio-project-dk-jr.vercel.app/)

---

For questions or issues, please open an issue in this