# Tadashii Med AI

A software-first healthcare companion project. The long-term vision is to help people organize personal health information, connect supported devices and health systems, and help patients and clinicians use that information responsibly.

## First milestone: safe PC prototype

A local Flask web application with SQLite storage for learning and interface experimentation. It lets a user:

1. **Record a health journal entry**: Add personal notes, dates, and self-reported symptoms with input validation and CSRF protection.
2. **Review and edit entries**: View, update, or remove fictional demo notes.
3. **Generate a Doctor Summary**: A date-filtered, printable clinical discussion aid that clearly labels all content as self-reported and non-clinical.
4. **Browse a sample Care Directory**: A simulated directory of doctors, hospitals, and pharmacies for interface layout and navigation practice.

All data is strictly fictional demo data. The prototype does not diagnose illness, recommend medications, calculate dosages, prescribe treatments, or monitor medical emergencies.

## Safety & Design Principles

- **Patient Ownership**: The person controls their notes and can choose what to print or discuss.
- **Source & Date Clarity**: Every summary note explicitly states its date and source ("User-entered journal note").
- **Strictly Local Storage**: Stored exclusively in a local SQLite file in `instance/tadashii_demo.db`. No network telemetry, cloud synchronization, or remote servers.
- **No Diagnostic or Prescription Claims**: The prototype does not evaluate medical conditions, recommend medication, adjust dosages, or monitor emergencies.
- **No Hardware Pretenses**: The software does not simulate or pretend to read vitals (such as heart rate or oxygen levels) without actual hardware sensors.
- **Clear Demo Disclaimers**: Every screen features educational banners and fictional data notices.

## Prototype Screens & Navigation

- **Health Journal (`/`)**: Main hub to record, edit, and review personal journal entries.
- **Doctor Summary (`/summary`)**: Date-range filtered report optimized for printing or PDF export with prominent provenance disclaimers.
- **Care Directory (`/directory`)**: Simulated directory with category tabs (Doctors, Hospitals, Pharmacies), keyword search (supporting services, languages, accessibility), and emergency safety notices.
- **Edit Note (`/entries/<id>/edit`)**: Accessible form for updating previous entries with CSRF validation.

## Run the prototype on Windows

### Prerequisites
- Windows 10 or 11
- Python 3.11 or newer

### Steps in PowerShell

1. Open PowerShell and navigate to the project directory:

   ```powershell
   cd tadashii-med-ai
   ```

2. If you are using the existing virtual environment:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   *(If virtual environment script execution is restricted, you can run directly with `.\.venv\Scripts\python.exe app.py` or use system Python).*

3. Ensure dependencies are installed (Flask >= 3.1, < 4.0):

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Start the local server:

   ```powershell
   python app.py
   ```

5. Open your web browser and visit:

   [http://127.0.0.1:5000](http://127.0.0.1:5000)

6. Press `Ctrl+C` in your PowerShell window to stop the server when finished.

> [!NOTE]
> This is an educational learning prototype without production user accounts, clinical validation, or encrypted storage at rest. Always use fictional information. In any real-life medical emergency, call 911 or your local emergency service immediately.
