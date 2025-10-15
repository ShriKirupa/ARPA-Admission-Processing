# app.py

from flask import Flask, request, jsonify, render_template
import pandas as pd
import os
import re

# Initialize the Flask application
app = Flask(__name__)

# Define the path to your Excel file
EXCEL_FILE_PATH = 'AdmissionData.xlsx'

def generate_next_applicant_id(df):
    """Generates the next ApplicantID based on the last one in the DataFrame."""
    last_id = df['ApplicantID'].dropna().iloc[-1] if not df.empty else 'REC24000'
    
    # Use regex to find the numeric part of the ID
    match = re.search(r'(\d+)$', last_id)
    if match:
        next_num = int(match.group(1)) + 1
        return f'REC24{next_num:03d}' # Formats the number with leading zeros (e.g., 001, 012)
    else:
        # Fallback if the pattern is unexpected
        return 'REC24001'

# Route for the home page, which will display the form
@app.route('/')
def index():
    return render_template('index.html')

# Route to handle the form submission
@app.route('/submit', methods=['POST'])
def submit():
    try:
        # 1. Get the JSON data sent from the frontend
        data = request.get_json()
        
        # Check if the Excel file already exists
        if os.path.exists(EXCEL_FILE_PATH):
            existing_df = pd.read_excel(EXCEL_FILE_PATH)
        else:
            # Create an empty DataFrame with the correct columns if file doesn't exist
            existing_df = pd.DataFrame(columns=['ApplicantID', 'Password', 'FullName', 'EmailAddress', 'ApplicationStatus'])

        # 2. Generate the new ApplicantID
        new_applicant_id = generate_next_applicant_id(existing_df)

        # 3. Prepare the new entry data
        new_entry_data = {
            'ApplicantID': new_applicant_id,
            'Password': data['Password'],
            'FullName': data['FullName'],
            'EmailAddress': data['EmailAddress'],
            'ApplicationStatus': 'Form Submitted'  # Set a default status
        }
        
        # 4. Create a new DataFrame for the single new entry
        new_entry_df = pd.DataFrame([new_entry_data])
        
        # 5. Append the new entry to the existing DataFrame
        updated_df = pd.concat([existing_df, new_entry_df], ignore_index=True)
            
        # 6. Write the updated DataFrame back to the Excel file
        updated_df.to_excel(EXCEL_FILE_PATH, index=False)
        
        # 7. Return a success message including the new ID
        return jsonify({
            "message": f"Application submitted successfully! Your Applicant ID is {new_applicant_id}."
        }), 200

    except Exception as e:
        print(f"An error occurred: {e}")
        return jsonify({"message": "An error occurred on the server."}), 500

