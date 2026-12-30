#Colortech_GUI4.py

"""Made by Michael Shea"""
#Colortech_GUI_4.py is the GUI version of Colortech_GUI_3.py
#pip install brukeropus
#pip install pandas
#pip install Path and pathlib, probably only need pathlib
#pip install watchdog
#pip install PyQt5
#
#
#
#
#
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
from brukeropus import read_opus, find_opus_files
from brukeropus.control import Opus
import pandas as pd
from pathlib import Path
import threading
#
#
#
#
#
watch_folder = Path(r'C:\Users\Michael.Shea\OneDrive - Bruker Physik GmbH\Desktop\Projects\Colortech\Colortech_GUI_Project\TestSpectra')
CSV_folder = Path(r'C:\Users\Michael.Shea\OneDrive - Bruker Physik GmbH\Desktop\Projects\Colortech\Colortech_GUI_Project\CSVs')
#
#
#
def wait_for_file(created_file_path, checks=3, delay=2, min_size=2048):
    stable_count = 0 #= 0 means the count starts at 0
    previous_size = -1
    while True: #Was while stable_count < checks
        try:
            current_size = created_file_path.stat().st_size
            #print(
            #    f"Size = {current_size: ,}"
            #    f"Previous = {previous_size: }"
            #)
        except OSError:
            time.sleep(delay)
            continue
        if current_size == previous_size:
            stable_count += 1
        else:
            stable_count = 0
        if current_size >= min_size and stable_count >= checks:
            break
        previous_size = current_size
        time.sleep(delay)
    #print(f"{created_file_path.name} is stable")
#
#
#
class MyHandler(FileSystemEventHandler):
    def process_file(self, created_file_path):
        #print(f"Waiting for {created_file_path.name}")
        opus = Opus()
        wait_for_file(created_file_path)
        opus.unload_file(str(created_file_path))
        for attempt in range(20):
            """
            try:
                with open(created_file_path, "rb"):
                    print("File can be opened natively")
                opus_file_info = read_opus(created_file_path)
                break
            except Exception as e:
                print(type(e).__name__, e)
                time.sleep(1)
            """
            try:
                opus_file_info = read_opus(created_file_path)
                break
            except PermissionError:
                #print(f"Locked: retry {attempt + 1}")
                time.sleep(1)
        #else:
            #print(f"Failed to read {created_file_path}")
            #return
        csv_file = CSV_folder / f"{created_file_path.stem}.csv"  # Had CSV_folder / (Path(watch_folder).name + '.csv') but that caused errors #Was in def on_created
        #opus_file_info = read_opus(created_file_path)  # Had read_opus(watch_folder) but that caused errors
        #csv_file = CSV_folder / f"{created_file_path.stem}.csv"  # Had CSV_folder / (Path(watch_folder).name + '.csv') but that caused errors
        average_transmittance = sum(opus_file_info.a.y) / len(opus_file_info.a.y)
        average_transmittance_percent = average_transmittance * 100
        dataframe = pd.DataFrame({
            'Wavenumber': opus_file_info.a.wn,
            'Transmittance': opus_file_info.a.y
        })
        dataframe['Average'] = ''
        dataframe['Average*100'] = ''
        dataframe['PassFail'] = ''
        dataframe.loc[0, 'Average'] = average_transmittance
        dataframe.loc[0, 'Average*100'] = average_transmittance_percent
        if average_transmittance_percent >= 10:
            dataframe.loc[0, 'PassFail'] = 'Pass'
        else:
            dataframe.loc[0, 'PassFail'] = 'Fail'
        #the if else statement could just be one line: dataframe.loc[0, 'PassFail'] = 'Pass' if average_percent >= 10 else 'Fail'
        dataframe.to_csv(csv_file, index=False, header=False)
        print(f"Saved {csv_file}")
#
#
#
    def on_created(self, event):
        if event.is_directory: #One chat showed if not
            #print(f"New file detected: {event.src_path}")
            return
        created_file_path = Path(event.src_path)
        #wait_for_file(created_file_path)
        #print(f"Processing {created_file_path.name}")
        threading.Thread(
            target=self.process_file,
            args=(created_file_path,),
            daemon=True
        ).start()
#
#
#
observer = Observer()
event_handler = MyHandler()
#
#
#
observer.schedule(event_handler, watch_folder, recursive=False)
observer.start()
#
#
#
print(f"Watching: {watch_folder}")
#
#
#
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    observer.stop()
observer.join()