
# Case Study: A Python RPA Script for WhatsApp Contact Enrichment

> A real-world automation solution to enrich a large contact list by leveraging UI automation and Optical Character Recognition (OCR) within a specific business environment.

---

## 1. The Business Problem: Inefficient Lead Enrichment

Our team was faced with a significant and recurring operational bottleneck: we frequently acquire large lists of potential leads (often 1,000+ contacts) that consist only of phone numbers. To personalize our outreach and effectively manage these leads, we needed to enrich this data with names.

The manual process was unfeasible:
-   An employee would have to search for each number individually in WhatsApp.
-   This tedious task was estimated to require a full day or more of dedicated manual labor for each list.
-   This process was inefficient, prone to human error, and diverted skilled team members from higher-value work.

## 2. Setup & Prerequisites

This script is designed for a specific environment and requires the following setup:

1.  **Python Environment:** A Python 3 environment. All required Python libraries can be installed by running:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Tesseract-OCR:** The script depends on the Tesseract-OCR engine. It must be installed on the system and accessible. On Windows, it is recommended to install via a package manager:
    ```powershell
    # Using Chocolatey
    choco install tesseract-ocr
    
    # Using Winget
    winget install --id UB-Mannheim.TesseractOCR
    ```
    The path to the Tesseract executable may need to be updated within the script if it's installed in a non-default location.

## 3. The Technical Solution: A Clever Automation Approach

In the absence of an official API for this task, I engineered a **Robotic Process Automation (RPA)** solution using Python to automate the entire enrichment workflow.

### How It Works:

The script leverages a unique feature of our specific business environment, which uses WhatsApp Web integrated with a CRM called **Waseller**. A key feature of Waseller is that it displays a contact's self-assigned WhatsApp name in the header, *even if that contact is not saved in our address book*.

My solution capitalizes on this:
1.  **Data Ingestion:** Reads a list of phone numbers from an Excel file using `pandas`.
2.  **UI Automation:** Takes control of the desktop using `pyautogui` to navigate WhatsApp Web and search for each number.
3.  **Image Recognition (OCR):** Takes a targeted screenshot of the header area where the Waseller CRM displays the name.
4.  **Text Extraction:** Uses `pytesseract` to "read" the name from the screenshot.
5.  **Data Enrichment:** Writes the extracted name back into the DataFrame and continuously saves the updated Excel file.

## 4. The Impact: A Direct Business Win

-   **Significant Time Savings:** Automated a task that would have required a full day or more of manual labor.
-   **Cost Avoidance:** Eliminated the need to hire temporary staff or divert existing team members.
-   **Increased Productivity:** Freed up the team to focus on higher-value activities.

## 5. From One-Time Fix to Reusable Asset

Crucially, this script became a **reusable internal asset**. It can be deployed anytime a new contact list is acquired, turning a recurring operational challenge into a simple, automated background task and delivering long-term value.

## 6. Architectural & Ethical Considerations

### Limitations
This project is a **case study in practical problem-solving**, not a general-purpose tool. It has inherent limitations:
-   **Brittleness:** UI Automation is fragile. Changes to the UI of WhatsApp or Waseller will break the script.
-   **Specific Dependencies:** The solution is tailored to the specific WhatsApp Web + Waseller technology stack.
-   **Environment-Specific:** Requires a specific screen resolution and an undisturbed desktop session to run.

### Ethical Consideration: Data Privacy
A live-action GIF demonstrating the tool was **intentionally omitted** from this project to protect the confidentiality and privacy of the contact data being processed. The project's core principle is to solve a business problem while respecting user data, and that principle extends to its documentation.

