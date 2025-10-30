#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automation Script - WhatsApp Web Contact Name Enricher
Author: [Your Name] & Manus AI
Date: 29/10/2025
Version: 3.0 (Refactored for public release)

This script automates the process of enriching an Excel contact list
with names by controlling the WhatsApp Web UI and using OCR.
"""

import pandas as pd
import time
import os
import sys
from datetime import datetime

# Attempt to import the required automation and OCR libraries
try:
    import pyautogui
    from PIL import Image
    import pytesseract
except ImportError:
    print("\n" + "="*60)
    print("ERROR: Required libraries are not installed!")
    print("Please run the following command in your terminal:")
    print("pip install -r requirements.txt")
    print("="*60 + "\n")
    input("Press Enter to exit...")
    sys.exit(1)

# --- CALIBRATION POINT 1: TESSERACT-OCR PATH ---
# This path may need to be adjusted depending on the user's system.
TESSERACT_PATH = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if not os.path.exists(TESSERACT_PATH):
    print("\n" + "="*60)
    print(f"ERROR: Tesseract OCR not found at path: {TESSERACT_PATH}")
    print("Please verify the installation path or install it from the official source.")
    print("Link: https://github.com/UB-Mannheim/tesseract/wiki"  )
    print("="*60 + "\n")
    input("Press Enter to exit...")
    sys.exit(1)
pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

# Enable PyAutoGUI's failsafe to stop the script by moving the mouse to a corner.
pyautogui.FAILSAFE = True

class ContactEnricher:
    """
    A class to automate the process of finding contact names on WhatsApp Web.
    """
    def __init__(self, excel_file_path, name_capture_region):
        self.excel_file_path = excel_file_path
        self.name_capture_region = name_capture_region
        self.dataframe = None
        self.log_file = f"enrichment_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        self.success_count = 0
        self.error_count = 0

    def log(self, message):
        """Logs a message to both the console and a log file."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        full_message = f"[{timestamp}] {message}"
        print(full_message)
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(full_message + '\n')

    def load_spreadsheet(self):
        """Loads the Excel spreadsheet into a pandas DataFrame."""
        try:
            self.log("Loading Excel spreadsheet...")
            # Ensure the 'NUMBER' column is read as a string to preserve formatting.
            self.dataframe = pd.read_excel(self.excel_file_path, dtype={'NUMBER': str})
            if 'NAME' not in self.dataframe.columns:
                self.dataframe['NAME'] = ""
            # Replace any potential NaN values in 'NAME' with an empty string.
            self.dataframe['NAME'] = self.dataframe['NAME'].fillna('').astype(str)
            self.log(f"✓ Spreadsheet loaded with {len(self.dataframe)} contacts.")
            return True
        except Exception as e:
            self.log(f"✗ ERROR loading spreadsheet: {str(e)}")
            return False

    def format_phone_number(self, number):
        """Strips all non-digit characters from a phone number string."""
        return ''.join(filter(str.isdigit, str(number).strip()))

    def find_contact_name(self, phone_number):
        """Performs the UI automation to find a contact's name."""
        found_name = None
        try:
            self.log("  → Opening 'New Chat' (Ctrl+Alt+N)...")
            pyautogui.hotkey('ctrl', 'alt', 'n')
            time.sleep(2)

            self.log(f"  → Searching for number: {phone_number}")
            pyautogui.write(phone_number, interval=0.05)
            time.sleep(2.5)

            pyautogui.press('enter')
            time.sleep(3)

            self.log(f"  → Reading name from screen region: {self.name_capture_region}...")
            screenshot = pyautogui.screenshot(region=self.name_capture_region)
            
            # OCR configuration for better accuracy on single lines of text.
            ocr_config = r'--oem 3 --psm 7'
            extracted_text = pytesseract.image_to_string(screenshot, config=ocr_config, lang='por').strip()
            
            # Clean the extracted text to keep only alphanumeric characters and spaces.
            name = ''.join(c for c in extracted_text if c.isalnum() or c.isspace()).strip()

            if name and len(name) > 2:
                self.log(f"  ✓ Name read from screen: {name}")
                found_name = name
            else:
                self.log(f"  ✗ OCR could not read a valid name. (Raw text: '{extracted_text}')")
        
        except Exception as e:
            self.log(f"  ✗ ERROR during search automation: {e}")
        
        finally:
            # Return to the main screen to be ready for the next contact.
            self.log("  → Returning to main screen...")
            pyautogui.press('esc', presses=2, interval=0.75)
            time.sleep(1)
            return found_name

    def process_contacts(self):
        """Main loop to iterate through contacts and enrich the data."""
        self.log(">>> Automation will begin in 5 seconds. <<<")
        self.log(">>> FOCUS THE WHATSAPP WINDOW AND DO NOT TOUCH THE COMPUTER. <<<")
        time.sleep(5)

        total_rows = len(self.dataframe)
        self.log(f"\nStarting processing of {total_rows} contacts...\n" + "="*60)
        
        for index, row in self.dataframe.iterrows():
            existing_name = str(row.get('NAME', '')).strip()
            
            # Skip rows that already have a valid name.
            if existing_name and existing_name.upper() != "NOT FOUND":
                self.log(f"\n[{index+1}/{total_rows}] Skipping, name already exists: '{existing_name}'")
                continue

            try:
                original_number = row['NUMBER']
                if pd.isna(original_number):
                    self.log(f"\n[{index+1}/{total_rows}] Skipping, empty number field.")
                    continue

                formatted_number = self.format_phone_number(original_number)
                self.log(f"\n[{index+1}/{total_rows}] Processing: {formatted_number}")
                
                name = self.find_contact_name(formatted_number)
                
                if name:
                    self.dataframe.at[index, 'NAME'] = name
                    self.success_count += 1
                else:
                    self.dataframe.at[index, 'NAME'] = "NOT FOUND"
                    self.error_count += 1
                
                # Save progress after each contact.
                self.save_progress()

            except KeyboardInterrupt:
                self.log("\n\n✗ Execution interrupted by user (Failsafe or Ctrl+C).")
                break
            except Exception as e:
                self.log(f"  ✗ CRITICAL ERROR in main loop: {e}")
                self.error_count += 1
                continue
        
        self.log("\n" + "="*60 + "\nProcessing complete.\n" + "="*60)
        self.log(f"Summary: {self.success_count} names found, {self.error_count} failed.")

    def save_progress(self):
        """Saves the current state of the DataFrame to an Excel file."""
        try:
            base_name = os.path.splitext(self.excel_file_path)[0]
            output_file = f"{base_name}_ENRICHED.xlsx"
            self.dataframe.to_excel(output_file, index=False)
        except Exception as e:
            self.log(f"  ✗ ERROR saving progress file: {e}")

def main():
    """Main function to set up and run the contact enricher."""
    print("\n" + "="*60 + "\nWHATSAPP CONTACT NAME ENRICHER (RPA CASE STUDY)\n" + "="*60 + "\n")
    
    # --- CALIBRATION POINT 2: SCREEN REGION ---
    # This tuple represents (left, top, width, height) of the area to screenshot.
    # This WILL need to be recalibrated for different screen resolutions.
    NAME_CAPTURE_REGION = (744, 186, 266, 29)
    
    print("INSTRUCTIONS:")
    print("1. Have the WhatsApp Web window open and visible on your main screen.")
    print(f"2. The script will read the screen area defined by: {NAME_CAPTURE_REGION}.")
    print("3. Run the script and DO NOT use the computer until it is finished.")
    
    file_path = input("\nDrag and drop the Excel file into this window and press Enter:\n").strip().strip('"').strip("'")
    if not os.path.exists(file_path):
        print(f"\n✗ ERROR: File not found.")
        input("Press Enter to exit...")
        return
    
    enricher = ContactEnricher(file_path, NAME_CAPTURE_REGION)
    if enricher.load_spreadsheet():
        enricher.process_contacts()
    
    print("\n\nProcess finished.")
    input("Press Enter to exit...")

if __name__ == "__main__":
    main()

