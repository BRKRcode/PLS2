#PEAXACT_Project_Method2_Modified.py

"""Made by Michael Shea for PEAXACT Project Method2"""

#pip install brukeropus
#pip install pandas
#pip install Path and pathlib, probably only need pathlib
#pip install watchdog


from brukeropus import read_opus, find_opus_files
import pandas as pd
from pathlib import Path
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

spectra_path = Path(r'C:\CMET_Spectra')
output_folder_path = Path(r'C:\CMET_Converted')

class SpectraHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            print(f"New file detected: {event.src_path}")
            self.convert_to_csv(event.src_path)

    def convert_to_csv(self, filepath):
        try:
            max_retries = 500
            delay_between_retries = 0.5  # seconds
            for attempt in range(max_retries):
                try:
                    with open(filepath, 'rb') as f:
                        f.read(1)  # Try reading 1 byte to test access
                    break  # If successful, exit the retry loop
                except PermissionError:
                    print(f"File locked (attempt {attempt + 1}), retrying...")
                    time.sleep(delay_between_retries)
            else:
                print(f"File {filepath} stayed locked after {max_retries} attempts.")
                return  # Exit without doing anything

            opus_file_info = read_opus(filepath)
            csv_file = output_folder_path / (Path(filepath).name + '.csv')
            dataframe = pd.DataFrame({
                'Wavenumber': opus_file_info.a.wn,
                'Absorbance': opus_file_info.a.y
            })
            dataframe.to_csv(csv_file, index=False, header=False)

        #except Exception:
        #        pass

        except Exception as e:
            print(f"Error in write_csv: {e}")

def watch_folder():
    event_handler = SpectraHandler()
    observer = Observer()
    observer.schedule(event_handler, path=str(spectra_path), recursive=True)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    watch_folder()